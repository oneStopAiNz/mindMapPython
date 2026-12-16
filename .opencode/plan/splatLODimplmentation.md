# Splat LOD implementation plan (SOG LOD bundle)

Status: **PLANNED - not started.** This file is the contract. Update the status
log at the bottom as each phase lands. If a phase fails its acceptance gate,
revert to the last green phase (see "Fallback") instead of pushing forward.

## 1. Goal

Open and view very large Gaussian splat captures (first case: `heavySplats.json`,
53,677,882 splats, 12 GB PLY) without a long silent wait and without exceeding
GPU memory, by consuming the PlayCanvas **SOG LOD bundle** that splat-transform
already produced, instead of decoding one monolithic PLY into one GPU record.

Non-goals for this plan (see section 9): export/HTML viewer support, SPZ or other
formats, GPU-side compressed decoding, changing the PLY or single-file SOG paths.

## 2. Measured facts (from this repo, not assumptions)

Bundle: `assets/splats/scene/` (downloaded; produced by splat-transform v3.6.6).

- `lod-meta.json` (0.7 MB): `version 1`, `count 106517049` (sum over levels),
  `lodLevels 7`, `counts [53677882, 26838941, 13419471, 6709736, 3354868,
  1677434, 838717]`, `asset.chunkGaussians 524288`, `asset.chunkExtent 16`,
  `asset.chunkMinGaussians 8192`, `filenames` = 189 entries (`"<x>_<y>/meta.json"`).
- `tree`: nested nodes `{"bound": {min,max}, "children": [...]}` or
  `{"bound": {...}, "lods": {"0": {file, offset, count}, ... "6": {...}}}`.
  `file` is an index into `filenames`-derived chunk files; `offset`/`count` are
  splat indices inside that chunk for that level.
- Chunk folders: 189 folders named `<col>_<row>`, each containing
  `meta.json`, `means_l.webp`, `means_u.webp`, `quats.webp`, `scales.webp`,
  `sh0.webp`, `shN_centroids.webp`, `shN_labels.webp`.
- Chunk `meta.json` (version 2): `count` (e.g. 524333 for `0_0`), `means`
  `{mins[3], maxs[3], files}`, `scales` `{codebook[256], files}`, `quats {files}`,
  `sh0 {codebook[256], files}`, `shN {count 65536, bands 3, codebook[...],
  files}` (codebook length and palette layout: verify in phase 0).
- SH: 3 bands (45 coefficients) stored as palette: `shN_labels` (per-splat index)
  + `shN_centroids` (palette). Exact palette size/layout to be verified (phase 0).
- Environment: Pillow WebP support is available in `.venv` (`features.check('webp')`
  is True). No new dependency is required for the texture reads.
- The current single-record path cannot hold the heavy scene: one record is
  ~9.0 GB of f16 textures (core 0.86 GB, shape 1.29 GB, SH 6.87 GB) plus 3.4 GB
  attribute texture on the GPU-sort path; the splat cache cap is 4 GB and records
  are indivisible (`render/splatgpu.py`, `assets/gpu_cache.py`).

### 2a. Verified in phase 0 (2026-12-16)

Source of truth: splat-transform `src/lib/readers/read-sog.ts` (V2/V3 chunk
reader) and `src/lib/readers/read-lod.ts` (tree reader), fetched from
`playcanvas/splat-transform` main. Our prototype decoder
(`C:\Users\User\AppData\Local\Temp\opencode\phase0_probe.py`, scratch, not in the
repo) reproduces it:

- **Means**: two RGBA textures, `means.files[0]` = low byte, `[1]` = high byte.
  `v = lo | hi<<8` (16-bit), `x = invLog(mins[k] + (maxs[k]-mins[k]) * v/65535)`
  with `invLog(v) = sign(v) * (exp(|v|) - 1)`. Positions are log-space on disk.
- **Quats** (version 2): smallest-three. RGB = three packed components
  `((c/255)*2-1)/sqrt(2)`, alpha = tag `252..255` = index of the dropped
  (largest) component (`maxComp = tag - 252`); reconstructed as
  `sqrt(max(0, 1 - a²-b²-c²))`. Output order is `[w, x, y, z]` (same as our PLY
  `rot_0..3`). Tag outside 252..255 = identity. (V3 uses an exp-map; not used by this bundle.)
- **Scales**: RGB bytes index the 256-entry `scales.codebook`; codebook values
  are **log** scales (range -10..4.3), same convention as PLY `scale_*`.
- **sh0**: RGB bytes index the 256-entry `sh0.codebook` = **f_dc** (range
  -4.4..8.5), so colour = `0.5 + SH_C0 * f_dc` exactly as the PLY path. Alpha byte
  = **linear opacity** `i/255` (V2). Our PLY code's `opacity_linear` branch: no sigmoid.
- **SH (3 bands, 45 coefficients)**: `shN.count` = 65536 palette entries, label =
  16-bit `lo | hi<<8` from `shN.files[1]`. Centroid texture is 960 x 1024 = 64 x
  15 per palette row band; `cy = label // 64`, `cxBase = (label % 64) * 15`,
  coefficient `j` for channel `c` reads texel `(cy, cxBase+j)` R/G/B
  and maps through `shN.codebook` (256 entries). Output layout is channel-major:
  `f_rest[c*15 + j]`, matching our PLY `f_rest_*` order.
- **Counts**: each chunk `meta.json` has its own `count` (`0_0` = 524,333).
  Sum over all 189 chunks = 106,517,049 = all 7 levels. Level 0 from the tree =
  1,483 refs = **53,677,882** splats, matching `lod-meta.json` `counts[0]`.
- **Texture sizes (chunk 0_0)**: means/quats/scales/sh0 = 728 x 724 (524,672
  texels, covers count); shN labels 728 x 724; centroids 960 x 1024.
- **Chunk meta** has `version 2`, `means`, `scales`, `quats`, `sh0`, `shN`
  (`bands`, `count`, `codebook`, `files`). No `opacity.max`; no `blind` data.
- **Validation**: decoded level-0 slice of chunk `0_0` (offset 0, count 931) lies
  **100 %** inside its tree bound. Quaternions have unit norm on all 524,333
  rows; no NaN; log-scale -10..4.34; opacity 0.004..0.996.
- **Frame (gate R1 closed)**: like-for-like percentile check, SOG level-0
  positions (53.7 M) vs PLY evenly sampled across the file (2 M rows):
  medians x -18.41 vs -18.37, y 0.86 vs 0.85, z 8.72 vs 8.54; p25/p75 agree
  within ~0.5. The SOG positions are in the **same frame as the PLY decoder
  input**, so the existing PLY world fix applies unchanged. No axis flip.

### 2b. Measured baseline (phase 0)

| Item | Result | Source |
|---|---|---|
| PLY decode, dragon.ply (93 MB, 395,350 splats) | 0.33 s = 1.18 M splats/s, 279 MB/s | `phase0_baseline.py` (`load_payload`) |
| PLY decode, piazzo.ply (1.18 GB, 4,998,001 splats) | 4.12 s = 1.21 M splats/s, 286 MB/s | same |
| SOG chunk decode, `0_0` (524,333 splats, all SH) | 1.07 s = 0.49 M splats/s (**slower than PLY**; SH palette loop is Python, to optimise) | `phase0_probe.py` |
| Full level-0 positions, all chunks | 225 s for all 7 levels (106.5 M) in the probe | `phase0_frame.py` |
| Disk-read floor, 12 GB PLY at 286 MB/s | ~42 s | derived |
| SOG disk read, 1.67 GB | ~6 s | derived |
| GPU texture upload, 16.8 MB, RTX 2060 | 1.5 ms = **~11 GB/s** (pre-packed data) | `moderngl` standalone |
| GPU | NVIDIA GeForce RTX 2060, **6 GB VRAM**; GL 3.3 standalone context | `moderngl` |

Consequences for the plan:
- Upload bandwidth is not the bottleneck; the **CPU packing** in
  `SplatGpu.upload` (and decode) is. The LOD design must keep per-frame CPU
  work bounded, not just transfer.
- The SOG bundle reads ~7x fewer bytes but decodes ~2.3x slower per splat in
  the current prototype. Only the coarse levels are needed up front (level 6 =
  838,717 splats ~1.7 s CPU), so the first-visible target is reachable. Full
  detail needs the SH decode vectorised (phase 1 task).
- Full-detail chunk size (corrected from D2, which said ~17 MB): 524k splats x
  (16 B core + 24 B shape + 128 B SH) ~ **88 MB per chunk** at full detail. The
  4 GB cache holds about 45 full-detail chunks; a 6 GB card needs headroom
  for the rest of the app, so the default budget must stay below the cache cap.
- The current single-record path (9 GB) cannot fit on this 6 GB card at all.

Remaining measurements that need the app window (not done in phase 0): first-sort
time per chunk, end-to-end first-visible time, steady FPS. These are deferred to
phase 2/3 gates and are not claimed here.

## 3. Design decisions

D1. **One manifest node per bundle.** The scene keeps a single `kind: "splat-lod"`
    entry pointing at `lod-meta.json` (or its folder). Selection, picking, the
    gizmo, outliner, undo and save all keep working on that one node. Its AABB
    is the tree root bound (robust, like `_splat_recompute`). Chunks are an
    internal runtime detail and are NOT written to scene.json.

D2. **Chunk = GPU record.** Each (chunk, LOD level) pair is one `SplatGpu`-style
    record in the existing `GpuCache` (keyed by `sha1(chunk_file, level, offset,
    count)`). Records fit the 4 GB cap individually (a 524k-splat chunk is
    ~88 MB of textures at full detail; corrected in phase 0 from ~17 MB). The
    cache evicts LRU as today.

D3. **Same payload schema.** Each decoded (chunk, level) slice produces the
    payload dict the existing `SplatGpu` already consumes (`n`, `center`,
    `alpha`, `scale`, `quat`, `color`, SH fields, `robust_min/max`, `has_sh`,
    `sha`). Reuse `_finalize`/`_bbox_and_percentiles` from `assets/splat_math.py`
    so robust stats match the PLY path. `SplatGpu` and the shaders stay unchanged.

D4. **Coordinate frame.** Decode into the same world frame the PLY loader uses
    (Y-up world). Verify against a known capture in phase 0: a chunk's bbox must
    overlap the same region as the PLY bbox for the same scene. Do NOT apply the
    Y-down fix blindly; check the bundle's `asset`/generator conventions first.

D5. **LOD selection per frame, on the GPU-visible set.** Walk the tree from the
    root each paint (cheap: ~189 leaves). For each node, project its AABB radius
    to screen pixels using the existing `frustum_planes`/`aabb_visible` culler.
    Pick the finest level whose projected chunk size is above a threshold
    (`SPLAT_MIN_PX`-style gate), then clamp to a global drawn-splat budget (reuse
    `SPLAT_DETAIL_ADAPTIVE` budgets from `viewport_splat_lod.py`). Add hysteresis
    (a level changes only past a 25 % deadband, same idea as `SPLAT_LOD_BAND`).

D6. **Progressive loading order.** Stage A: load level 6 (838,717 splats total,
    all visible chunks) so the scene appears quickly. Stage B: refine nearest
    chunks to finer levels, nearest first, within the per-frame upload budget
    (`SPLAT_UPLOAD_BYTES`/`SPLAT_UPLOAD_MS`). Stage B never blocks the UI.

D7. **Sorting.** Per-chunk sort is simple but mis-orders blending between chunks.
    Preferred: sort chunk records back-to-front by chunk centroid each frame and
    draw them in that order; within a chunk, use the existing sorter. Whether this
    is visually acceptable is an OPEN QUESTION (section 8) to settle with a
    screenshot test before phase 4 is accepted.

D8. **Progress UI** (answers the earlier "gap" question). The overlay (`loading.py`)
    closes when Stage A is drawn, not when decoding ends. Stage B is shown as a
    non-blocking status line ("refining N/M chunks"), not a modal wheel.

D9. **Flag gate.** The new path is behind `MINDMAP_SPLAT_LOD=1` (and a CLI /
    menu toggle later) until acceptance. The PLY and single-file paths are not
    modified in behaviour.

## 4. New and changed modules (module size rule: <= 500 lines each)

| Module | Status | Responsibility |
|---|---|---|
| `src/mindmap/assets/sog_lod.py` | NEW | Parse `lod-meta.json` tree; load chunk `meta.json`; decode WebP textures + codebooks into a per-(chunk, level) payload. Pure CPU, Qt-free, GL-free (like `assets/splat.py`). |
| `src/mindmap/assets/sog_lod_tree.py` | NEW (if `sog_lod.py` nears 500 lines) | Tree walk, LOD selection math (CPU oracle, testable without GL). |
| `src/mindmap/app/viewport_splat_lod_bundle.py` | NEW | Viewport mixin: bundle node lifecycle, stage A/B queues, per-frame LOD pick, record cache keys. Kept out of `viewport_splats.py` (already ~440 lines). |
| `src/mindmap/app/viewport_splats.py` | CHANGED (minimal) | Dispatch `kind == "splat-lod"` to the bundle mixin; no behaviour change for `splat`. |
| `src/mindmap/app/viewport_assets.py` | CHANGED (minimal) | Recognise `splat-lod` in `_new_asset_node` / `asset_load_rows`. |
| `src/mindmap/app/loading.py` | CHANGED | Close the wheel after Stage A; expose "refining" status. |
| `src/mindmap/io/` (scene schema) | CHANGED | Accept `kind: "splat-lod"` with a path; schema note in `Functions.md`. |
| `Functions.md` | CHANGED (mandatory) | User-visible behaviour: entry kind, flag, progress, known gaps (section 9). |

Any new file must stay under 500 lines (`tests/test_architecture.py`).

## 5. Phases and acceptance gates

Each phase ends with: `.\.venv\Scripts\python.exe -m pytest tests -q` green,
`graphify update .` run, `Functions.md` updated where user-visible, and a
status-log entry below.

**Phase 0 - Format facts and baseline (no app code). DONE 2026-12-16; results in 2a/2b.**
- Verify the chunk texture layouts (means u16 split, quats smallest-three in
  RGBA, scales/sh0 codebook indices, shN palette layout, opacity in sh0 alpha)
  against the splat-transform source or its docs. Write the findings into this
  file under section 2.
- Decode chunk `0_0` standalone and check: count == 524333, bbox inside the
  tree bound for that chunk, no NaN, opacity/scale ranges sane.
- Baseline: time decode and upload per chunk; record the first-sort time and
  FPS on the current single-record PLY path for a smaller scene. Put numbers in
  section 10.
- Gate: decoder notes and baseline numbers recorded; no app code merged.

**Phase 1 - Decoder (assets/sog_lod.py), with tests.**
- Parse tree, select (chunk, level) slices, decode to the D3 payload.
- Tests: a committed tiny fixture bundle (1 chunk, a few thousand splats, made
  with splat-transform) decodes to the expected count, bbox, and SH shape; tree
  walk returns the expected leaves for a camera-free query; malformed meta
  raises a clean error that the quarantine path can catch (`AssetError`).
- Gate: tests green; decode of `0_0` at level 0 completes and is recorded.

**Phase 2 - Chunk records in the cache (no LOD yet).**
- Stage A only: load every chunk at level 6, upload through the existing
  upload-slice path, draw all of them with no culling beyond `aabb_visible`.
- Gate: the heavy scene shows splats at level 6 within the gate time in
  section 10 (target to be set from the phase 0 baseline); VRAM stays under the
  cache cap; no regression in the PLY tests.

**Phase 3 - LOD selection and progressive refinement.**
- Per-frame projected-size LOD choice with hysteresis, global budget, Stage B
  refinement under the per-frame upload budget.
- Gate: FPS at the default view meets the budget in section 10 on the heavy
  scene; no visible popping beyond the hysteresis band (checked by a fixed
  camera screenshot diff before/after refinement).

**Phase 4 - Sorting across chunks and blending check.**
- Implement D7 (back-to-front chunk order). Resolve OPEN QUESTION Q1.
- Gate: a fixed-camera screenshot of an overlap region shows no visible seam
  or wrong ordering compared with a reference render of the PLY path on a small
  scene.

**Phase 5 - UI and scene integration.**
- Overlay: close after Stage A; "refining" status line; flag/menu entry.
- Picking, outline, gizmo, undo, save/load of the `splat-lod` entry.
- Gate: save -> reload round trip keeps transform and selection; `Functions.md`
  documents the entry kind and flag.

**Phase 6 - Default-on decision.**
- Only after phases 0-5 are green and the heavy scene meets section 10 targets
  on the reference machine. Until then the flag stays opt-in.

## 6. Test plan

- Unit (no GL): `tests/unit/test_sog_lod_decode.py` (fixture bundle),
  `tests/unit/test_sog_lod_tree.py` (tree walk, selection math, hysteresis).
- Integration (headless Qt): load a bundle entry through the staged flow; the
  overlay closes after Stage A; the node reaches `ready`.
- Architecture: existing 500-line test covers all new modules.
- Manual / GPU (not in CI): heavy-scene FPS and VRAM, recorded in section 10.
- Fixture: keep the fixture under `tests/fixtures/sog_lod_tiny/`; if it cannot
  be generated, the decoder tests skip with a clear reason (never silently pass).

## 7. Risks

- R1 Frame coordinate or axis mismatch between SOG and PLY (D4). Mitigation:
  phase 0 bbox overlap check before any rendering work.
- R2 Cross-chunk blending artifacts (D7 / Q1). Mitigation: phase 4 gate.
- R3 CPU decode cost of SH palette lookups on 524k-splat chunks. Mitigation:
  measure in phase 0; decode in slices like `SplatDecoder.step` if needed.
- R4 Level-6 coarse view looks wrong (too few splats to read the scene).
  Mitigation: choose the coarsest level by visual check; the level is data, not code.
- R5 GPU VRAM at full detail on a mid-range card even with LOD budgets. The
  compressed-on-GPU path is out of scope (section 9); if the budget cannot hold
  the nearby full-detail chunks, lower the budget rather than the quality gate.
- R6 Scene file churn: a bundle path that moves breaks the entry. Mitigation:
  store the path relative to the scene, like existing GLB/splat manifests.

## 8. Open questions (decide before the phase noted)

- Q1 (phase 4): is back-to-front chunk ordering enough, or do we need a single
  global sort across visible chunks?
- Q2 (phase 3): default LOD budget (drawn splats) for the target GPU. Start from
  `SPLAT_DETAIL_ADAPTIVE` and tune with measurements.
- Q3 (phase 5): should the bundle be addressed by `lod-meta.json` or by its
  folder? Default: the JSON path, to match existing manifest style.
- Q4 (later): export to the standalone HTML viewer. Out of scope now; recorded
  as a known gap in `Functions.md` section 13 when the feature lands.

## 9. Out of scope (explicitly)

- Export/HTML viewer support for `splat-lod` (known gap until a later plan).
- SPZ, compressed PLY, `.ksplat`, or any other format.
- Keeping compressed textures on the GPU and decoding in the shader.
- Changing the behaviour of the existing `splat` (PLY / single SOG) path.
- Converting our own PLY to SOG with splat-transform (the downloaded bundle is
  used as-is; conversion is a separate decision).

## 10. Targets and measurements (fill in during phases 0-3)

| Metric | Baseline (PLY path, smaller scene) | Heavy scene target | Measured |
|---|---|---|---|
| Time to first visible splats | PLY: ~42 s disk floor + decode for 12 GB (not run end to end) | <= TBD s (set in phase 2) | not measured |
| Decode time per chunk, level 6 | - | TBD | not measured (level 6 = 838,717 splats total, ~1.7 s CPU at current rate) |
| Decode time per chunk, level 0 | - | TBD | 1.07 s per 524k chunk (all SH), prototype |
| PLY decode throughput | 1.2 M splats/s | - | 1.18 / 1.21 M splats/s measured |
| Steady FPS at default view | TBD (needs app window) | >= TBD fps | not measured |
| Peak VRAM (splat cache) | TBD | <= 4 GB cap; card has 6 GB | cap 4 GB, card 6 GB |
| First-sort time on a chunk | TBD (needs app window) | TBD | not measured |
| GPU upload bandwidth | - | - | ~11 GB/s (16.8 MB write, RTX 2060) |

Targets are placeholders until phase 0 provides a baseline. Do not claim a
target met without a recorded measurement here.

## 11. Fallback contract

- Every phase is merged only when its gate is recorded in section 12. A failed
  gate means: stop, record the failure, and either fix within the phase or roll
  back that phase's commits. Do not start the next phase on a red gate.
- The flag `MINDMAP_SPLAT_LOD` keeps the existing `splat` path as the default
  until phase 6. Turning the flag off must restore today's behaviour exactly.
- If the bundle path proves not viable (for example R1 or R5 cannot be resolved),
  the fallback is the existing single-file path with a documented budget
  reduction, plus a decision note here. The LOD bundle is then parked, not deleted.

## 12. Status log

- 2026-12-16: plan written. No code changed.
- 2026-12-16: **Phase 0 done.** Format verified against splat-transform
  `read-sog.ts` / `read-lod.ts` and a standalone prototype (section 2a). Frame
  check passed (R1 closed: same frame as PLY, existing axis fix applies).
  Baselines recorded (section 2b, section 10). Corrected D2 chunk size (~88 MB at
  full detail). Gate passed: decoder notes and baselines recorded; no app code
  merged. Scratch scripts live in `%TEMP%\opencode\phase0_*.py`, not in the repo.
  Open items carried into phase 1: vectorise SH palette decode (0.49 M/s today);
  measure first-sort and FPS in the app window in phase 2/3.
- 2026-12-16: **Side change (not a phase): SH degree config.** `config/mindmap.json`
  `splat.sh_degree` (0–3, default 3) via `src/mindmap/config.py`. Texel stride and
  shader bands follow the degree (`render/splatpack.sh_stride`, uniforms
  `u_sh_stride`/`u_sh_deg`). Default 3 is unchanged (620 tests green). The LOD
  bundle path (phase 1+) must honour the same setting when it builds records.

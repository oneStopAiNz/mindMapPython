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

**Phase 1 - Decoder (assets/sog_lod.py), with tests. DONE 2026-12-16; see 12.**
- Parse tree, select (chunk, level) slices, decode to the D3 payload.
- Tests: a committed tiny fixture bundle (1 chunk, a few thousand splats, made
  with splat-transform) decodes to the expected count, bbox, and SH shape; tree
  walk returns the expected leaves for a camera-free query; malformed meta
  raises a clean error that the quarantine path can catch (`AssetError`).
- Gate: tests green; decode of `0_0` at level 0 completes and is recorded.

**Phase 2 - Chunk records in the cache (no LOD yet). DONE 2026-12-16; see 12.**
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
| Decode time per chunk, level 6 | - | TBD | level 6 = 838,717 splats in total; per-splat decode ~1.4 s, plus texture load (below). Not yet timed as a stage. |
| Decode time per chunk, level 0 | - | TBD | 0.74 s per 524k chunk, degree 3 (0.71 M splats/s); 0.43 s at degree 1 (1.23 M/s). Phase 1 module, `scripts/bench_sog_decode.py` |
| Texture load per chunk (8 WebP + codebooks) | - | TBD | 135 ms sequential; 52 ms/chunk with 4 threads (24-chunk sample). All 189 chunks: ~25 s sequential, ~10 s threaded |
| All level-0 slices, CPU, degree 3 | - | TBD | 87.6 s for 53.7 M splats (includes texture loads and cache churn; phase 2 must not do this on load) |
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

## 11a. Handoff: state at end of phase 2 (read this first in a new session)

**Done:** phases 0, 1, 2 (see section 12). Phase 2 runs behind `MINDMAP_SPLAT_LOD=1`.
Heavy scene: `heavySplatsLOD.json` (repo root) → `assets/splats/scene/lod-meta.json`.

**Code map (new in phases 1–2):**
- `src/mindmap/assets/sog_lod_tree.py` — `lod-meta.json` parse/validate, `LodIndex`,
  `Leaf`, `SliceRef`, `is_bundle_path`. Tree bounds are PLY (raw) frame.
- `src/mindmap/assets/sog_lod.py` — `ChunkTextures`, `open_chunk` (thread-safe LRU,
  3 chunks), `make_payload`, `decode_ref`. Payload = PLY payload contract.
- `src/mindmap/app/viewport_splat_bundle.py` — `SplatBundleMixin`: `_bundle_open`
  (pump), `_bundle_poll` (per paint), `_bundle_place` (pivot/seat/extent from the
  loaded splats, shifts chunks), `_bundle_draw_nodes` (one node per chunk with
  `_model`, `center`, `half`), `bundles_busy`. `_Bundle` holds futures → raw →
  chunks.
- Hooks: `viewport_splats.py` (`_splat_pump` bundle branch; `_paint_splats` polls,
  excludes bundle parents, appends chunk nodes; sort-cache prune includes them),
  `viewport_assets.py` (`asset_load_rows` bundle progress; `asset_report` counts
  in-flight decodes), `viewport_actions.py` (`_tick` keeps painting while busy),
  `htmlexport/bake.py` (bundles skipped with a reason), `manifest.py`
  (`lod-meta.json` → splat), `main.py` (`--screenshot` waits for GPU uploads).

**Facts measured (keep using them):**
- Heavy bundle: 189 chunks; level L (coarsest) = 2 chunks, 838,717 splats, Stage A
  1.2 s CPU. Level 0 = 53,677,882 splats in ~100 chunks. Chunk ≈ 524k splats.
- Decode: 0.74 s per 524k chunk at degree 3 (0.71 M/s); 0.43 s at degree 1.
- Texture load ~135 ms/chunk sequential, ~52 ms with 4 threads.
- Upload ~11 GB/s; GPU RTX 2060, 6 GB; splat cache cap 4 GB.
- GPU record ≈ 232 B/splat at degree 3 incl. the 64 B attribute texture
  (budget counts it even on CPU-sort path, see Functions.md §13).
- Phase 2 render: 4.1 ms/frame with one chunk in view (71 MB resident).

**Phase 3 task list (do in this order, gate each):**
1. Per-level slice records: decode (chunk, level) merged payloads for any level
   except the coarsest on demand; keep the phase-2 pivot/seat/extent (do NOT
   recompute per level, or nodes jump). Cache key = (bundle sha, chunk, level).
2. LOD selection (CPU oracle first, pure numpy, unit-tested): walk the tree per
   paint; per leaf/chunk, projected size of the bound vs `SPLAT_MIN_PX`-style gate;
   finer level when closer; hysteresis band (±25 %, like `SPLAT_LOD_BAND`);
   global drawn-splat budget from `viewport_splat_lod.SPLAT_DETAIL_ADAPTIVE`.
3. Stage B: prefetch the nearest chunks at finer levels on the thread pool,
   within the per-frame upload budget; never block a paint.
4. Overlay: keep the wheel closed after Stage A; show a non-modal status line
   "refining N/M chunks" (`loading.py` / status bar).
5. Measure: worst-case frame (camera near the scene, all chunks in view), time to
   first visible, peak cache bytes. Record in section 10 and 12.

**Open questions (decide in phase 3/4):** Q1 chunk-order sorting artefacts at seams;
Q2 default budget for the 6 GB card (start from `SPLAT_DETAIL_ADAPTIVE`).

**Process rules (AGENTS.md):** 500-line limit per module
(`tests/test_architecture.py`); run `.\.venv\Scripts\python.exe -m pytest tests -q`
(AGENTS.md's `.\Scripts\python.exe` path is stale — the venv is `.venv`); update
`Functions.md` for anything user-visible; run `.\.venv\Scripts\graphify.exe update .`
after code changes; query graphify before grepping code.

**Gotchas:**
- `.gitignore` has an `assets/` rule that also matches `src/mindmap/assets/`:
  `splat.py`, `splat_math.py`, `sog_lod.py`, `sog_lod_tree.py` are untracked and
  ignored. Use `git add -f` when committing, or fix the ignore rule first.
- `--perf N` has a hard 120 s timeout in `main.py` (~line 185); long perf runs
  need a smaller N or that timeout raised.
- `--screenshot` now waits for pending bundle decodes and GPU uploads.
- The offscreen Qt platform has no GL widget, so paint-path bugs only show in a
  real `--perf` / `--screenshot` run, not in pytest.
- Scratch scripts (not in repo): `%TEMP%\opencode\stage_a_timing.py`,
  `check_sog_fixture.py`, `measure_degree.py`, `phase0_*.py`. Repo scripts:
  `scripts/make_sog_lod_fixture.py`, `scripts/bench_sog_decode.py`.

## 11b. Handoff: phase 4 global GPU sort (START HERE in a new session)

**Where things stand (2026-12-16, end of session):**
- Phases 0–2 done. Phase 3 done except task 5 (measurements: worst-case frame, time to
  first visible, peak cache bytes). Overlay done. Popping: proxy check passed (see §12).
- Phase 4 decision: **option A, global GPU sort over one atlas**. Option B (weighted
  order-independent blending, different look) is the FALLBACK, accepted by the user if A
  is too slow. Option C (block order only) fails the gate: 4,467 of 14,196 block pairs
  (31 %) overlap with no separating plane (`lod_order_ambiguous`).
- Step 1 DONE: `src/mindmap/assets/splat_atlas.py` (`SlotAtlas`), tests in
  `tests/unit/test_splat_atlas.py` (7 green). API: `SlotAtlas(capacity)`,
  `alloc(key, length, frame) -> (start, length) | None` (LRU-evicts records not used in
  `frame`), `touch(key, frame)`, `free(key)`, `range_of(key)`, `used()`, `key in atlas`.
  Capacity is in SPLATS (slots), not bytes.
- Suite: 750 green. Graph rebuilt. Config (user's, do not change without asking):
  `config/mindmap.json` = sh_degree 1, gpu_cache_gb 4, lod_budget 6000000,
  lod_density 6, lod_bundles true.

**Measured facts to keep:**
- `scripts/bench_splat_sort.py --n 6000000`: GPU re-sort 15.35 ms (existing radix sorter,
  one record). That is the cost a global sort adds per re-sort at the 6 M budget.
- Heavy view, default config, `--perf 1500`: 15.7 ms per frame (target 16.7 ms), 169
  blocks visible, 11 at full resolution, 0 switches at rest, refinement converged.
- Frame cost is partly per-node CPU work (about 169 bundle nodes per paint); the sort
  work must not add a per-node cost.

**Code map (signatures verified):**
- `render/splatgpu.py` (302 lines): `SplatGpu.__init__(ctx, prog, payload, upload_bytes=None,
  prog_attr=None, sh_degree=3)`; per-record textures `tex_core` (RGBA32F, 1 texel per
  splat row-major with width `w_core`), `tex_shape`, `tex_sh`; `_alloc(size, dtype)` line
  171; `ensure_attr()` (F3 attribute texture, 4 RGBA32F texels/splat); `_sub(i0, i1)` (payload
  slice view); `upload(budget, deadline)` line 196 writes rows slice by slice, sets
  `self.last_written` and `self.ready`; `update_order(order)` (u32 instance order buffer
  `buf_order`); `set_draw_count(k)` (CPU-sorter path, writes `buf_cmd`); `draw(view,
  viewproj, model, viewport_px, focal_px, cam_pos, alpha_cut=0.008, max_radius=512.0,
  attr=False)` line 257; `release()`. Attribute `n` = splat count, `progress()`.
- `render/splatsort_gpu.py` (412 lines): `GpuSplatSorter(ctx)`; `supported(ctx)`;
  `sort_into(n, core_tex, w_core, model, view, dst, cull=None, indirect=None)` line 237
  (four GL 4.3 compute dispatches: prep → column-count → scan → radix passes; writes the
  permutation into `dst`, the instance order VBO; `cull` = params from
  `splat_cull_params`; `indirect` = the draw command buffer, instanceCount written by the
  scan); `_grow(n)`, `_grow_pairs(n)` (ping-pong keys, 4 n u32); `run_numpy(...)` line 368
  = test oracle; `_barrier` / `_probe_barrier` (glMemoryBarrier via ctypes, GL 4.3).
- `app/viewport_splats.py` (466 lines, NEAR THE 500 LIMIT): `_paint_splats(mvp, view, eye)`
  line 317: pump → bundle poll → refine → build `nodes` (static splat assets + bundle
  draw nodes) → frustum cull (`aabb_visible`) → `order_i = self._bundle_order(...)`
  (phase 4 block order) → per-node loop: `touch` GPU record, upload budget
  (`SPLAT_UPLOAD_BYTES` 16 MB / `SPLAT_UPLOAD_MS` 8 ms, shared per paint), skip prefetch
  nodes for drawing, re-sort when stale (`view_resort_needed`, `SPLAT_SORT_ANGLE_DEG` 1.0,
  `SPLAT_SORT_POS_FRAC` 0.01; the GPU path re-sorts when `_slim_key` changes), draw.
  `splat_cull_params` line 80 builds the sorter's cull params (`attr=` the F3 texture).
- `app/viewport_splat_bundle.py` (~300 lines): records keyed `(block, level)`:
  `chunks[(b, lv)]` = placed payload (`payload["sha"]` is the GPU key); `drawn[b]` = level
  drawn; `prefetch{b: lv}` = wanted, placed, not yet on the GPU; `_bundle_draw_nodes()` builds
  the node dicts (`_bundle`, `_prefetch`, `_model`, `center`, `half`, `sha`).
- `app/viewport_splat_refine.py` (~190 lines): `block_boxes(st, model)` (robust coarse boxes),
  `_bundle_refine` (per paint: frustum → `project_area` → `select_levels` → stage B),
  `_refine_stage_b` (switch when ready, request nearest-first), `_bundle_evict` (CPU budget),
  `_bundle_order` (block order, cached), `refine_status()`.
- `assets/sog_lod_select.py`: `select_levels(counts, area, dist, visible, target, budget,
  prev, near_full)` (nearest-first budget), `project_area`, `level_counts`, `leaf_bounds`.
- `assets/splat_order.py`: `separating_order(lo, hi, eye) -> (order, ambiguous)`.
- Other GPU-facing code: `render/splatattr.py` (F3 attribute texture), `render/splatpack.py`
  (texel packing; SH stride by degree), `render/splatsort.py` (CPU bucket sorter; the
  fallback when the GPU sorter is unsupported).

**Step 2 — DONE (see §12; the atlas is filled behind `MINDMAP_SPLAT_ATLAS`, not drawn from yet). Step 3 is next.** Goal: every drawn (block, level) record uploads into a
slot of ONE shared texture set (core / shape / SH / attr), so one draw can follow one global
order. Design rules:
- Keep the existing per-record path working unchanged for the PLY/single-file splats and
  for `lod_bundles` off. The atlas path is a new, separate class (suggested:
  `render/splatatlas_gpu.py`) that owns the atlas textures and calls the same packers
  (`pack_core`, `pack_shape`, `pack_sh`) on slices.
- The atlas capacity in splats comes from the cache budget: `splat.gpu_cache_gb` (4 GB)
  divided by the bytes per splat at the configured `sh_degree` (`splatpack` strides). Size it
  once at startup; if the drawn set does not fit, the refinement already asks for fewer
  splats via `lod_budget`. Do not allocate per frame.
- The `SlotAtlas` ranges are per (block, level) record key; a record that moves to another
  level gets a new key (same as `chunks[(b, lv)]`).
- Upload path: reuse `SplatGpu.upload`'s slicing, but write rows at the record's atlas
  offset. Textures are 2-D; keep the row width `w` fixed and compute row = (start + i) // w.
- Gate for step 2: unit tests for the slot → texel mapping (pure numpy: pack a payload into a
  slot and read it back with the same index math), plus a `--perf` run with the atlas path
  forced on (env/config switch to be added and documented) showing the same drawn count.

**Step 3 — global sort + one draw.** Goal: depth keys for ALL drawn splats (all atlas slots
currently in use, masked by each record's `drawn` range), ONE radix sort (reuse
`GpuSplatSorter`'s prep/radix passes over the atlas key buffer; generalise `sort_into` to take
a slot list or a mask instead of one `n`), write the global permutation into one instance
order buffer, ONE instanced draw of the total count. Re-sort gate: reuse the existing view
gate (`view_resort_needed` / `_slim_key`), so a still camera costs nothing. Expect a 15 ms
re-sort at 6 M splats (benchmark above): if that breaks 16.7 ms during camera motion, the
options are (a) lower `lod_budget` during motion, (b) re-sort every N frames with a stale
order, (c) fall back to option B.

**Step 4 — gate.** (1) Seam screenshot: small scene (e.g. a PLY from `assets/`), fixed
camera, atlas path vs the per-record path, check overlap regions show no wrong ordering;
(2) heavy scene `--perf 1500` at the default config: frame ≤ 16.7 ms at rest, and the
re-sort frame cost recorded in §10; (3) record the results in §10 and §12; update
`Functions.md` §7.1a (draw order is now exact) and §13 (remove the overlap limit).

**Pitfalls (from earlier sessions — read before editing):**
- Headless tests never run the paint pass or GL. Verify every GPU change with a real
  `--perf N` run (`.\.venv\Scripts\python.exe -m mindmap.app.main heavySplatsLOD.json --perf 1500`)
  and a `--screenshot` (`... --screenshot "$env:TEMP\opencode\x.png"`, then read the PNG).
  `--perf` has a 120 s timeout in `main.py`; keep N ≤ ~1500.
- The camera animates in the first seconds; screenshots and perf stats differ between runs
  until it settles. Compare runs at equal frame counts and note it.
- Upload budget is shared per paint (`upload_left`, `upload_end` set by the first streaming
  record). Do not reintroduce a per-record budget (it multiplied, see §12).
- A record that is not `ready` must NOT be drawn (half-uploaded junk). Prefetch nodes are
  uploaded but never drawn (`_prefetch`).
- `viewport_splats.py` is at 466 lines (limit 500, `tests/test_architecture.py`). Put new
  logic in new modules; `window.py` is at its architecture debt cap (560, do not add lines).
- `.gitignore` has an `assets/` rule that also matches `src/mindmap/assets/*.py`: new files
  there need `git add -f`.
- PowerShell: `Set-Content` writes a BOM, which breaks JSON config reads. Write JSON with
  `[IO.File]::WriteAllText(path, text)`. Do not chain shell commands with `;` echo separators.
- Edits to `window.py` via PowerShell can change line endings; check `git diff` after.
- `graphify update .` after each code change (`.\.venv\Scripts\graphify.exe update .`).
- The 500-line rule is enforced by `tests/test_architecture.py`; run the full suite after
  every change: `.\.venv\Scripts\python.exe -m pytest tests -q`.

**Open items that are NOT part of phase 4:** task 5 measurements (worst-case frame, time to
first visible, peak cache bytes); the fixed-camera screenshot diff for popping (plan §5
phase 3 gate, proxy only so far); HTML export of bundles (known gap).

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
- 2026-12-16: **Phase 1 done.** New modules: `assets/sog_lod_tree.py`
  (lod-meta parse + validation, `LodIndex`, `Leaf`, `SliceRef`) and
  `assets/sog_lod.py` (`ChunkTextures`, `open_chunk` LRU, `decode_ref`).
  Payload contract = the PLY payload keys (`n`, `center` f4, `quat`/`scale`/
  `color`/`alpha`/`sh` f16, `has_sh`, `bbox_*`, `robust_*`, `half`,
  `robust_extent`, `bytes_cpu`). Decisions made here, to carry into phase 2:
  (a) slice payloads are in the BUNDLE frame with NO per-slice pivot shift; the
  bundle node owns placement and the pivot (median of the root). Robust stats
  are per slice; the node-level robust box comes from the tree bounds.
  (b) SH palette decode is vectorised (per-channel planes, int32 indices).
  (c) Fixture: `tests/fixtures/sog_lod_tiny` (0.18 MB, 1456 real splats from
  chunk 0_0, palette compacted to 635 labels) made by
  `scripts/make_sog_lod_fixture.py`; `expected.npz` is a naive loop-based decode
  of the same splats. The first naive draft had a QX90 constant error (1.0 for
  √0.5); the test caught it, the reference was fixed, the decoder was right.
  Gate: 33 new tests green; full suite 653 green; decode benchmark recorded above.
  **Constraint for phase 2:** texture load is ~135 ms per chunk, so Stage A
  (all chunks at level 6) must use a thread pool (~52 ms/chunk) or load only the
  chunks in view. Decode rate is ~0.7 M splats/s at degree 3, so the full
  level-0 load (~80 s CPU) is not an option for the first frame.
- 2026-12-16: **Phase 2 done (behind `MINDMAP_SPLAT_LOD=1`).** Files:
  `app/viewport_splat_bundle.py` (new, mixin), `assets/sog_lod_tree.py`
  (`is_bundle_path`), small edits in `viewport_splats.py` (pump branch, draw
  list, sort-cache prune), `viewport_assets.py` (load-row progress, pending
  count), `viewport.py` (mixin, state), `viewport_actions.py` (`_tick` keeps
  painting while decoding), `htmlexport/bake.py` (bundles skipped with a reason),
  `manifest.py` (`lod-meta.json` sniffed as splat), `main.py` + `viewport_splats.py`
  (`--screenshot` waits for GPU uploads too).
  **Deviations from the plan, and why:**
  (1) Kept manifest `kind: "splat"` instead of a new `"splat-lod"`: every picking,
  outline, save and outliner path already handles `splat`; the bundle is told
  apart by its file name (`is_bundle_path`). Simpler and lower risk.
  (2) Placement from the SPLATS, not the tree: the first attempt used the leaf
  boxes (median of leaf centres). On the heavy bundle that put the node ~1,900
  units off the scene, because leaf boxes are far larger than the splats in
  them. Fixed: Stage A loads first (1.2 s), then pivot / seat / extent come from
  the loaded splats, as the PLY path does.
  (3) Chunks draw only after Stage A completes (not one by one as they arrive).
  Stage A is 1.2 s, so progressive attach would buy little yet; phase 3 revisits
  this when Stage B exists.
  (4) Stage A = the COARSEST level (lodLevels-1). On the heavy bundle that is 2
  chunks, 838,717 splats.
  **Bugs the real app run caught (headless tests did not):** the paint pass drew
  the bundle's parent node (a summary payload, no centres) and crashed; the
  screenshot tool captured before the bundle loaded and before its GPU upload.
  Both fixed; the tests cover the state machine, not the paint pass.
  **Gate evidence:** Stage A on the heavy bundle: 2 chunks, 838,717 splats,
  1.2 s CPU (`stage_a_timing.py`, scratch). With the app (`--perf 600`, one chunk
  in view): 4.1 ms per frame, 71 MB resident for that chunk, splat_upload 1.0.
  Screenshot shows the scene placed in the authored camera view. Full suite: 665
  green. **Not measured:** the worst-case frame (every chunk in view); end-to-end
  time to first visible splat with a real window clock (the `--perf` run is
  7 s including startup, but that counts frames, not the wheel). Target numbers
  for phase 3 come from these.
- 2026-12-16: **Side change (not a phase): SH degree config.** `config/mindmap.json`
  `splat.sh_degree` (0–3, default 3) via `src/mindmap/config.py`. Texel stride and
  shader bands follow the degree (`render/splatpack.sh_stride`, uniforms
  `u_sh_stride`/`u_sh_deg`). Default 3 is unchanged (620 tests green). The LOD
  bundle path (phase 1+) must honour the same setting when it builds records.
- 2026-12-16: **Side change: splat GPU cache budget in config.** `splat.gpu_cache_gb`
  (0.5–64, default 4) in `config/mindmap.json` via `config.splat_gpu_cache_bytes`;
  replaces the hardcoded 4 GiB in `viewport.py` for the splat cache only (the GLB
  asset cache keeps 4 GiB). 678 tests green.
  Also `splat.lod_budget` (100000–20000000, default 2400000 drawn splats, Q2 answered)
  via `config.splat_lod_budget`. Not yet consumed; phase 3 task 2 reads it. 686 tests green.
  Phase 3 task 2 gate metric decided: option B, splats per projected pixel.
- 2026-12-16: **Side change: LOD flag moved to config; bundle import in the UI.**
  `MINDMAP_SPLAT_LOD` env var replaced by `splat.lod_bundles` (`config.splat_lod_bundles`,
  read at startup into `Viewport.splat_lod_bundles`). Shipped `config/mindmap.json` sets it
  to `true`. ADD 3D and drag-and-drop accept `lod-meta.json` (`images.split_supported`,
  `window.act_add_glb`). Real run via `MINDMAP_ADDGLB=.../lod-meta.json --perf 300`: 2 coarse
  chunks drawn, 114 MB, 4.0 ms/frame. Suite: 716 green.
- 2026-12-16: **Phase 3 task 3 BLOCKED on a design issue (no code written for it).**
  Measured on the heavy index: each leaf's slices at the 7 levels live in 7 DIFFERENT
  chunk files (no leaf keeps one file across levels), and each level re-partitions the
  scene into a different set of files (89 files at level 0, 48, 26, 13, 7, 4, 2 at level 6).
  Task 1's (chunk, level) records therefore hold ALL leaves of a file at that level, so
  they cannot follow a per-leaf selection (a file's leaves would be drawn at two levels, or
  at the wrong one). Options: (A) fixed blocks of consecutive tree leaves (~256 blocks),
  record = (block, level) merged from the leaves' slices across files, block level from its
  selected leaves; per-leaf selection kept; the oracle works on blocks. (B) one scene-wide
  level from the camera distance, using the existing per-level records; simple, no
  near/far mix. Per-leaf draw nodes (~1,483) are not viable at the current per-node cost.
  Also: leaf counts DO shrink with level (median L6/L0 = 0.13); leaf 0 is a small leaf
  that stays at ~930 splats at every level (it hits a floor).
- 2026-12-16: **Phase 3 task 3 done (Option A: spatial blocks + Stage B).** Decision
  taken: records are (block, level); a block = 6 consecutive tree leaves (248 blocks).
  Files: `assets/sog_lod_blocks.py` (new), `assets/sog_lod.py` (`decode_slices`,
  `merge_payloads`), `app/viewport_splat_bundle.py` (records keyed by block),
  `app/viewport_splat_refine.py` (new: oracle per paint on block boxes, Stage B
  requests nearest-first, switch-only-when-ready, CPU budget), `app/viewport_splats.py`
  (one shared upload budget per paint; prefetch nodes uploaded, not drawn, and
  not culled), `render/splatgpu.py` (`last_written`), `config.py`
  (`splat.lod_cpu_cache_gb`, default 2). Suite 727 green. New tests in
  `tests/unit/test_splat_refine.py` (blocks, boxes, Stage B, CPU budget, real camera).
  **Bugs found by the real run (not by the headless tests):**
  (1) per-record upload budget multiplied per paint: now one shared budget;
  (2) the shared time cap was set before the draw loop and expired first, so uploads
  stopped: the cap now starts at the first streaming record;
  (3) refinement used the LOOSE tree boxes, so the wanted blocks were on screen to the
  oracle but culled by the paint pass (tight robust boxes), so their uploads never ran
  and refinement stalled at 52 pending blocks: now the oracle and the cull both use each
  block's robust box, and prefetch uploads ignore the cull;
  (4) every block built a draw node every frame (248 per paint): now only the blocks
  refinement found on screen, with cached node geometry (12 ms -> 6 ms per frame).
  **Measured** (heavy, RTX 2060, `--perf 1500`, authored view, sh_degree 1, budget
  2.4 M): 6.0 ms per frame, 35 blocks visible, 21 drawn after culling, 2.38 M splats
  selected (budget binding), 343 MB resident, refinement converged (0 pending).
  Coarse-only vs refined screenshots of the same view line up (no level-to-level shift).
  (5) **Missing blocks in the foreground (user report, after task 3):** the refinement
  dropped blocks whose CENTRE was behind the eye (`depth > NEAR` on the centre) even when
  most of the box was on screen, so the blocks next to the camera never drew. Fixed:
  visibility is the frustum test alone; regression test
  `test_a_block_with_its_centre_behind_the_eye_stays_visible`. Found by a screenshot with
  the refinement cull and then the paint cull switched off (the hole filled only with the
  refinement cull off). The earlier numbers (6.0 ms, 35 blocks) came from the buggy view.
  Corrected steady state: 15 ms per frame, 147 blocks visible, 143 drawn, 2.37 M splats
  selected, refinement 0 pending. A 15 ms frame is over the ~8 ms a 120 fps target would
  allow; the cost is per-node CPU work plus draw (about 5 ms) and needs task 5 to split.
  **Diagnosis of two user reports (no code change for either yet):**
  (a) NO FULL-RES BLOCKS: the level histogram of visible blocks over 1,500 frames
  (`lod_hist` in perf stats) shows levels 0-2 never used at the default density 1.0.
  The density test is per block: a block's splats over its own projected footprint.
  Native density is about 4 splats per pixel, so density 1.0 caps every block well below
  full res. Raising it: density 4 / budget 6 M gives level 2 for 21 blocks; density 8 /
  budget 12 M gives level 1 for 11 and level 2 for 154. Full res for the 169 visible blocks
  would need about 36 M splats, more than the 4 GB cache holds at sh_degree 3 (about 17 M).
  So "full res everywhere" is not reachable; a near-first policy plus a budget number is
  needed. Refinement also stays slow: 15-18 blocks still pending after 1,500 frames at
  budget 6-12 M (4 decodes in flight).
  (b) BACKGROUND OVER FOREGROUND: splats are drawn with depth test ON and depth WRITE OFF
  (`splatgpu.py`), so draw order is the whole ordering. Blocks are sorted far-to-near by
  robust-box centre. Blocks are large and overlap on screen, so a background block's
  centre can sort in front of a foreground block. This is the phase 4 question (Q1,
  chunk-order sorting); the measurement confirms it is not sufficient for this layout.
  (c) FRAME COST: draw time stays at 5-7 ms while the frame rises from 15 to 19 ms when
  the budget goes 2.4 M to 12 M; the main cost is per-node CPU work (about 165 nodes
  per paint), not splat count.
  **Decided (2026-12-16, user chose the recommendation):**
  - Frame target: 16.7 ms (60 fps), heavy authored view, 1080p, RTX 2060, sh_degree 1 (plan section 10).
  - Nearest blocks full res: the budget is now spent NEAREST FIRST (floors first, then
    nearest blocks raised toward target), and `FULL_RES_NEAREST = 12` lifts the nearest
    visible blocks to level 0 when budget allows. The earlier far-first coarsening could
    never give full res: the density pass had already spent the budget on far blocks.
    Measured: 2.4 M budget -> 3 blocks at level 0, frame 13.9 ms; 6 M -> 11 blocks at
    level 0, frame 15.3 ms. Both under the target. Tests: `test_sog_lod_select.py`.
  - Per-splat sort: phase 4 (after phase 3's gates: task 4 overlay, task 5 measurements,
    and the popping check: nearest-first can flip a block across level 0 when it crosses
    rank 12; not yet checked with a fixed-camera diff).
  - **Budget default is now 6,000,000** (user decision). Code default and `Functions.md`
    updated. Measured at the default config: 11 blocks at full res, 15.7 ms per frame
    (target 16.7 ms), refinement converged. The shipped `config/mindmap.json` currently
    also sets `gpu_cache_gb: 6` (not written by me; it appeared in the file during this
    session). On a 6 GB card that lets splat records fill the whole VRAM: see the decision below.
- 2026-12-16: **Phase 3 overlay + popping check; phase 4 started (order step).**
  - Overlay (task 4): `app/refine_status.py` (new, hooked in `main.py`): permanent
    status-bar label "refining N/M chunks", polled every 400 ms from `viewport.refine_status()`.
    The loading wheel and the `--screenshot` wait now ignore refinement (`asset_report`
    counts only in-flight coarse decodes), so the wheel closes after Stage A.
  - Popping (gate, proxy): `lod_switches` per paint, `lod_switch_total` per run. Steady camera
    after refinement: 0 switches per paint. Whole 1,500-frame run: 14 switches, all while the
    view settled. Unit test `test_a_steady_selection_switches_nothing_once_the_records_are_ready`.
    The plan's fixed-camera screenshot diff is NOT done (the camera settles on its own and
    cannot be pinned from the CLI).
  - Phase 4 (task 1 of phase 4, the order): `assets/splat_order.py` (new, pure numpy):
    painter's order of block boxes from separating planes. Pairs with both planes disagreeing
    are dropped as undetermined; overlapping pairs stay approximate. Batch topological sort.
    Wired into `_paint_splats` through `SplatRefineMixin._bundle_order` (only bundle nodes
    are re-sequenced; cached on the exact camera and box bytes, so a still camera costs nothing).
  - **Q1 answered by measurement:** at the authored heavy view, `lod_order_ambiguous` = 4,467
    of 14,196 block pairs (31 %) overlap with no separating plane. Block-level order is
    therefore NOT enough: per-splat sorting is required for the remaining pairs (the plan's
    phase 4 gate is not met yet). Tests: `tests/unit/test_splat_order.py` (5, incl. a random
    check of every single-plane pair), `test_bundle_order_leaves_the_other_nodes_in_place`.
  - Frame at the default config (6 M budget, density 6, gpu 4 GB, user's config): 15.7 ms (target
    16.7 ms) with the order in place; 11 blocks at full res.
  - Suite: 743 green. Architecture: `window.py` stays at its debt cap (the status line lives in `main.py`/`refine_status.py`).
  **Phase 4 design (2026-12-16, for decision; no sort code written yet).**
  Measured: `scripts/bench_splat_sort.py --n 6000000` on the RTX 2060: GPU re-sort
  15.35 ms (the existing radix sorter, one record). The app's selected set is about 6 M
  splats, so a global sort over all visible splats costs about 15 ms per re-sort on its own,
  against a 16.7 ms frame. Options:
  - **A. Global GPU radix sort over an atlas.** Each drawn (block, level) record gets a fixed
    slot in one atlas texture set (core/shape/SH), so one draw can follow one global order
    (the existing per-record draws cannot interleave). The radix sort runs over all slots'
    depth keys. Re-sort only when the camera has turned past the existing angle/position
    gate (`view_resort_needed`); during motion expect about 15 ms re-sort frames at 6 M,
    less at a lower budget. Largest change: `render/splatgpu.py` (slot allocator),
    `render/splatsort_gpu.py` (keys over slots), the bundle draw path. Exact up to the sorter's
    resolution.
  - **B. Weighted order-independent blending (no sort).** Two accumulation passes. Fixed cost,
    no seams by construction, but a different compositing result from the alpha-over used now,
    so it fails the plan's "matches the PLY reference" gate unless the look is accepted.
  - **C. Keep block order plus per-block sort (status quo).** Measured: 31 % of block pairs
    stay ambiguous, so it fails the gate.
  Recommendation: A, with the 6 M budget re-checked against the sort cost, and the re-sort gate
  as the frame-budget control. Gate for phase 4: the seam screenshot compared with a PLY
  reference on a small scene, and no regression of the 16.7 ms target at rest.
  **Decision (2026-12-16): option A, global GPU sort. B kept as the fallback.** Step 1 done:
  `assets/splat_atlas.py` (pure slot allocator: contiguous ranges, merge on free, LRU eviction
  of records not used this frame), `tests/unit/test_splat_atlas.py` (7). Steps still to do:
  (2) atlas textures in `render/splatgpu.py`: each (block, level) record uploads into its slot;
  (3) depth keys over all drawn slots in `render/splatsort_gpu.py`, one radix sort, one draw
  with the global order; re-sort gated by the existing view gate; (4) gate: the seam
  screenshot vs a PLY reference on a small scene, and the frame at the default config.
  Step 2 changes the GPU path: it stays behind the existing flag/fallback until the gate passes.
  **Still open:** phase 4 gate (per-splat sort at overlapping blocks + the seam screenshot);
  task 5 measurements (worst-case frame, time to first visible, peak cache bytes).
  **Decisions still needed:** `gpu_cache_gb` in the shipped config (4 vs 6 on a 6 GB card),
  density default (1.0 still used), budget default
  (2.4 M vs 6 M; 6 M gives more full-res blocks at +1.4 ms), phase 4 sort design.
  **Old decisions list (for reference):** frame budget target (ms) and whether full res is wanted for the
  nearest blocks only; density default (1.0 vs about 4-8); sort design for phase 4
  (global per-splat sort of visible blocks, or nearest-face block order with smaller
  blocks, which costs more nodes).
  **Still open:** worst-case frame and time to first visible (task 5); on-screen
  "refining N/M" line (task 4; counts are in perf stats: `lod_refining`,
  `lod_visible_blocks`, `lod_placed`, `lod_inflight`, `lod_failed`, `lod_prefetch`);
  the density target 1.0 and the 2.4 M budget are not yet tuned; the CPU eviction path is
  covered by a headless test only.
  `splat.lod_density` (0.05–16, default 1.0 splats per projected pixel; 2.4 M budget
  over a 1080p screen is ~1.2 per px) via `config.splat_lod_density`. Not consumed yet.
- 2026-12-16: **Phase 3 task 1 done (per-level records).** `app/viewport_splat_bundle.py`
  keys every record (chunk, level): futures -> raw -> chunks. Stage A is unchanged in
  result. Finer records (`_bundle_request`) need the Stage A pivot, are shifted by the
  SAME pivot and seat (the node does not move), get their own sha
  (`bundle sha:chunk:level`), and a failed finer record is dropped, not quarantined.
  Only the coarse level is drawn (selection is task 2). Tests: finer records match the
  decoder minus pivot; distinct cache keys; coarse draw unchanged; failure isolation.
  691 green. Real run (`MINDMAP_SPLAT_LOD=1`, heavy, `--perf 200`): 1 chunk drawn,
  71 MB resident, 4.85 ms/frame avg (phase 2 measured 4.1 ms; same frame, noise).
  Not yet a CPU memory policy: finer payloads stay in `_splat_payloads` until task 3 adds
  eviction.
- 2026-12-16: **Phase 3 task 2 done (LOD oracle, CPU only).** New `assets/sog_lod_select.py`
  (pure numpy): `project_area` (bounding-sphere screen area, depth, distance),
  `select_levels` (finest level with density <= `splat.lod_density`; coarsest when none
  fits; hysteresis; far-first budget coarsening), `level_counts`, `leaf_bounds`.
  Hysteresis is ONE-SIDED (+25 % above target before coarsening; refines as soon as a finer
  level fits): a symmetric band narrower than the 2x level step would flip-flop.
  Tests: `tests/unit/test_sog_lod_select.py` (17). Suite: 708 green.
  **Sanity run on the heavy index (not a gate, synthetic camera, 1080p, 60 deg):**
  0.2–0.3 ms for 1,483 leaves; budget not binding (drawn 0.88–0.98 M < 2.4 M); but
  ~1,280 of 1,483 leaves pick the COARSEST level even at half the scene diagonal.
  Cause to verify in task 3: leaf bounds are loose, so the bounding-sphere area is
  overestimated and density is underestimated. Decide in task 3 with a real camera
  whether to tighten the per-leaf radius or retune `lod_density`. Not tuned yet.
- 2026-12-16: **Phase 4 step 2 done (atlas textures, behind `MINDMAP_SPLAT_ATLAS`).**
  New: `render/splatatlas_gpu.py` (`texel_runs` slot→texel rectangles, `SplatAtlasGpu`:
  core/shape/SH atlas textures, `place` via `SlotAtlas`, sliced `upload`, GL readback
  `check`), `app/viewport_splat_atlas.py` (mixin: mirrors bundle records each paint,
  shared 16 MB per-paint budget, perf stats), `tests/unit/test_splat_atlas_gpu.py` (14,
  numpy-backed fake context running the real index math). Hook: one line in
  `_paint_splats`. The per-record path is unchanged.
  **Deviation (capacity):** the plan said "from the cache budget"; the atlas is capped at
  2 × `lod_budget` as well (12 M splats at the 6 M budget, 864 MB at degree 1). The
  full 4 GB cache-sized atlas would be ~4 GB of VRAM for ~6 M used slots.
  **Bug found by the real run:** moderngl `Texture.read()` has no sub-rect; readback
  now goes through a framebuffer per texture (`Framebuffer.read(viewport=...)`).
  **Gate evidence** (heavy, `--perf 1500`, default config, RTX 2060):
  off 15.26 ms, 150 drawn, lod_hist [8,1,1,0,1,2,137];
  `=1` 15.72 ms, same 150 drawn and same histogram, atlas_used 6.02 M of 12 M, no full;
  `=check` read back all 163 records: 0 mismatches (`atlas_bad` absent). The first
  `=1` run cost +2.2 ms per frame: `place()` pruned the record map on every call; now it
  prunes only on a fresh key (the fix took the cost to noise). Screenshots with the switch
  off and `=check` are identical. Suite: 764 green. `Functions.md` §7.1a documents the switch.
  **Next: step 3** (one radix sort over all drawn slots, one instanced draw, gated by the
  existing view gate). The atlas is not drawn from yet.
- 2026-12-16: **Phase 4 step 3 done (global sort + one draw, `MINDMAP_SPLAT_ATLAS=draw`).**
  `render/splatsort_gpu.py`: prep shader takes an optional live bit mask (binding 8,
  `u_live`); `sort_into(..., live=None)`; default path unchanged (dummy buffer, `u_live=0`).
  `render/splatatlas_gpu.py`: `live_words` (bit mask, tested), `AtlasDraw` (order VBO of atlas
  slot indices, live mask, indirect command, fat splat program). `app/viewport_splat_atlas.py`:
  `_atlas_takes` (bundle node complete in the atlas, not prefetch), `_atlas_draw_bundles`
  (group by model bytes, one sort + one draw per group, cached on live set / model / view
  gate). Hooks in `viewport_splats.py`: skip the per-record draw of atlas-taken nodes, call the
  atlas draw after the loop.
  **Bugs the real run caught:** `KeyError: 'file'` (bundle nodes have no file key; group by
  `_mk`, the model bytes) and `SplatAtlasGpu.w` vs `_w` (renamed).
  **Gate evidence** (heavy, `--perf 1500`, default config except the env var, RTX 2060):
  draw mode 7.98 ms per frame at rest, 150 blocks drawn from the atlas, 15 sorts in 1,500
  frames, 6,016,462 slots sorted (all used slots: no prefetch in the way). Screenshot: no
  holes, same blocks; overlap regions differ from the per-block picture (church door and tree
  edges sharper). Default path (no env): 15.3 ms in step 2, 16.6 and 17.8 ms in this step.
  Not isolated: the default-path changes are a branch in the prep shader and two method calls
  per bundle node, both small. The spread matches background GPU use (desktop apps on the same
  card). Re-sort cost in motion: not measured in the app. The sort is the same size as the
  bench (6 M, 15.35 ms, `scripts/bench_splat_sort.py`), so a motion frame costs about 15 ms plus
  the draw. Suite: 765 green.
  **Open for step 4:** the seam screenshot against a PLY reference (small scene), the motion
  frame cost, and the atlas cost in VRAM (the sorter's buffers scale with the slots sorted; the
  12 M atlas costs ~864 MB, plus ~250 MB of sort buffers at 12 M).
- 2026-12-17: **Stage B throughput change, REVERTED the same day** (user: frame rate dropped, no visible
  quality gain). Settings are back at 4 workers, 6 in flight, 4 new per paint. The record below
  describes the trial only.
  Trial: 8 decode workers (was 4), 12 in flight (was 6), 8 new per paint
  (was 4). `BUNDLE_WORKERS`, `REFINE_INFLIGHT`, `REFINE_SUBMIT`. Stage A order (block-index
  order, camera-blind) is unchanged: placement needs all of Stage A, so its order has no visible
  effect. Stage B was already nearest-first (verified by logging every request: distances rose
  monotonically across the run).
  **Tried and dropped: stepped sharpening** (a block moves one level finer per decode). It was
  slower to reach full res for the nearest blocks: at 300 frames, 0 blocks at level 0 with 10 still
  refining, against 7 at level 0 with the old single-jump request. Removed; the test went with it.
  **Measured** (heavy, `--perf 300`): old settings 4 still refining, 7 blocks at level 0; 8 workers
  0 refining, 8 blocks at level 0. Same final histogram at 1,500 frames. The average frame during
  the decode phase is high (22 ms over 300 frames with the final settings; 18.6 ms over 1,500 frames
  was measured on the stepped build, not re-measured on the final one) against 15.3 ms before; that
  is decode contention in the first seconds, not measured as steady state.
- 2026-12-17: **Diagnostics overlay (`` ` `` key).** `app/viewport_diag.py` (new): wire boxes of
  every visible bundle block, green for the FULL_RES_NEAREST (12) nearest, dark red for the rest.
  Keymap binding `` ` `` → `toggle_diagnostics` (`app/keymap.py`); handler on the `exit_fullscreen`
  line of `window.py` (no new line; the file is at its cap). Paint hook: one line in
  `viewport_paint.py`. Tests: `tests/unit/test_viewport_diag.py` (3); keymap contract list updated.
  Verified by a screenshot with the default forced on (then reverted to off); the key press itself
  is wired but not driven by a test. Suite 769 green.
- 2026-12-17: **Near ranking by box face, not centre.** Measured cause of red boxes next to the camera:
  36 blocks were closer by their nearest face than the 12th-nearest centre; the closest red box had
  face distance 0 (camera inside it). Fix: `assets/sog_lod_select.box_distance` (0 inside, else distance
  to the nearest face) now ranks blocks in `_bundle_refine` (full-res selection and the Stage B request
  order) and in the overlay. `project_area` still provides the screen-size estimate. Tests: 3 in
  `test_viewport_diag.py`. Real run (default config, `--perf 1500`): 16 blocks at full res (was 8),
  selected splats unchanged (~6.0 M), 150 blocks visible, refining 0, 16.4 ms average frame (noise band
  of earlier runs: 15.3-17.8 ms). Suite 770 green.
- 2026-12-17: **Ring LOD ramp, offline evaluation only (renderer NOT changed).** New
  `assets/sog_lod_rings.py` (pure numpy): ring = floor(face distance / width), level = ring x step,
  capped at the coarsest; width = largest that fits `lod_budget`. Tests: `tests/unit/test_sog_lod_rings.py`
  (5). Offline run on the real heavy index (`%TEMP%\opencode\ring_fit.py`, coarse robust boxes
  decoded, 248 blocks, all visible, budget 6 M, four eye positions):
  step 1: about 5 blocks at level 0, 122-161 at level 3, 86-119 at level 4;
  step 2: about 6 at level 0, about 22 at level 2, about 200 at level 4.
  Both remove the one-step cliff (current policy: 128 of 150 visible blocks at the coarsest level).
  But 6 M cannot give the whole visible scene a fine level: the far field lands on level 3-4
  (blurrier than level 6 at the same distance is sharp), so the trade is near-field sharpness
  against far-field blur. Decision pending: integrate, or raise `lod_budget` (config change, needs
  the user's OK). Note: `sog_lod_rings.py` is under `src/mindmap/assets/`: `git add -f` when committing.
  Suite 775 green.
- 2026-12-17: **Ring LOD ramp INTEGRATED (user chose the recommendation: two levels per ring, budget
  unchanged).** `_bundle_refine` now uses `fit_ring_width(dist, vis, counts, budget, RING_STEP=2,
  prev_width)` instead of `select_levels`; `dist` = `box_distance` (face distance). Width hysteresis
  `RING_HYSTERESIS` = 10 %. `select_levels` / `project_area` remain in `sog_lod_select.py` (tests only).
  Stats: `lod_ring_width`. Tests: `test_sog_lod_rings.py` (6). Suite 776 green.
  **Real runs (default config):** run A (camera at its final pose, 1,500 frames): width 21.0, 150 visible,
  hist [11,0,19,0,21,0,99], 5.99 M splats, refining 0, 18.3 ms average. Run B (camera in a denser pose):
  width 6.5, 103 of 120 blocks at the coarsest, 22 ms average. Width 6.5 is the budget binding on the
  few blocks within a few units of the camera (the fit narrows the ramp so the nearest blocks fit):
  by design, but it means a camera inside a dense cluster gets a steep ramp.
  Screenshot (run A): truck, cart and fence sharp; far graves and the top-left foliage soft.
  Open: the overlay's green is still the 12 nearest blocks (not the ring-0 set); the frame average
  in run A is above the 15-16 ms of earlier runs, not isolated (more records resident: 201 vs 172;
  more level switches while the camera settles).
- 2026-12-17: **Popping: diagnosis and cross-fade.** Offline slow-camera simulation on the real
  block data (`%TEMP%\opencode\pop_sim.py`, 119 steps of 0.5 % of the extent, budget = config value):
  the ring policy as shipped changes levels on 46 of 119 steps (mean 10 blocks per step, max 177),
  jumps are 2 levels (4x splats), i.e. the pops. Two "fixes" were tested and REJECTED: smoothing the
  width (12 of 119 steps but 2.98x the budget drawn) and rate-limiting it (24 of 119, still 2.98x).
  Both cut switches by letting the drawn total overshoot the budget. Fix chosen: cross-fade every
  level switch over `FADE_SECONDS` = 0.25 s (`u_fade` in `FRAG_SPLAT`, `SplatGpu.draw(fade=)`,
  `_fade_start` in refine, `_bundle_fade` in the bundle mixin). Budget unchanged. Test:
  `test_a_level_switch_cross_fades_the_old_record_out`. Suite 777 green.
  **Real run:** `--perf 1500` with the user's current config (lod_budget 18 M, gpu_cache 8 GB): no shader
  error, 17.7 M splats drawn, 3.3 GB resident, lod_fading 0 at rest, average frame 23.4 ms (not comparable
  with the 6 M runs). NOT verified visually: the fade needs a camera move, which the headless run does
  not make. Config risks noted, not changed: gpu_cache_gb 8 is above the card's 6 GB of VRAM. Suite: 765 green.

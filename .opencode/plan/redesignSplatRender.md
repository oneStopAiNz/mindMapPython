# Splat render & LOD redesign — adapt the supersplat-viewer architecture

Status: **LIVE — P0, P1, P1.5, P1.5b, P1.5c, P2 (a/c/d done, b skipped by
measurement) plus the post-P2 incident hardening (VRAM-overcommit guard,
composite-boundary f32 depth, attr-growth TDR crash fix) done and committed
through `780716d` (2026-12-19); atlas draw mode is the shipped default
(`splat.atlas: auto` → draw with bundles on).** Next up: P3, then P4, P5,
P6 (§5; §11 = handoff; §10 = status log).
This file is the contract. Update the status log at the bottom (§10) as each
phase lands; if a phase fails its acceptance gate, revert to the last green
phase (§9 Fallback) instead of pushing forward. **§11 is the session handoff —
read it first in a fresh session; it replaces re-derivation.**

Source of the ideas: `github.com/playcanvas/supersplat-viewer`, commit
`1f3e986b3278fb66b089d174df0319e42405ed14` (main, 2026-11-26), directory
`src/render/` + `src/quality.ts` + `src/viewer.ts`. A shallow clone used for
this study lived at `C:\Users\User\AppData\Local\Temp\opencode\supersplat-viewer`
(temporary; re-clone if the citations below need opening again).

> NOTE: written in plan mode, which confines it to this directory. Move it to
> `C:\Users\User\mindMapPython\.opencode\plan\redesignSplatRender.md` (the
> repo's established contract location, cf. `splatLODimplmentation.md`) as the
> first action of the first implementation session.

## 1. Goals

1. **FPS on large scenes.** The heavy SOG bundle (`heavySplatsLOD.json`,
   248 blocks, ~150–169 visible at the authored view) currently costs
   ~15.3 ms/frame per-block, ~7.98 ms/frame on the experimental atlas path
   (Functions.md §7.1a). Target: the atlas-class frame time becomes the
   default, plus survivor-proportional sorting and occlusion culling, so
   orbit/walk frames stay under the P0-measured baseline p50 and the p95
   spike band shrinks.
2. **LOD loading without performance popping.** A block level switch today
   allocates a whole new GPU record (textures + order VBO + indirect cmd),
   CPU-numpy-packs its rows inside paint in budget slices, re-owns the shared
   order buffer, and double-draws during the 0.25 s cross-fade. After this
   plan, a level switch is a slot write + a live-mask flip: bounded, mostly
   GPU-side, with no per-record re-sort cascade and no new allocations per
   switched block.

Both goals must hold on the RTX 2060 dev machine (the target the shipped
labels are sized for), and must not regress the correctness the earlier plans
bought: exact GPU depth order (no bucket flicker), no edge pops, no
half-upload holes, deterministic screenshots.

## 2. Non-goals

- HTML export viewer changes (`mm-splat.js` / `mm-shaders.js` keep the current
  sorted path; the browser port is not adapted in any phase here).
- Formats other than the existing ones (PLY / splat / SOG v2 / v3 bundles).
- Removing the per-record path: it stays for single-file splats and as the
  fallback for every phase (config/env switchable).
- XR / variable-rate shading (`xr-rate-map.ts` is not ported).
- Changing the ramp oracle's blend-band design itself — only its input
  distances and re-fit triggers change (P5).

## 3. What supersplat-viewer does (the architecture being adapted)

Their frame pipeline, in order, and the local analogue:

| Upstream (`src/render/…`) | What it is | Local counterpart today |
|---|---|---|
| `resident-set.ts` | The engine keeps octree LOD + splat budget + streaming + a **block allocator**; the renderer just consumes a versioned resident set (node → slot range, `changedAllocIds`, world bounds per node). Level switches never allocate renderer resources. | `SplatAtlasGpu` + `SlotAtlas` + `live_words` (phase 4, env-gated, off) |
| `projector.ts` compute | One 256-thread workgroup per chunk: project + cull (frustum, prev-frame depth, contribution-while-moving) → survivors atomically append into a **dense cache, 6×u32 = 24 B/splat** (ndc, depth, basis, alpha, bucket, rgb, id). | prep dispatch of `GpuSplatSorter` runs over the **full payload n** and writes a **64 B/splat** attr texture per record |
| `order.ts` | 256-bucket counting sort **over survivors only**, front-to-back for early-Z; never over culled splats. | exact 3-pass 2048-digit LSD radix over full n (kept as the correctness bar) |
| `raster.ts` | Indirect instanced draw of a 128-quad mesh over the ordered list into own colour+depth target; stochastic alpha (fragment kept with probability α), hardware depth; no blend sort. | blended painter's-order draw per record |
| `taa.ts` + `compose.ts` | Temporal accumulation (rest cap high, moving cap low, neighbourhood clamp), composed over the scene with depth write. | none |
| `reduce.ts` | Prev-frame depth → 8 px grid → 32 px grid = occlusion cull; `auto` suspends the test when it culls <8 % of splats. | none |
| `splat-source-direct.ts` | Files repacked **once at load on the GPU** into 2 compact textures, read in place — zero copies per LOD change. Chosen because the work-buffer copies cost more than they save under churn. | numpy packers in `splatpack.py` run on CPU inside paint, sliced per budget |
| `quality.ts` | Device-fitted splat budget ladders (desktop 2/4/8/16 M), memory model per renderer, resident set ≤ budget × 1.1; `lodBehindPenalty = 5`, `lodUpdateAngle = 90`, `colorUpdateAngle = 0.2°` (1° at performance). | fixed `splat.lod_budget` (6 M) config, per-paint ramp re-fit, per-frame colour rebake |

The local app already invented the resident-set idea (phase 4 atlas) and the
attribute pre-pass (F3) and measured the payoff (7.98 vs 15.3 ms). This plan
finishes that trajectory and ports the survivor-compaction, culling,
GPU-repack and hysteresis pieces.

## 4. Current state (verified 2026-12-18, anchors for every later claim)

- `_paint_splats` (`app/viewport_splats.py`): per-node loop; GPU sorter when
  present, and on that **slim path the sort key is an exact float tuple
  (`_slim_key`) — any camera movement re-sorts every visible record**, each
  re-sort = prep + init + 3×(ghist+colscan+scatter) dispatches with a
  `glMemoryBarrier` between every dispatch (~10 barriers per record).
- `SplatGpu` (`render/splatgpu.py`): per record core RGBA32F (16 B/splat),
  shape RGBA16F (24 B), SH RGBA16F (stride×8 B), attr RGBA32F×4 (64 B);
  upload = numpy `pack_*` inside paint, byte/time-sliced.
- Sorter (`render/splatsort_gpu.py`, `splatsort_passes.py`): exact 11-bit×3
  stable LSD radix over **n**, culled entries ride as sentinels through the
  passes; survivor count lands in the indirect cmd (F1).
- Bundles (`app/viewport_splat_bundle.py`, `_refine.py`, `_lod.py`): ramp
  oracle `need + q` bisectioned to `splat.lod_budget` with near-pin gate,
  `BLEND_BAND` double-draw, `FADE_SECONDS=0.25` cross-fades, prefetch upload,
  4-thread decode pool (6 in flight / 4 new per paint), LRU CPU cache
  (2 GB default), stall-gated GPU prune (60 paints), warm-upload of drawn
  records. Adaptive modes steer `splat_min_px` toward 2.4 M / 1.1 M survivors.
- Atlas (`render/splatatlas_gpu.py`, `app/viewport_splat_atlas.py`), env
  `MINDMAP_SPLAT_ATLAS`: **off by default**; draw mode excludes fading /
  blending / prefetch blocks and runs after the per-record pass; one sort per
  model group with a live bitmask over the range union.
- F3 slim path is ON in the app (Functions.md ~L972): orbit ≈ 22 ms sort +
  17 ms draw (pre-ramp figures); the earlier unexplained 160–650 ms p95
  spikes were re-measured with GPU timer queries and no frame >100 ms was
  found (~1200 slim frames, Functions.md ~L1610). Keep the probe discipline
  (§8).
- Known gaps from Functions.md §7.1a: no global sort across blocks in the
  default path (separating-plane order ambiguous for ~⅓ of pairs), worst-case
  frame not measured, HTML export has no bundle support.

## 5. Phases

Each phase: what to build, files, acceptance gate (checkboxes), rollback.
Every phase updates `Functions.md` §7.1/§7.1a (+ key/config tables) in the
same change and runs the §8 verification checklist.

---

### P0 — Baseline harness (no behaviour change)

Freeze the numbers every gate compares against.

- Confirm GPU idle (`nvidia-smi --query-gpu=utilization.gpu --format=csv`,
  abort above 5 %) before each run; log it next to the number.
- Run 3× and record medians (static + orbit + walk):
  1. `--perf 1500` on `heavySplatsLOD.json` (per-record path):
     `splat_sort_ms`, `splat_draw_ms`, `lod_switches`, `lod_blending`,
     `lod_fading`, `lod_refining`, p50/p95 paint.
  2. Same with `MINDMAP_SPLAT_ATLAS=draw`.
  3. `scripts/bench_splat_fps.py splat_scene.json` (5 M single-file PLY scene)
     and `testing/LodDiagnostics/walk_pop_probe.py` (hole/switch counts).
  4. Add a per-frame time series dump (already partly in `--perf`) with a
     p95/max column, so "no popping" is a number, not a feeling.
- Record the results in §10 as the baseline row. Gates below reference it as
  `BASE`.

Gates:
- [x] P0.1 baseline table filled in §10 (three runs, GPU idle, dated) — 2026-12-18, 8 M BASE row + 6 M reference rows; orbit analysis row notes the real orbit cost. Artifacts under `%LOCALAPPDATA%\Temp\opencode\p0\`.

Files: none (measurement only). Rollback: n/a.

---

### P1 — Make the global atlas the default bundle path

The measured 2× (Functions.md §7.1a) becomes the shipped behaviour; fading
blocks stop falling off the atlas.

Design:
- Config `splat.atlas: "off" | "draw" | "check"` (validated in
  `config.py` like the other `splat.*` knobs); env `MINDMAP_SPLAT_ATLAS`
  keeps overriding for experiments. Default `draw` when `splat.lod_bundles`
  is on, `off` otherwise.
- **Per-slot fade/blend weights** so blend/fade nodes draw from the atlas:
  a small `R32F` texture (or SSBO) of slot-range → weight, written per paint
  for live ranges only (≤256 entries); `VERT_SPLAT_ATTR`/`VERT_SPLAT` reads
  the weight instead of the `u_fade` uniform for atlas draws. A fading block
  is then just two ranges with two weights in one sort and one draw.
- Wire atlas eviction to `_bundle_evict` / `st.used`: a CPU record dropped →
  its atlas slot released (LRU); re-visible blocks re-place as today.
- Prune path: `_bundle_prune_gpu` ages atlas-resident records the same way.
- **Atlas-only for bundle records (BASE finding, P0):** when the atlas draws
  a bundle, the per-record path must NOT also upload/keep that chunk's
  `SplatGpu` record (today both paths pay the numpy pack — atlas LOAD worst
  675 ms vs 288 per-record, 4 GB cache pinned with 38 evictions during
  orbit). Bundle chunks exist ONLY in the atlas; the per-record path stays
  for single-file splats.
- **Incremental live mask (BASE finding, P0):** `live_words` rebuilds a
  16 M-bit numpy mask + uploads 2 MB every paint the visible-block set
  changes (which is most orbit frames). Keep the previous word array CPU-side
  and write only the changed word ranges (or a sub-viewport span).
- **Honest GPU-side timers:** add `GL_TIME_ELAPSED` query pairs around the
  atlas sort chain and the draw (EMA into `splat_sort_gpu_ms` /
  `splat_draw_gpu_ms` perf stats); the current EMAs time submission only and
  hid where orbit time actually goes.
- Keep `atlas_*` perf stats; add `atlas_ranges`, `atlas_fade_ranges`.
- Group ordering: atlas draws for all model groups still run after
  per-record draws (unchanged limitation, documented).

Files: `app/viewport_splat_atlas.py`, `render/splatatlas_gpu.py`,
`app/viewport_splat_refine.py` (evict/prune), `app/viewport_splats.py`
(fade weights plumbing), `render/splatshaders.py` (weight fetch),
`config.py`, tests `test_splat_atlas_gpu.py` + new fade test.

Acceptance gate:
- [x] P1.1 heavy authored view median frame time — **PASSED via P1.5** (2026-12-18,
      after the dense chain): bench static 30.0 ms vs BASE.atlas 41.1 (≤) and
      72 % of BASE.per_record 41.9 (the 65 % target was met only after
      P1.5b's move-freeze; the remaining margin belongs to P2's span-bound
      prep on moving frames).
- [x] P1.2 walk probe: 0 hole-frames — 500f spin cap-6 AND full ramp
      (draw 473f: 0 holes/140 switches vs off 500f: 0/144); fading/blend
      blocks ride `atlas_live` — verified. Held default makes this protective
      documentation for P1.5's re-activation.
- [x] P1.3 fade visual parity — re-based on the deterministic method (screenshot
      mode proved non-deterministic across runs, off-vs-off SSIM 0.29): rest-pose
      frame-pair diff 0.0000 mean|d| after P1.5b, walk-probe holdA/holdB stable,
      unit test pins identical depth-sequences across repeated sorts (2026-12-18).
- [x] P1.4 pytest green; Functions.md rewritten — done (861 pass; only the
      pre-existing test_outliner monkeyPaw failure, verified on clean HEAD).

**P1 outcome (2026-12-18): machinery merged, draw-mode default HELD OFF**
(`auto` → `off`; explicit `splat.atlas="draw"` still works). Delivered and
kept regardless of the hold: per-slot fade table (uniform name FIXED —
moderngl exposes arrays as plain `u_fade_ranges`, `name[0]` is a KeyError that
`_set` silently swallowed → the shader ran with `u_n_ranges>0` over an
never-uploaded table), layout-version-stamped sort cache (stale order after
slot moves was rendering recycled texels as full-screen NaN-ish quads), serial
upload policy + bounded secondary intake (ATLAS_INFLIGHT=8) + pressure
throttle (80/72 % hyst) + age_out for complete records → draw mode NOW
converges (124 s, hist byte-identical to per-record) where before it dead-
locked at 98.5 % pressure; per-record copies eliminated for bundles (cache
0 MB vs 1.16 GB double-residency); incremental live-mask diffs (14 KB/frame);
bench `--csv` series + `--converge` phase + splatprof probes + walk-probe gate
routing. The 40x steady-state draw loss is the fat-vs-attribute program gap —
which is exactly what P1.5 exists to close.

---

### P1.5 — Atlas attribute pass (prerequisite to re-arm the P1 default)

**LANDED 2026-12-18 — auto → draw re-armed.** Shipped as the DENSE SURVIVOR
CHAIN (the upstream projector shape absorbed P2's core early):
`render/splatsort_dense.py` (`GpuDenseSorter.sort_dense`) — prep culls AND
compacts: survivors atomically claim attribute rows (rank-indexed shared
attr texture, 4 RGBA32F/survivor, NOT per slot), INIT_D gathers keys densely
with the exact count landing in the indirect instanceCount, the three radix
passes read m GPU-side and early-out — the sort touches m, never the span.
Draw via `VERT_SPLAT_ATTR` (fade table moved into it, shared FRAG). Attr
texture: 4 M rows initial, ×2 growth on a 30-paint 4-byte readback cadence,
cap 12 M rows (768 MB). Bugs fixed en route (all now tested): GLSL member
semicolons, the `float r = quat.w` shadowing inside PREP_ATTR_BODY that
collapsed every imageStore to lin=4 (→ `ATTR_DST` token + a store guard),
`_alloc` missing on SplatAtlasGpu, stats/growth block mis-indented under the
error gate, and the serial-upload `break` that starved small L6 records
behind an L0 chunk (31 hole-frames at spin start → in-budget front-to-back
completion → 0).

Measured (heavy bundle, RTX 2060, bench 220f warm60 + converge, glFinish):
- conv-static **29.5 ms** (BASE per-record honest 38.7, BASE bench static 41.9)
- static **30.0** vs 41.9, orbit **118.7 / p95 172** vs 186.8 / 264
- walk probe cap-none spin 500f: **0 holes / 65 switches** (off: 0 / 144 —
  fewer switches, throttle absorbs band flicker)
- image parity: HF 2.74/3.55 vs off 2.59/3.56, mean 129.6 vs 134
- per-record bundle cache: 0 MB (was 1.16 GB duplicate)
- LOAD worst 757 (CPU pack — P4 target), growth-frame max ~650 (rare)
Tests: `tests/unit/test_splat_sort_dense.py` (far-first by baked depth via
attr readback, exact m, overflow-drop, legacy API intact).

Gates:
- [x] P1.5.1 dense chain unit-oracle green (2026-12-18)
- [x] P1.5.2 converged draw static ≤ per-record honest (29.5 vs 38.7) and
      orbit ≤ 65 % of BASE (118.7/186.8 = 63.5 %) (2026-12-18)
- [x] P1.5.3 walk probes 0 holes, image HF parity (2026-12-18)
- [x] P1.5.4 auto → draw re-armed, Functions.md §1/§7.1a rewritten,
      full suite green (2026-12-18)

---

### P2 — Survivor compaction: sort what you draw, not what is resident

> **Absorbed into P1.5/P1.5b (2026-12-18)** — do not re-do: the DENSE chain
> (`render/splatsort_dense.py`) already compacts (survivors claim attribute
> rows in prep, radix passes run over the GPU-side count m), the gather is
> deterministic (INIT_A/SCAN_D/INIT_B — stable ties, no order flicker), the
> draw is attribute-baked, overflow rows are dropped with the count clamped.
> **Remaining P2 scope:** (a) bound the prep/INIT dispatches by the live
> range span instead of the sorted-atlas `count` (moving frames pay ~8 M
> span prep + bake today; target orbit ≈60 ms); (b) port the per-record
> single-file path onto the dense chain too (one sorter, one shader set,
> sentinel-free — the legacy `sort_into` stays only as pre-4.3 fallback is
> already covered by the CPU sorter, so legacy dense coexistence needs a
> decision); (c) shrink attribute rows 64 B → 32 B (f16 conic/basis, 10+10+10+2
> colour — `projector.ts cacheAlphaWGSL` / `raster.ts colorWGSL` layouts)
> halving bake bandwidth AND growth hiccups; (d) GL_TIME_ELAPSED query timers
> (`render/gputimer.py`, ctypes like `splatsort_gpu._probe_barrier`) feeding
> `splat_sort_gpu_ms` / `splat_draw_gpu_ms` — the submission-only EMAs misled
> every early reading (contract §10) and honest stage timings are a gate
> requirement from here on.
>
> **P2 progress (2026-12-18): (d) DONE (P2d commit `8888c63`); (a) DONE (P2a)
> — implemented AND measured: the window is 1024-aligned [min range start,
> max range end) with a live-mask-first reject in prep; the honest numbers
> (§10 P2a row) show the WINDOW itself is near-no-op on this scene
> (`atlas_prep_base` ≈ 0 — first-fit clusters live slots low, so
> window ≈ span) and the measured win came from the live-first reject —
> the orbit ~60 ms goal is therefore NOT reachable by span bounding;
> bake bandwidth is P2c's job. (b) DECISION: SKIPPED — single-file payloads
> have no span waste to bound (their n IS the payload, mask all-live), the
> per-record F3 bake already covers their cost, and the port would put the
> HTML-export twin + `splat_scene` benches at regression risk for no measured
> gain; revisit only if a future phase needs one-sorter-everywhere. (c) DONE
> (commit `3097730`, corrected by P2c-v2 — the first cut packed NDC depth as
> f16 and z-fought the GLB composite boundary; see §10 rows 2026-12-18/19:
> z is raw f32, basis as (e1, e2, theta), boundary test pinned).
> Post-P2 incident hardening: VRAM-overcommit guard (`render/glinfo.py`,
> atlas + cache clamps) and the query timers moved to OPT-IN
> (`MINDMAP_SPLAT_TIMER=1`).

Replace "radix over n + 64 B attr per resident splat" with "project+cull →
dense survivor cache → order over survivors". Keeps the exact depth order
(the deliberate choice in `splatsort_passes.py`), changes its input set.

Design:
- New prep behaviour in the sorter chain: the prep dispatch tests each splat
  as today; survivors atomically append `(depth_key, slot_index)` (two u32
  SSBOs) into a dense list — the upstream projector's cache-append step.
  The attr texture becomes indexed densely (attr row j = survivor j).
- INIT/GHIST/COLSCAN/SCATTER run over `m` (the survivor count, kept GPU-side
  in the cmd buffer; group count sized by the conservative `m ≤ n` bound with
  per-workgroup early-out — no CPU readback on the hot path).
- The order buffer + indirect cmd now reference survivor indices; the draw
  fetches attr by survivor row. The CULL_SLOT sentinel tail disappears from
  the draw entirely.
- Optional (do it if the spike is clean): shrink the attr texture from 4 ×
  RGBA32F (64 B) to a packed 32 B layout (port the packing in
  `projector.ts` `cacheAlphaWGSL` / `raster.ts` `colorWGSL`: 10+10+10+2-bit
  colour, 8-bit alpha, f16 conic) — halves per-frame attr write bandwidth.
- Module rule: `splatsort_gpu.py` (421 lines) splits — new
  `splatsort_compact.py` (or extend `splatsort_passes.py`) for the append
  pass + new shaders; keep every module ≤500 lines.

Files: `render/splatsort_gpu.py`, `render/splatsort_passes.py`,
`render/splatattr.py`, `render/splatgpu.py` (attr indexing),
`app/viewport_splats.py` + `viewport_splat_atlas.py` (call sites), tests
`test_splat_sort_gpu.py`, `test_splat_attr.py`, `test_splat_cull.py`.

Acceptance gate:
- [ ] P2.1 authored heavy view `splat_sort_ms` ≤ 70 % of P1 value; close-up
      views (few survivors, many resident) ≥ 2× faster sort — (measured on the
      absorbed dense chain: orbit GPU-sort 23.4→22.9 ms after P2a; the close-up
      ≥2× clause needs P2c's bake-bandwidth cut, not more span bounding — see
      P2a row in §10)
- [x] P2.2 exactness: `test_gpu_sort_is_exact_depth_order` extended to the
      compact path; 0 order violations across 3 views × fresh sorts —
      `test_dense_windowed_sort_matches_full_span` (windowed == full-span
      depth sequence + stale-tag exclusion, 2026-12-18)
- [x] P2.3 determinism: `probe_determinism.py` |render − prev| = 0.0;
      `probe_lag.py` 0.000 — both probes NOW EXIST in
      `testing/LodDiagnostics/` (they were referenced but never landed);
      measured 0.0000 / 0.0000 on P2a (2026-12-18). Forced-re-sort DIAG pair
      ~0.15 = the documented screenshot-path flake (§10 P1.3), bounded-check
      only; sort determinism is pinned by the GPU unit oracles.
- [x] P2.4 screenshot diff vs P1 = 0 (or documented AA-level) on
      `heavySplatsLOD.json` + `splat_scene.json` — re-based on the
      established non-deterministic-screenshot finding: in-run consecutive
      frames 0.0000 + cmp hist `[16,0,0,4,3,15,109]`/ic 3,282,049/layout
      stable across P2d/P2a trees (2026-12-18)
- [x] P2.5 CPU-sort fallback path (pre-4.3 drivers) untouched and green —
      conftest pins tests to `off`; cmp off still draws (34.0 ms) and
      `test_dense_legacy_api_still_works` passes (2026-12-18)

Risks: the append makes placement unstable for equal keys across frames —
same non-issue as upstream (equal-depth splats are interchangeable; keys are
full float depth, so true ties only). The bucket-flicker this repo fixed once
must stay fixed — pinned by P2.2. Rollback: config flag keeps the old full-n
radix dispatch order.

---

### P3 — Occlusion cull + colour-refresh gating

Both scale the per-frame cost of the slim/attr path down; ported from
`reduce.ts`, `projector.ts` occlusion tests, and the engine's
`colorUpdateAngle` knob (`viewer.ts` L705, `quality.ts` L76-82, L276-286).

Design:
- After the splat pass, reduce this frame's depth into an 8 px grid (`R32F`,
  farthest depth per block), then a 32 px grid over that (two small compute
  dispatches; `reduceL1WGSL`/`reduceL2WGSL` ported to GLSL). The next
  frame's prep rejects a splat whose projected centre is behind the coarse
  grid cell's max depth (conservative; radius margin like the frustum cull
  already applies). Enable conditions ported exactly from upstream: only
  when the previous frame drew to the same target size, no resident-set
  REMOVALS since (removed occluders could reveal hidden geometry — track
  this like their `nodesRemoved`), same projection type; `auto` mode
  suspends the cull (frame counter, faster decrement while moving) whenever
  the last measured cull rate was <8 % — rate known via the same async
  readback path as kept counts.
- Colour gating: split the attr bake into **geometry** (clip/conic/basis —
  every moving frame) and **colour** (SH evaluation + fog). Colour reruns
  only when the view direction turned past `splat.color_update_angle`
  (default 0.2°, config knob, upstream's value) or `min_px`/lighting changed.
  Implementation: colour in its own attr slice (texel 4), geometry in 1–3;
  prep writes geometry always, colour when the gate trips.
- Interaction with P1: the occlusion grid applies to the atlas prep too
  (same dispatch).

Files: new `render/splatoccl.py` (reduce shaders + buffers),
`render/splatsort_gpu.py` / `splatattr.py` (prep test + colour slice),
`app/viewport_splats.py` (post-pass hook-up), `config.py`
(`splat.color_update_angle`, `splat.occlusion: off|l1|l2|auto`), tests:
numpy oracle of the occlusion test (twin of `visible_mask`).

Acceptance gate:
- [ ] P3.1 church-nave walk view: frame time ≤ 75 % of P2 (record the view
      coordinates in §10 so it is reproducible)
- [ ] P3.2 static frames: attr colour slice not rewritten
      (`GL_TIME_ELAPSED` probe on prep, logged)
- [ ] P3.3 no occlusion-edge artifacts: `diff_spin.py` vs P2 under 0.001;
      large-scene-from-outside view must not LOSE fps (auto-suspend exercised)
- [ ] P3.4 auto mode visibly suspends in stats when not paying
      (new perf stat `occl_culled_pct`)

Risks: stale-depth false culls when a block unloads behind an occluder —
upstream's `nodesRemoved` invalidation rule is mandatory, not optional.
Rollback: `splat.occlusion: off` + colour gate 0° = current behaviour.

---

### P4 — GPU repack: end the CPU pack spike

Port the load-time repack idea of `splat-source-direct.ts` /
`shaders/packed-source.ts` to the upload path, so streaming and LOD churn
never run numpy packers inside paint.

Design:
- Workers return the raw decoded arrays (they already do). Paint stages the
  raw float bytes into a staging buffer (pure `buffer.write`, no conversion)
  and a compute pass converts + scatters them into the atlas textures
  (core/shape/SH) in the exact `splatpack.py` layout — `pack_*` becomes the
  CPU oracle (tests + HTML export keep using it).
- Slice semantics preserved: the compute pass gets a texel-row range
  (`first`, `count`) so the per-frame byte/time budget still applies;
  `progress()` reads the cursor as today.
- f16 storage: shape/SH are RGBA16F — GLSL 430 `packHalf2x16`; verify
  bit-identical rounding against the numpy oracle, or allow a documented
  ±1 ulp (decided at the P4.2 checkbox).
- After the repack, free the staging buffer; the CPU payload stays for the
  LRU cache as today.

Files: `render/splatatlas_gpu.py` (upload → compute), new
`render/splatpack_gpu.py` (repack shaders), `render/splatpack.py` (oracle
doc), `app/viewport_splat_upload.py`, tests: `test_splat_atlas_gpu.py`
round-trip extended to GPU-vs-numpy pack equality.

Acceptance gate:
- [ ] P4.1 churn run (`sweep_cap.py` level oscillation): max frame time over
      the whole run ≤ P2's worst frame (this is the "no popping" headline)
- [ ] P4.2 atlas contents byte-identical (or documented ulp) vs CPU packers;
      `check` mode still 0 `atlas_bad`
- [ ] P4.3 5 M PLY first load: p95 paint time ≤ P2; peak RSS drops (the old
      ~1 GB `pack_sh` temporaries gone) — log both
- [ ] P4.4 `--screenshot` readiness gate (`splat_uploads_done`) unaffected

Risks: RGBA16F rounding differences; write coherence (staging SSBO →
imageStore → texelFetch needs the existing barrier discipline). Rollback:
keep the CPU packing path one release behind an env switch.

---

### P5 — LOD selection hysteresis (behind penalty, turn gate, cool-down)

Port `lodBehindPenalty = 5` + `lodUpdateAngle = 90` semantics (`quality.ts`
L72-78, `viewer.ts` L706-707) and add an eviction cool-down.

Design:
- `sog_lod_rings.level_need` takes an effective distance per block: blocks
  whose centre is behind the view cone count at `dist ×
  splat.lod_behind_penalty` for **selection only** — culling stays on the
  padded boxes (the edge-pop fix must not move).
- Ramp re-fit triggers: refit `q` when the eye has turned >
  `splat.lod_update_angle` (default 60°), moved > 25 % of the current ring
  width, or the visible set changed. Keep the existing 0.15-q hysteresis as
  the fine gate; camera-idle already holds.
- Cool-down: a record evicted from CPU/GPU may not be re-requested for
  `splat.lod_cooldown_frames` (default 30) unless it becomes the *drawn*
  level again — stops boundary blocks ping-ponging decode+upload.
- All knobs via config, defaults chosen from the P5 measurements.

Files: `assets/sog_lod_rings.py`, `app/viewport_splat_refine.py`,
`app/viewport_splat_bundle.py`, `config.py`, tests: `test_sog_lod*.py`
extensions (behind penalty, refit triggers, cool-down).

Acceptance gate:
- [ ] P5.1 1500-frame orbit: `lod_switches` ≤ 50 % of P2's count;
      `lod_inflight` and decode bytes/s measurably down
- [ ] P5.2 no new visual pops: `diff.py`/`diff_spin.py` vs P2 ≤ 0.001;
      foreground blocks still pin (near-pin gate unchanged)
- [ ] P5.3 scene-open: `refining N/M` converges faster (record seconds)

Risks: behind-penalty delays detail when whipping around — the turn-angle
refit bounds it, and "camera stopped" must always trigger a final refit so
the settled frame is fully correct (upstream's own rule). Rollback: penalty
1 + angle 0 = current behaviour exactly.

---

### P6 — Experimental stochastic + TAA performance mode (opt-in)

The upstream headline trick, ported as an **additional** renderer, never the
default: no blend sort, opaque depth-tested quads with probability-alpha
coverage, temporal accumulation. Config `splat.stochastic: false`, env
`MINDMAP_SPLAT_STOCH=1` for experiments; a View ▸ menu entry marked
"experimental".

Design (follows `stochastic-splat-renderer.ts` frame flow, mapped to GL):
- Reuse: atlas source (P1), projector cache (P2), occlusion (P3), raw-array
  repack (P4), hysteresis (P5). Replace: the radix chain → 256-bucket order
  over survivors only (`order.ts` port: workgroup-local histogram + one
  global atomic claim per bucket, append order within a bucket keeps chunk
  locality); the blend draw → indirect instanced draw of a multi-quad mesh
  (QUADS_PER_INSTANCE 128 upstream; pick by probe) into **its own
  colour+depth target**; fragment keeps itself with probability α
  (per-pixel coverage first; `interleaved`/`jitter` strata variants stay
  unported until noise demands them); compose = accumulate history, then
  blend over the scene exactly where the splat pass sits today (after
  opaques, before the gizmo, writing the SAO coverage channel as today).
- TAA (`taa.ts` structure, simplified first cut): RGBA16F history
  (accum rgb, count, depth); rest cap `splat.stochastic_samples` (default
  64), moving cap ~8 with the halving rule; neighbourhood (variance) clamp
  against ghosting; reprojection through the previous view matrices.
- Correctness interactions — each is a checkbox:
  - picking / selection outlines read the *settled* state or the depth
    target, never a mid-noise frame;
  - `--screenshot` and HTML export force N accumulation frames at the rest
    cap before capture (mirrors "history reached cap");
  - gizmo / post-fx composite after the stochastic pass unchanged;
  - history resets on camera cuts/teleports (no smear).
- VRAM: per-pixel targets ≈40 B/px + cache ≈24 B/splat (upstream's memory
  model); gate the mode like their `cacheFits` check.

Files: new `render/splatstoch.py` (pass orchestration) +
`render/splatstoch_shaders.py` (500-line rule), `app/viewport_splats.py`
(mode switch), post-fx/composite stage, config + tests (unit: bucket-order
oracle vs numpy; GPU: convergence vs settled sorted screenshot via
`scripts/compare_ssim.py`).

Acceptance gate:
- [ ] P6.1 heavy authored view, mode ON: ≥ 25 % faster than P5 at the same
      `splat.lod_budget`; orbit p50 recorded
- [ ] P6.2 still camera converges to SSIM ≥ 0.98 vs the sorted path in
      ≤ 0.5 s (compare_ssim.py, logged)
- [ ] P6.3 moving camera: no flicker worse than the documented baseline
      (screen recording + human check — mark who checked)
- [ ] P6.4 screenshots / picks / export behave correctly under the mode
      (settle logic exercised in tests)
- [ ] P6.5 default OFF — zero impact on the shipped path

Risks: broadest blast radius (image quality is subjective; the sorted path
stays the reference). If P1–P5 already meet the goals, P6 can be descoped
entirely — decide at its start using the P5 numbers. Rollback: off by
default, always.

---

## 6. Order-of-work rationale (why this sequence)

P1 makes one-draw-per-scene the truth; P2 makes the sort cost follow the
screen, not the scene; P4 makes P1/P2's streaming churn cheap; P3 pays off
once frames are already short (it optimises walk mode); P5 reduces how often
P1/P4 work at all; P6 is the optional ceiling that needs all of the above as
primitives. No phase depends on a later one. **Post-P1 revision: P1.5 (atlas
attribute pass + real GPU timers) now gates the RE-ARMING of P1's default and
supplies the dense-cache layout P2 wants; P1.5 and P2 are one coherent slice
of the upstream projector design and may be landed together.**

## 7. Config / UI surface (cumulative)

New keys (all validated in `config.py`, documented in Functions.md §7.1a +
the config section): `splat.atlas`, `splat.occlusion`,
`splat.color_update_angle`, `splat.lod_behind_penalty`,
`splat.lod_update_angle`, `splat.lod_cooldown_frames`, `splat.stochastic`,
`splat.stochastic_samples`. Env overrides: `MINDMAP_SPLAT_ATLAS`,
`MINDMAP_SPLAT_STOCH`. View-menu additions only in P6 (experimental flag).

## 8. Verification checklist — run for EVERY phase (house rules)

0. **Probe hygiene (added 2026-12-18 after an incident):** diagnostic scripts
   must NEVER save over repo scene files — the walk/cmp probes left
   `heavySplatsLOD.json` storing a probe-eye camera (found as "my view looks
   different than my instance"), restored via git. Probes load scenes
   read-only and write only under `%LOCALAPPDATA%\Temp\opencode\p0\`.

1. `nvidia-smi` GPU idle (<5 %) before any timing claim; log util.
1a. Interactive-pipeline tests (refinement, streaming, repaint chains) must be
    SELF-DRIVEN — window shown, input scripted, `processEvents()` only, never
    a forced `grab()` loop: forced paints mask dead-update-chain bugs (the
    P1.5c freeze survived every forced-paint simulation).
2. `.\Scripts\python.exe -m pytest tests -q` — architecture test (500-line
   rule) included; no new skips.
3. `probe_determinism.py` → 0.0; `probe_lag.py` → 0.000 (phases touching
   sort/attr); `testing/LodDiagnostics/diff.py` / `diff_spin.py` on the LOD
   scene vs the last accepted phase.
4. `--perf 1500` + `scripts/bench_splat_fps.py` recorded into §10
   (static / orbit / walk).
5. `walk_pop_probe.py`: 0 hole-frames; `sweep_cap.py` for churn caps (P4+).
6. `Functions.md` updated in the same change (AGENTS.md STRICT rule):
   affected §7.1/§7.1a bullets, config table; quirks/gaps moved to §13 as
   needed. Retire the "atlas is experimental / OFF by default" wording when
   P1 lands.
7. `.\.venv\Scripts\graphify.exe update .`
8. Update this file: gate checkboxes with date + number, §10 log row.

## 9. Fallback rules

- Every phase ships behind a flag (config or env) whose default keeps the
  previous phase's behaviour until its acceptance gate passes; flipping the
  default IS part of the phase but must be a separate final commit, so
  `git revert` restores the old path in one commit.
- If a gate fails after a phase is merged: flip its default off first
  (restores the contract), then decide fix-forward vs revert.
- Never revert P1's fade-weight plumbing together with P2 in one working
  session — P2 builds on the atlas being the draw path.
- The per-record path stays alive through all phases; deleting it is a
  separate decision recorded here, not implied.

## 10. Status log

| Date | Phase | Event | Measured (RTX 2060, util %, build) | Notes |
|---|---|---|---|---|
| 2026-12-18 | — | Plan written from supersplat-viewer study (`1f3e986`, main) | — | baseline runs pending in P0 |
| 2026-12-18 | P0 | Bench extended: `--csv` per-frame series (phase/frame/ms + splat & LOD counters) in `scripts/bench_splat_fps.py`; smoke-verified | — | P0.4 tooling done |
| 2026-12-18 | P0 | **Budget raise (user decision):** `config/mindmap.json` `splat.lod_budget` 6 M→**8 M**, `splat.lod_cpu_cache_gb` 2→**3**; `gpu_cache_gb` stays 4 (6144 MiB card). Rationale: at 6 M the authored view already selected 7.7 M splats with `lod_ramp_q=11` pinned (131/147 blocks at L6) — BASE must reflect the image the redesign must SUSTAIN, not the old compromise. Code defaults in `config.py` untouched. | util 1 % before runs; driver 617.14 | BASE is re-measured at 8 M |
| 2026-12-18 | P0 | 6 M REFERENCE rows (pre-raise, superseded by 8 M BASE): `--perf 1500` per-record `frame_ms_avg=15.60`, sort 0.03 / draw 5.79 ms EMA, 146 drawn, selected 7.70 M, switches_total 16; `MINDMAP_SPLAT_ATLAS=draw` `frame_ms_avg=10.12` (−35 %), atlas 7.75 M/12.0 M slots, 28 sorts, sort_n 7.75 M | util ~1 % | logs: `%TEMP%\opencode\p0\perf_perrecord.log`, `perf_atlas.log` |
| 2026-12-18 | P0 | 6 M REFERENCE bench (windowless, glFinish/paint, 220f warm60): LOAD 58.9 s p50 4.56 worst **304.8 ms**; static p50 **37.53** p95 39.80 max 43.34 (26.6 fps, sort 0.03 draw 5.78, 247 nodes); orbit p50 **168.85** p95 214.29 max 353.67 (**5.9 fps**, sort EMA 35.8 draw 8.6, 277 nodes); 699 uploads / 0 evictions / 3843 MB at the 4 GB cap. Orbit-vs-static gap = the per-record re-sort storm P1/P2 target. | util ~1 % | `base_heavy_perrecord.csv` (6932 rows), `bench_heavy_perrecord.log` |
| 2026-12-18 | P0 | 8 M BASE matrix complete (script `p0\matrix8m.ps1`). `--perf`: per-record 20.61 / atlas 15.59 ms avg. Bench: per-record static 41.9/43.1/45.5 orbit 186.8/263.6/314.6; atlas static 41.1/43.7/47.4 orbit 167.9/355.4/666.6, LOAD worst 675, 38 evictions. Piazzo static 19.7 orbit 31.8. Walk probes 0/0 both. **CAVEAT found later (P1 rows): every `--perf` and mirror-era bench number is CPU-submission-leaning (no per-paint glFinish at the right granularity, mirror mode never really drew); the mirror-era "atlas −24 %" was largely an illusion — see P1 diagnosis rows.** | util 1-2 %, driver 617.14 | `p0\*.log`, `p0\*.csv` |
| 2026-12-18 | P1 | Draw-mode machinery landed (fade table, atlas-only residency, live-mask diff, warm/prefetch routing, age_out, probes; 43 tests incl. new `test_splat_atlas_mode.py`; conftest pins tests off). Gate runs exposed three stacked failure modes, ALL FIXED: (a) `u_fade_ranges[0]` uniform KeyError swallowed → table never uploaded with n>0; (b) sort cache keyed on membership only → stale order after slot moves (NaN-fill, instanceCount 3.3 M of recycled texels); (c) capacity deadlock: partials round-robin + full-record squatting → pressure 98.5 %, never converged → coarse quads → 2 s frames. Post-fix: converges 124 s, hist byte-equal to per-record, 0 holes, 0 MB duplicate cache. | util <2 % | |
| 2026-12-18 | P1 | **HOLD per §9**: steady-state STILL frame, glFinish, converged, authored view: **atlas draw 1682 ms vs per-record 38.7 ms** (and per-record-with-fat-program forced 54 ms; uploads byte-verified at mid-slice splats; instance counts comparable 3.28 M vs 3.75 M; quad-radius sampling legit 5-95 px). Diagnosis points at fat-program x shared-texture random access; the per-record path's structural win is the F3 attribute pre-bake, which the atlas lacks. `resolve_mode("auto")` → `off` (one-line flip back in P1.5). Repro harness kept: `p0\cmp_converged.py`, env probes `MINDMAP_SPLAT_PROFILE/RAD/ICCAP/NOATLASDRAW/NOFADE/FAT`. | RTX 2060 | P1.5 spec added to §5; P2 gains a hard prerequisite link |
| 2026-12-18 | P1.5b | User-reported issues → three fixes (commit `db51df6`): (1) RESIDUAL FLICKER — dense INIT gathered survivors via atomicAdd, so equal-depth ties blended in random order per re-sort (invisible to static benches that never re-sort; every drag frame hit it). Deterministic 3-phase compaction INIT_A/SCAN_D/INIT_B; test pins identical drawn-depth sequences across repeated sorts. (2) REFINEMENT FREEZE — the in-flight window gated PLACE (abandoned partials aged out → re-placed from zero: churn) and the pressure latch closed at 80 % while steady residency IS ~79 % (never released). Window gates upload budget only (finish started records first, then 12 fresh), intake gates 92/80 %, off-screen warm becomes gated under tight, blend/fade placements capped 48. Post-240-frame-drag: QUIESCENT in 49 idle paints (was frozen at 130 pending indefinitely). (3) P5 slice pulled forward: ramp re-fit freezes while the camera moves (30°/25 %/settle gates) — mid-drag level churn was flicker by itself. | util <3 % | rest-pose frame-pair diff 0.0000 mean|d|; walk probe 0 holes / 37 switches (was 144); orbit drag p50 85 ms |
| 2026-12-18 | P1.5c | FREEZE STILL REPORTED — my simulations shared a blind spot with the old code: they FORCE-paint every loop iteration, so a dead repaint chain was invisible. Real app only paints when something schedules one. State dump while frozen: `refining=1, inflight=0, prefetch=1, atlas.ready=True` — a fully-uploaded record merely waiting for the next refine pass, with no trigger left (mirror streaming False = nothing partial; bundles_busy False = no futures). Fix: `_bundle_refine` accumulates pending work (futures, prefetch, blend_prefetch, fades, want!=drawn) and schedules the repaint itself; A/B: DRAINED 7.7 s vs STUCK 30 s+. Plus SPLAT_FIT_MIN_S=0.25 throttle (walking trips the distance gate every frame; settle re-fit bypasses). New bench lows: conv-static **21.2 ms** (50 % of BASE), converge 7.5 s, walk 0 holes / 15 switches. **Method lesson banked in §8: interactive-pipeline tests must be self-driven (processEvents only); forced-grab loops mask paint-chain bugs.** | util <3 % | commit `0c30228` |
| 2026-12-18 | P2d | HONEST GPU-STAGE TIMERS LANDED: `render/gputimer.py` — GL_TIME_ELAPSED query pairs through ctypes (wglGetProcAddress loader twin of `splatsort_gpu._probe_barrier`); one active pair per context, ring depth 4, non-blocking oldest-first `poll()`. `viewport_splat_atlas._atlas_draw_group` brackets the dense sort chain and the atlas draw → new perf stats **`splat_sort_gpu_ms` / `splat_draw_gpu_ms`** (EMA), carried in `bench --csv` + printed in the phase lines. The atlas PROFILE/ICCAP probes moved to `render/splatprof.py::atlas_probe` (500-line rule). New tests `tests/unit/test_gpu_timer.py` (elapsed ≫ submission, stream order, ring-full drop, silent-disabled). | RTX 2060, util 0 % for all 52 in-run samples: bench orbit 95.8 / p95 163.6 (floor 101/169), conv-static **19.2** (floor 21.2), DRAINED 6.5 s, self-screenshot identical; cmp_paths 24.8 vs **bare-HEAD same-code A/B 24.8 → P2d inert**. Honest attribution finally visible: orbit ≈ GPU-sort 23 + GPU-draw 13 of the 96 ms wall (submission EMAs `atlas_sort_ms` ~1.8 UNDERSTATED the sort 10×, as §10 suspected). | per-record-path timer wiring deferred (`viewport_splats.py` at 497/500 lines; draw mode is the gate path). ENV DRIFT: same-code cmp reads 24.8 today vs 21.2 in the floor row — background GPU wake-ups between harnesses (27/65 % spikes observed). From here: gate A/Bs IN-SESSION only, with in-run utilization sampling; bench pre-converge "static" is refinement-streaming-contaminated (CSV: `lod_refining` 22–72) — conv-static is the static row. |
| 2026-12-18 | P2a | LIVE-RANGE-WINDOWED DISPATCH LANDED: `sort_dense(n, …, base)` — PREP_D/INIT_A/INIT_B gained `u_base`, index `dep`/`rk`/live-mask ABSOLUTELY but dispatch over the 1024-aligned window `[align_down(min range), align_up(max range))`; `_atlas_draw_group` computes it from the live ranges (`atlas_sort_n` keeps the span-end meaning, new `atlas_prep_base`/`atlas_prep_n`); the legacy `sort_into` fallback still takes `span_end` unchanged. Prep now REJECTS dead slots on the live word FIRST (before core/shape fetch, depth math and the bake branch) — the previously-paid-for ATTR_DST shadowing rule respected (locals named only `gx`, never x/y/z/r). New stats in bench series; new GPU test `test_dense_windowed_sort_matches_full_span` (windowed == full-span depth sequence + a shifted-window stale-tag exclusion); the contract-named probes `probe_determinism.py`/`probe_lag.py` were referenced in §8 but NEVER EXISTED — they now do (rest-pose pair gate + fresh-vs-settled bake-lag pair, self-driven, temp-only writes). | RTX 2060, util 0 % (52/52 in-run samples): bench orbit **94.2 / p95 160.8** (floor 101/169), conv-static **19.3** (floor 21.2), warm-up 74, LOAD worst 680, converge 7.1 s; repeat run orbit p95 145.9 (75 % background spike mid-run — treated as second-order). GPU attribution: orbit sort 22.9 draw 13.1 (P2d tree 23.4/12.8). Window truth: orbit `atlas_prep_base` avg 634, `atlas_prep_n` ≈ `atlas_sort_n` (10.4 M) — first-fit clusters live slots LOW so the WINDOW is near-no-op; the measured win came from the live-first reject (≈30 % of span invocations inside the window are dead gaps, now one word read). DRAINED 6.4 s; cmp draw 24.8 (same as P2d/HEAD, hist + m 3,282,049 identical); cmp off 34.0 (fallback alive); walk spin-500 cap-none **0 hole-frames / 20 switch-frames** (floor 0/15@400f, off-era 0/144); determinism GATE 0.0000, LAG 0.0000; forced-re-sort DIAG pair 0.15 = screenshot-path flake (§10 P1.3), state values identical across shots (layout 321, rows 4 M, m equal). | Lesson: span bounding is scene-allocator-dependent — recorded so P3 doesn't re-hypothesize it as the orbit fix. P2b SKIPPED by measurement (see §5 note). walk_pop PNG artifacts NOT re-committed: this session's run used `--marks 8` vs the committed 20-mark protocol → non-comparable cameras, reverted to keep accepted-phase artifacts. |
| 2026-12-18 | P2c | 32 B ATTRIBUTE ROWS LANDED — `PREP_ATTR_BODY` bakes the packed row: t0 = (ndc.x, ndc.y f32, packHalf(z_ndc, fogd), colour 10+10+10 | 2-bit shared scale {1,2,4,8}), t1 = packHalf(conic×3+alpha, basis×4); `TEX_ATTR` 4 → 2; `VERT_SPLAT_ATTR` unpacks (`#version 430` for unpackHalf2x16 — the fat VERT_SPLAT/WebGL export untouched). NOT implemented as RGBA32UI images: **moderngl 5.13/NVIDIA silently no-ops `uimage2D` imageStores on any image unit ≠ 0** (imageSize proves the bind; unit-0 works; f4 unit-3 works) — the words are bit-cast through the proven RGBA32F path via `intBitsToFloat`/`floatBitsToInt` (bits round-trip, the NaN-quad incident of §10 P1 already proved arbitrary float bit patterns survive these textures). Oracle parity: the driver's `packHalf2x16` rounds **toward zero**, RNE-overshoot corrected in `splatattr._h16`; `unpack_rows` is the readback twin (attr_cpu stays logical (n,4,4)). `GLSL "packed"` is RESERVED (NVIDIA C1012) — shader args name it `pw`. | RTX 2060: conv-static **18.9** (floor 21.2), DRAINED 6.1 s, cmp draw 26.3 p50 with hist `[16,0,0,4,3,15,109]` + ic 3,282,049 byte-identical to P2a-era; cmp shot A/B vs P2a: mean|d| 0.30, >16 on 0.08 % of px (the documented AA-level quantization delta — positions f32-exact, conic/basis/depth/fog f16, colour 10-bit, alpha f16); determinism GATE 0.0000, LAG 0.0000 (bit-identical first-vs-settled with the new unpack); walk spin-500 cap-none **0 holes / 9 switch-frames / 9 switches** (better than P2a's 20). Attr VRAM 4 M rows: 256 → 128 MB; cap 768 → 384 MB; a growth doubling writes half the bytes. orbit 95.1/168.1 — unchanged within noise, this run had a 66 % background spike: honest verdict = bake-bandwidth was NOT the orbit wall (fetch+bake maths and the CPU mirror are), recorded before P3/P4 targeting. | 5 files: splatattr (pack + oracle + unpack_rows), splatshaders (VERT), splatgpu/splatatlas_gpu (comments; allocations stay f4), splatsort_dense (doc). Tests: 33 pass across attr/dense/degree incl. bit-parity alpha. |
| 2026-12-19 | incident | TDR-HARDENING LANDED (user report: "app crashes mid-navigating, never happened before"). Diagnosis from Windows events: 4x System-4101 (nvlddmkm reset) 00:59:49-01:05:26, each ~4 s BEFORE the python.exe `nvoglv64.dll` 0xc0000409 fastfail (identical offset 10af33d) — the GPU engine hung first, the process died in the driver aftermath. Trigger: the user's experimental config (budget 16 M, gpu_cache 10 GB, sh 3): with atlas-draw NOW the default path (P1.5c), the first paint eagerly allocates `min(2x budget, cache-bytes) x 168 B ≈ 4.9-5.9 GB` on this 6144 MiB card; with their desktop apps resident the working set crossed into WDDM paging -> engine stall > TDR watchdog. Not a numerical regression (three real-window scripted repros — atlas, mixed, classic scenes — survived on the floor config), but the shipped default turned an oversized config from "wasteful" into "fatal" — fixed by construction: new `render/glinfo.py` reads NVX_gpu_memory_info via ctypes (1.1 imports only) and clamps EVERY eager budget to driver-reported-free minus margin (atlas capacity: 768 MiB margin, floor 1 M slots, stat `atlas_vram_clamped`; GpuCache caps: 320 MiB; unknown drivers = previous behaviour). Plus: the P2a window could read `live.w[i>>5]` past `buf_live` when capacity % 1024 != 0 (align_up(span_end) > capacity) — clamped; `MINDMAP_SPLAT_TIMER=0` kill-switch on the P2d queries (inert = stats go stale, no GL query calls). | big-config repro (heavySplatsLOD, real window, orbit+wheel+pan): BEFORE guard the user crashed 4/4 attempts at 00:59-01:05; AFTER: SURVIVED x2 (exit 0, zero new 4101s; `atlas_capacity` 32 M -> 29.3 M -> 27.7 M with the wider margin; VRAM peak 5.74/6.14 GB; honest `splat_sort_gpu_ms` 286-394 ms — still pathological-but-alive, the config's own fault, not the app's). Post-change floor-config: DRAINED 8.0 s, capacity exactly 16 000 000 with clamped=0, caches 4.0/4.0 GB untouched, full suite 876 pass (only the known outliner failure). | ctypes traps banked in §11 pitfall 10: `CFUNCTYPE(...)()(lib.func)` builds a callback TRAMPOLINE whose call is an access violation — configure restype/argtypes in place; and GL_NUM_EXTENSIONS / extension-list enumeration missed NVX on this core context although the counters read — probe the pnames directly (sentinel + drain glGetError). |
| 2026-12-19 | crash-fix | **THE TDR CRASHES ROOT-CAUSED AND FIXED** (user: still crashing, floor config, latest build — my two earlier theories were wrong and are corrected in §11 pitfall 13). Post-mortem: every crash = System-4101 (engine hang -> driver reset) ~4 s BEFORE the `nvoglv64` fastfail — the app died in the dead-device path of a hang IT caused on the ATTRIBUTE-TEXTURE GROWTH frame: `ensure_attr` doubling ran AFTER the paint's sort/draw decisions, releasing the baked texture and allocating an UNINITIALIZED one (glTexImage2D NULL) while `draw.buf_order` still referenced old rows — VERT_SPLAT_ATTR decodes random bits as absurd quad radii -> millions-of-pixels alpha-blended quads -> fill-rate stall past the watchdog -> reset. Scripted benches never hit it (m sat ~0.2M below the 7/8 trigger); real navigation crosses it — which is also why it read as "new with P2" (P2c's rows/thresholds changed when it fires; the defect class dates to P1.5's dense chain). Fix, four layers: (1) attr textures ZERO-FILLED on every alloc (zero row = invisible degenerate quad) and allocated BEFORE releasing the old; (2) explicit `ctx.error` check after `ctx.texture` — moderngl does NOT raise on failed allocation, the old VRAM-fit guard could never fire; (3) growth check MOVED before the sort, forcing a SAME-PAINT re-bake + texture rebind (+ 300-tick backoff while `attr_err`); (4) vertex guard: non-finite coords or >4096 px unpacked extents rejected like culled slots. Timers stay opt-in (exonerated, kept as hygiene). | Evidence: forced-growth storm (initial rows shrunk to 600k, live orbit): doubling chain 600k->1.2M->2.4M->4.8M survived (run2, SURVIVED, `atlas_attr_err` empty, zero new 4101s); earlier run crossed 4.8M->9.6M mid-orbit at m=4,285,593 and kept painting. Unit pins: garbage rows stuffed with +inf render NOTHING (test_garbage_attr_rows_never_rasterize); zero-fill + failed-growth-keeps-old-texture (test_ensure_attr_zero_fills_and_survives_failed_growth). Full suite 879 pass (known outliner only); gates re-run post-restructure: DRAINED **5.8 s**, cmp draw 27.7 p50 with hist `[16,0,0,4,3,15,109]` + ic 3,282,049 byte-identical, DETERMINISM 0.0000, LAG 0.0000, zero TDRs through the whole battery. | If ANY future crash shows 4101-first ordering again, the forensic path is settled: WER CrashDumps + minidump reader (scripts in temp p0), and the suspect list now starts with anything that can make the rasterizer submit absurd geometry. |
| 2026-12-19 | P2c-v2 | TWO USER-REPORTED REGRESSIONS FIXED. (1) **Composite-boundary flicker vs GLBs**: P2c packed `ndc.z` as an f16 half — NDC depth is hyperbolically compressed, so one half-ULP near |z|≈1 is ~60 WORLD units at far=1000: the splat-vs-occluder depth test flipped while moving (my "AA-level" risk note was off by orders of magnitude). New row shape keeps **z as raw f32**: t0 = (ndc.x, ndc.y, z, colour), t1 = (conic ab | conic c,alpha | e1,e2 | theta,fogd) — the basis travels as `(e1, e2, atan2(u1))` (u2 = perp(u1) exactly, so 3 halves carry what 4 did), the vertex reconstructs with one sincos. Still 32 B, same bandwidth win. New pinned test `test_slim_depth_matches_fat_at_opaque_boundary`: opaque plane at the cloud's median z, fat-vs-slim composite over it, occlusion-winner flips < max(64, covered/400) — measured: **55 flips fixed-f32 vs 51,542 with the f16 layout** (a ~940x magnitude the old suites could not see: they only compared against an empty depth buffer). (2) **Second driver crash (03:00) on the FLOOR config** — dump (`%LOCALAPPDATA%\CrashDumps\python.exe.29516.dmp`, parsed with the minidump lib): paint thread inside moderngl→nvoglv64 `fastfail(7)` (driver's fatal-app-exit on its TDR/device-lost path), System-4101 same second. The app-side GL usage was spec-legal, but P2d's *pending query pairs* are exactly what makes a reset un-recoverable for the process — so the timers are now **opt-in** (`MINDMAP_SPLAT_TIMER=1`; default OFF = zero query objects in the shipped path; bench + cmp + self_drain opt in themselves), `begin/end` are OSError-tolerant, and `GpuTimer.release` semantics unchanged. [SUPERSEDED by the next row: crashes continued with timers off — the resets came from the app's own attr-growth hang, not from the queries; timers stay opt-in as hygiene only.] | gates re-run post-fix, all on a quiet GPU: attr/dense/sh-degree/sort-gpu suites green incl. the new boundary test (6 pass in test_splat_attr); full suite 877; DRAINED 8.1 s; cmp draw p50 25.1, hist + ic 3,282,049 identical; determinism GATE 0.0000, LAG 0.0000 (both probes exit 0); bench conv-static **18.6** (floor 21.2), orbit 95.4/151.4, converge 6.7 s; walk spin-500 0 holes/30 switches (first attempt TIMEOUT in stage_a under a background graphify rebuild — contention, not code; clean on retry). | Lesson for P3+: any value the RASTER/DEPTH hardware compares (not just blend inputs) must keep f32 through the pack — f16 is for screen-space magnitudes, never for NDC. If the crash recurs with the timer OFF, the dump is the next data point (bump WER LocalDumps if needed). |
| 2026-12-24 | perf-parity | **Supersplat-viewer parity pass (user: "web holds 120 fps, local is sluggish").** Diagnosis (honest glFinish bench, RTX 2060, 16 M user config): LOAD 37.3 s / worst 1487 ms; static p50 71 ms, orbit 107 ms, conv-static 35 ms; GPU sort 33–45 ms + draw 16–24 ms; 11 M survivors drawn; **193 re-sorts / 900 STILL frames** (atlas layout churn). Reference study (supersplat-viewer v1.44 + engine 2.24): same 53.7 M "Dittrich's tomb" ssog bundle; web reveals coarsest-first (838 k), budget ladder 2/4/8/16 M (default 4 M, NOT 16 M), minPixelSize 2 px, lodBehindPenalty 5, colorUpdateAngle 0.2°, alpha-proportional quad shrink, DPR cap. **Landed (all tests green, 1197 pass):** (1) LOAD — `sample_positions` now decodes a bounded evenly-spaced ≤8 level-0 chunks (`PLACE_MAX_CHUNKS`) instead of all 89 (~178 WebP) → open 37.3→16.9 s. (2) Static churn — dropped the redundant `atlas.layout` sort invalidation (dense order holds RANKS; `live` ranges already catch slot moves) + sticky blend cap (resident partners keep slots) → still-camera re-sort storm gone. (3) P5 behind-penalty — `splat.lod_behind_penalty` (default 5 = web) coarsens selection of behind-view blocks (culling unchanged). (4) Adaptive budget governor — adaptive detail modes now steer the effective LOD budget (`_splat_budget_scale`) from `atlas_m` for bundle scenes (the web budget-cut lever); previously they only steered min_px for per-record splats and did NOTHING for bundles. (5) Precise 8 ms QTimer (120 Hz-capable animation, was 16 ms coarse ≈60 fps cap). (6) `set_live` mask-pop diagnostic now opt-in (was a 32 MB unpackbits per live change). (7) `MINDMAP_SPLAT_DETAIL` boot hook. Split `splat_atlas_mode.py` (500-line rule). **Measured (adaptive120):** LOAD 16.9 s, static p50 15.9 ms (63 fps), orbit 43 ms (23 fps), conv-static **11.8 ms (85 fps)**, GPU sort 9.1 / draw 3.7 ms. **Remaining to a true 120 fps orbit:** P3 occlusion cull + colour-update gating (re-bake SH only on >0.2° turn) + alpha-proportional quad shrink (fill), P4 GPU repack (load hitch), and the user's 16 M config is the web MAX tier (web default 4 M). | RTX 2060, driver 617.14 | `p0\baseline_heavy.csv`, `p0\opt_adaptive120.csv`, `p0\opt_default.csv` |
| 2026-12-24 | P5+P4 | **"Full win" engineering pass (user: complete the plan).** Honest orbit attribution from the per-frame CSV (adaptive120): GPU sort 10 ms + draw 4.5 ms, but the level mix FROZE while moving so the governor never pulled orbit detail down (orbit 3.5 M selected vs conv 1.35 M), plus CPU pack/shift spikes (mirror ≤25 ms, poll ≤31 ms). **Landed:** (P5) budget-governor refits bypass the move-throttle (`budget_changed`) + `SPLAT_BUDGET_COOLDOWN=0` so the drawn count converges DURING orbit (coarsening switches to warm coarse records — cheap, monotonic, not the oscillation the freeze guards); orbit p95 85→50 ms. (P4) `decode_slices` pre-packs the shift-invariant shape/SH streams ON THE WORKER (`_pk_shape`/`_pk_sh`, exactly `pack_shape`/`pack_sh` output → parity by construction); `SplatAtlasGpu.upload` uploads those bytes and packs only core (pivot-shifted) in paint — the ~1 GB `pack_sh` temporary / ~630 ms load hitch leaves the frame. (method) `bench_splat_fps.py` now logs `gpu=(util%, sm_MHz, mem_MiB)` per phase — the GPU was found at 450 MHz base clock with browsers resident (11 % util), which drifts same-code A/Bs ~2x; at boost (1920 MHz) conv-static p50 **13.0 ms (77 fps)** p95 14.5, orbit p50 33.7 ms (30 fps). **Quad shrink (P3a) REVERTED**: modest fill win on this mostly-opaque scene vs the pinned `mm-shaders.js` "2.6 * sqrt" HTML-export token contract + fat/slim/oracle parity — poor risk/reward. **Assessment: literal 120 fps orbit is P6 (stochastic + TAA).** Even fully converged the blended architecture floors ~13 ms (sort 3.6 + draw 4 + CPU mirror ~1.5 + post ~3); the sort-free stochastic renderer (opaque depth-tested quads, probabilistic alpha, TAA, no radix) is the web's 120 fps mechanism and the only path below that floor. P3b colour-gating is architecturally hard here (the dense attr is RANK-indexed, not slot-indexed, so colour can't be cached across re-compactions) and helps translation not orbit; P3c occlusion needs the stochastic depth target (coupled to P6). P6 is a major opt-in renderer (TAA ghosting/clamp, picking, screenshot settle, determinism exemption) — designed in §5, scoped as the next dedicated effort, NOT half-landed on this TDR-hardened pipeline. | RTX 2060, boost 1920 MHz, util 40-63 % logged | `p0\p5_clean.csv`, `p0\p4p5_final.csv`; 1202 tests pass |
| 2026-12-24 | P6 | **Stochastic renderer IMPLEMENTED (opt-in, user-authorized "full P6").** New `render/splatstoch.py` + `splatstoch_shaders.py` + `app/viewport_splat_stoch.py` (StochMixin); `GpuDenseSorter.compact_only` (prep bake + count + identity order, NO radix); config `splat.stochastic`/`splat.stochastic_samples` + `MINDMAP_SPLAT_STOCH=1`; default OFF (P6.5: zero impact on the sorted path). Flow: sort-free compaction → opaque depth-tested stochastic-coverage draw (fragment kept with prob=alpha, per-frame hash) into a private colour+depth target → exponential TAA history → composite over the scene at the splat slot (depth-clips behind opaque, writes SAO coverage). Rest-caching: a converged still view skips draw+accumulate (one composite). **Bug found+fixed:** exponential history normalised by `n` under-covered (dark) until k>>n; now normalised by the accumulated geometric weight `_accum_weight`. **Verified:** GPU tests (compact_only == dense survivors + identity order; programs compile + accumulate); orbit GPU sort 13.4→2.1 ms (radix skip real). **HONEST RESULT (final, rest-cached + brightness-fixed, boost 1920 MHz):** converged static p50 **10.0 ms (≈100 fps)** vs sorted 12.5 ms (80 fps) — rest-caching drops the static draw to a 0.22 ms composite; orbit p50 **26.7 ms (≈37 fps)** vs sorted 36.5 ms (27 fps), orbit GPU sort 13.4→2.7 ms. So P6 DOES beat P5 in steady state once rest-caching landed (the earlier "not a win" reading was the pre-rest-cache first cut, which re-drew every frame). **Remaining trades:** the load/refinement phase runs ~2x longer under the mode (heavier per-paint work extends the drawn-set upload; both modes end load with refinement still churning), and a just-reset view is grainy until the history converges (the --shot is 6 frames). Background GPU load (browsers, util 17-75 %) made early A/Bs noisy; the bench now logs util/clock. P6.2 SSIM / P6.3 human motion check remain manual gates. Default OFF; the sorted P5 path stays the quality reference. | RTX 2060, util logged per phase | `p0\p6_final.csv` (100 fps static / 37 fps orbit), `p0\p6_stoch.csv`; tests test_splat_stoch.py |
| 2026-12-24 | regression-fix | **Spatial offset regression FIXED (user report: GLBs no longer sit on the splats; exe unaffected).** Root cause: the session-1 bounded placement sample (`PLACE_MAX_CHUNKS=8`) shifted the bundle's seat (~4.9 raw units ≈ 53 world units at scale 10.93) and fit extent (~20 %) vs the full-sample placement the frozen exe uses — GLBs were authored against the full sample. Reverted `sample_positions` to the original every-chunk algorithm verbatim (placement correctness > load speed); load speed retained via P4 pre-packing. Functions.md + code comment document the lesson. | measured pivot/seat/extent full vs bounded | 58 sog/bundle tests pass |
| 2026-12-24 | stability | **Foreground-detail + flicker fixes (user: "foreground stays low too long; moving flickers instead of a stable loaded set").** Root causes: (a) the P5 mid-move budget-governor bypass + immediate drawn switches oscillated levels mid-drag (flicker); (b) during motion the wanted levels froze so foreground fine records were not even REQUESTED until settle (foreground stuck coarse); (c) the behind-penalty's hard plane test coarsened visible peripheral foreground. **Fix:** restore the P5-minimal DRAWN freeze (re-fit at move/settle gates; governor budget throttled to 0.25 s, removing the unthrottled mid-move bypass that flickered) + `_prefetch_foreground`: during motion, request the fine record for the top-6 priority visible blocks (bounded background load) so foreground is ready to switch in at settle. Behind-penalty now penalizes only behind-AND-out-of-view blocks (`& ~vis`), never visible foreground. **Two rejected attempts banked:** (1) hold ALL drawn switches during motion via a still-timer → blocked convergence under continuous motion (quiescent=False, 90 s); (2) a full-mix progressive load target (`load_fit`) → 140 stuck prefetches overwhelmed the atlas upload budget, governor stalled at 15.2 M, load 82 s. Bounded top-priority prefetch is the stable fix. New tests test_splat_stability.py. | headless Stage B harness | tests pass |
| 2026-12-24 | lod-parity | **Flight-capture diagnosis + LOD parity pass (user: `lodRecordings/lodcap_20261223_225517` shows 12.9 fps, glitch/flicker/drop-outs vs superspl.at's 120 fps on the same hardware).** New harness `scripts/bench_lod_flight.py`: replays a capture's recorded camera path through the windowless viewport (glFinish timing + `snap_from_viewport` telemetry → per-frame CSV, `--detail/--budget/--cap/--no-sao/--scene` A/B knobs). Root causes, measured: (1) the captured session ran `full` @ `lod_budget 16 M` → 14–28 M splats painted per frame — the web's DEFAULT quality rung is 4 M (its 16 M top rung cannot hold 120 fps on a 2060 either); (2) **the budget was unreachable**: the `q_gate` near pin was absolute — eye-inside blocks pin at L0, 17 pins ≈ 7.6 M splats = the scene's HARD mix floor; adaptive120 bottomed out at its gov floor STILL at 7.6 M (41 fps ceiling BY CONSTRUCTION — the mode's promise was dead in walk-throughs); (3) the symmetric ×1.35 zero-cooldown governor outran the seconds-slow decode pool → 8 s saw-tooth 0.8↔5 M with stuck:160 storms; (4) superseded decodes were never cancelled → the 6 in-flight slots + 4 workers kept finishing abandoned records (in-flight stuck at 6 while stuck:151 wanted records starved = chunk drop; catch-up cascades = flicker); (5) `_prefetch_foreground` requested the FINEST PRESENT level → re-loading the very L0 chunks the governor had just shed. **Landed:** `fit_ramp_budget` pin-slack search (`sog_lod_rings`: `u = need + q·g + slack·(1−g)`, smallest slack that fits, `SLACK_RELEASE` tighten band, budget = enforceable ceiling per the web semantics) + `lod_pin_slack` stat + OSD `pin N.N` + ring-overlay blanks collapsed inner boundaries; governor RATCHET (`SPLAT_BUDGET_RAISE_STEP/WAIT/BAND_UP`: coarsen immediate ×1.35, raise ×1.12 waited; frame-ms joins via a paint-interval EMA with a LEARNED pacing pin — `splat_frame_ms`/`splat_ms_pin` — as a VETO both directions, not a raise precondition: demanding headroom vs 8.34 ms in a scene with a 6 ms app floor locked the mix all-coarse); `_splat_gate_fallback` (the min_px lever at budget floor — the web pairs budget WITH minPixelSize); `_cancel_superseded` (drawn+coarse+blend keys protected, queued-only cancels) + prefetch uses the fit's wanted level; pool 4→6 workers / 6→10 inflight / 4→6 submit; geometry helpers split to `app/splat_lod_geom.py` (500-line rule, re-exported). | Flight replay (RTX 2060, glFinish, boost ~1900 MHz): adaptive120 over the FULL 174 s path p50 **13.0 ms (76.9 fps)** from 77 ms (12.9 fps) captured — drawn mix 785 k–1.1 M where it previously FLOORED at 7.6 M, stuck p95 151 → ≤1, level switches ≈0/paint, atlas-tight gone; full@16 M regression 36.2→35.1/37.0 ms (quality mode, unchanged by design — the caps' catch-up gain measured under GPU contention, flagged). Rejected with numbers: SPLAT_FIT_MIN_S 0.6 (stuck p95 105→151 — delays the same delta, worse); gov floor 0.015 (838 k all-L6 at 12.6 ms vs 0.79 M mix at 13.3 — below the scene's physical minimum, coarser buys ~no fps); MINDMAP_SPLAT_STOCH+adaptive120 (14.4 vs 13.7 ms: the radix stopped dominating once the governor shrank the mix, TAA composite nets negative while moving); NOATLASDRAW probe proves the ~6 ms APP scene floor (GLBs/topics/post/present, splats removed p50 6.0/5.6/5.2 ms) — the literal 120 fps on THIS scene needs the app's own base cost trimmed next, the web page renders ONLY splats which is its true advantage at equal counts. | 33 |
|  |  |  |  |  |

Reference figures carried from Functions.md (pre-ramp, context only, NOT
gates): per-block 15.3 ms @ 6 M budget authored view; atlas 7.98 ms same
view, 150 blocks, 6.0 M slots sorted; slim orbit ≈ 22 ms sort + 17 ms draw
on the 5 M PLY scene (1280×760 harness).

## 11. Session handoff (2026-12-18, post P1.5c)

Commits this arc (oldest first): `3d3d47d` P1 machinery (atlas-only residency,
fade table, throttle scaffolding, probes, held default); `a3a3fe3` P1.5 dense
survivor chain + attribute bake, auto→draw re-armed; `db51df6` P1.5b stable
compaction (flicker), intake retune (freeze), move-freeze (churn); `0c30228`
(+ docs commit) P1.5c refinement paint keep-alive + fit throttle.

### Current architecture (what a paint does, draw mode = default)

1. `_paint_splats` (viewport_splats.py): pump → `_bundle_poll` →
   `_bundle_refine` (frozen mix while moving; gates: 30° turn / 25 % distance
   / settle / key-change, throttle `SPLAT_FIT_MIN_S=0.25`; ends with the
   keep-alive `if pending: self.update()`) → per-record loop (skips every
   `_bundle` node) → `_atlas_mirror` → `_atlas_draw_bundles`.
2. Mirror (`viewport_splat_atlas.py`): places + uploads every bundle record
   this paint references — primaries, off-screen warm (gated under tight),
   secondaries (roles via `node["_role"]`: pf/bpf/fb/fo; blend capped 48,
   upload window 12). Upload order: started partials first, then fresh.
   Intake gates 0.92/0.80 with `atlas_tight`; stranded records (partial OR
   complete) age out after 12 unplaced paints (`age_out` = the LRU teeth).
3. Sort + draw (`splatsort_dense.py` + `splatatlas_gpu.py`): `sort_dense` =
   prep (cull + compact + bake the P2c-v2 32 B packed row — 2 RGBA32F texels
   per survivor: f32 ndc.xy + f32 z + bit-cast half pairs + 10+10+10+2
   colour, basis as (e1,e2,theta) — live-mask gated,
   deterministic rank claims, dispatch bounded to the aligned live-range
   window with the mask reject FIRST) → INIT_A count → SCAN_D bases (+clamped
   instanceCount) → INIT_B deterministic gather → 3×(GHIST_D/COLSCAN/
   SCATTER_D) over m only. Draw: ONE instanced slim `VERT_SPLAT_ATTR` pass
   per model group with `u_fade_ranges` slot weights. Sort cache invalidates
   on: exact camera key (baked attrs are view-dependent!), live set, layout
   version (placement changes), M, budget. Attr texture rows start 4 M
   (32 B packed rows since P2c), double on a 30-paint 4-byte readback
   cadence, cap 12 M = 384 MB (`ATLAS_ATTR_MAX_ROWS`).
4. Classic path intact: `splat.atlas=off` restores per-record everything
   (`_bundle_warm_drawn` / `_splat_priority_uploads` / `_ready` gates);
   `check` mirrors + verifies while per-record draws. Tests pin both routes.

### Current measured floor (RTX 2060, GPU idle, glFinish, authored view, 8 M budget)

| metric | BASE per-record | now (draw) |
|---|---|---|
| converged still (splat_cmp_paths.py) | 38.7 ms | **21.2 ms** |
| bench static / orbit p50 / p95 | 41.9 / 186.8 / 263.6 | **30 / 101 / 169** |
| `--perf 1500` avg | 20.6 | **14.5** |
| load → quiescent | 218 s | **7.5 s** |
| walk spin 400f holes/switches | 0 / 144 | **0 / 15** |
| per-record bundle cache | 1.16 GB | **0 MB** |

**P2 close-out numbers (2026-12-19, same floor config, post crash-fix):**
conv-static 18.6–19.3 ms, orbit p50 94–95 / p95 151–161, DRAINED 5.8–8.1 s,
walk spin-500 0 holes / 9–30 switches, determinism + lag 0.0000, timers
opt-in (`MINDMAP_SPLAT_TIMER=1`). The floor remains the never-regress
baseline. (User-validated live: budget raised to 16M / cache 6 GB — heavy
attr growth across the doubling chain, zero crashes; their
`config/config_baseline.json` + live config drift is user work, leave it.)

Remaining known costs: moving frames pay full-span prep + bake (P2a landed
the live-range window + live-first reject — measured NEAR-NO-OP on this
scene because first-fit pins `atlas_prep_base` ≈ 0, so orbit stays ~94 ms:
the fat is the survivor BAKE (P2c 32 B rows) and the CPU mirror (P4);
LOAD worst ~630 ms = CPU pack slices (P4); attr
growth frames cost one ~650 ms hiccup each doubling (rarify via P2c 32 B
rows or pre-sizing from mask total).

FLOOR-UPDATE note (P2a, 2026-12-18): same-code A/Bs are mandatory from now
on — the machine drifted (bare HEAD cmp_paths reads 24.8 vs the 21.2 floor
row; in-run util sampling catches the background wake-ups that polluted two
early runs). The bench "static" row is method-sensitive (pre-converge
refinement streaming): compare conv-static instead.

### Harness (all in repo now; run with `.\.venv\Scripts\python.exe -X utf8`)

- `scripts/bench_splat_fps.py <scene> --frames N --warm N --converge S --csv out.csv`
  — LOAD/static/orbit/conv-static with p50/p95/max + per-frame atlas_* series
- `testing/LodDiagnostics/splat_self_drain.py [draw|off]` — THE chain-liveness
  regression; must print DRAINED < 15 s (never replace with forced-grab loops,
  house rule 8.1a; nonzero exit at interpreter teardown is benign)
- `testing/LodDiagnostics/splat_cmp_paths.py [draw|off]` — converged glFinish
  A/B + PNG (writes `%LOCALAPPDATA%\Temp\opencode\p0\cmp_<mode>.png`)
- `testing/LodDiagnostics/walk_pop_probe.py --cap none --mode spin --spin 500`
  — holes/switches; rows.json carries atlas_holes/atlas_inflight/skipped
- GPU unit tests: `tests/unit/test_splat_sort_dense.py` (far-first by baked
  depth, exact count, overflow clamp, depth-sequence determinism),
  `test_splat_atlas_mode.py` (intake/gates/fade table/age-out),
  `test_splat_refine.py` (freeze + promotion + eviction)
- Diagnostic envs (documented in Functions.md §1/§7.1a):
  `MINDMAP_SPLAT_PROFILE=1` (stage timings + ic/rpx probes),
  `MINDMAP_SPLAT_TIMER=1` (GL query stage timers — OFF by default since the
  2026-12-19 incident; bench/cmp/self_drain set it themselves),
  `MINDMAP_SPLAT_HOLES=1`, `NOATLASDRAW` / `ICCAP` / `RAD` / `NOFADE` / `FAT`

### Pitfalls already paid for (do not re-earn)

1. `--perf` averages and forced-paint loops are NOT honest for GPU-bound or
   chain-liveness claims; use splat_cmp_paths / splat_self_drain
   (glFinish + converge gate + processEvents only).
2. GLSL: SSBO members need `;` inside the block; `shared` must be at global
   scope; PREP_ATTR_BODY declares `float r` (quat w) — never name a local
   `r` around it (the ATTR_DST token exists for this reason).
3. moderngl: array uniforms are addressed by PLAIN name (`u_fade_ranges`,
   not `[0]`); `Uniform` access throws KeyError for stripped uniforms and
   `_set()` swallows it — verify names after shader edits; `Texture.read`
   has no dtype kwarg (read via FBO for f4).
4. Tests must not inherit the local config: conftest pins
   `MINDMAP_SPLAT_ATLAS=off`; draw-mode unit tests set `_atlas_active`
   directly. Never save repo scene files from probes (house rule 0 —
   `heavySplatsLOD.json` drift incident is documented in §8/§10).
5. Pressure thresholds must bracket the real steady-state residency (~79 % of
   the 2×-budget atlas with warm+blend), or the latch freezes intake; the
   in-flight window gates UPLOAD budget only, never PLACE of already-placed
   records (stamping must survive or age_out churns partials forever).
6. Equal-depth stability requires the deterministic INIT_A/SCAN_D/INIT_B
   compaction; any atomicAdd-positioned gather reintroduces blend flicker
   (test pins the depth-sequence identity).
7. `graphify` = `.\.venv\Scripts\graphify.exe` (not on PATH); run
   `update .` after code changes. 500-line rule hot files:
   viewport_splats ~495, splatsort_gpu ~390, splatatlas_gpu ~410,
   viewport_splat_atlas ~367 — new work goes to splatsort_dense / splatprof /
   new modules, or split before growing.
 8. (P2a) GLSL SSBO indexing with `u_base`: int+uint mixing does not compile
    — cast once (`uint(u_base) + g`) and keep the bounds test on the
    RELATIVE index (`g < uint(n) && …` — GLSL && short-circuits, so OOB
    reads stay impossible when the dep buffer is grown to `base + n` exactly.
 9. (P2a) probe protocols: `walk_pop_probe --marks N` changes the camera set
    (8 vs the committed 20-mark run → non-comparable PNGs); determinism
    gates use in-run consecutive pairs, never cross-run shots (§10 P1.3
    flake); forced-re-sort pairs are DIAG-bounded, not strict.
 10. (incident) ctypes GL entry points: `CFUNCTYPE/WINFUNCTYPE(...)()(attr)`
    where `attr` is a `ctypes` imported FUNCTION (e.g. `windll.opengl32
    .glGetString`) creates a CALLBACK TRAMPOLINE — calling it is an access
    violation. Configure `.restype/.argtypes` on the attribute in place
    instead; only wrap with a prototype when the value is an int address
    (wglGetProcAddress result). Also: `glGetString(GL_EXTENSIONS)` is NULL
    on core ≥ 3.0, and this driver's `GL_NUM_EXTENSIONS`/glGetStringi
    enumeration misses NVX_gpu_memory_info while the counters work — probe
    pnames directly (sentinel write + drain `glGetError`).
 11. (incident) the shipped default IS a config hazard surface: P1.5c's
    atlas-draw default turned `lod_budget 16 M + gpu_cache 10 GB` from
    wasteful into an eager 5.9 GB allocation that TDRs the GPU. Any future
    eager allocation (attr growth included — deliberately NOT clamped: a
    near-zero clamp silently drops all survivors; allocation failure
    correctly degrades to the fat draw) must clamp against
    `render/glinfo.free_bytes()`, never against config arithmetic alone.
 12. (P2c-v2) **NDC depth must never be half-float.** z_ndc is nonlinear in
    world depth (≈2/d² slope): one f16 ULP near |z|≈1 is tens of world
    units, so the splat-vs-GLB depth TEST flips while moving = the reported
    composite-boundary flicker (unit proof: 51,542 occlusion flips with f16
    z vs 55 with f32 — invisible to a fat-vs-slim diff on an EMPTY depth
    buffer). Rule: f16 packs may carry screen-space MAGNITUDES (conic,
    basis, fog, alpha) — anything the fragment maths only softens — but
    values a hardware COMPARE consumes stay f32. The basis fits as
    (e1, e2, theta) because u2 = perp(u1) exactly.
 13. (crash post-mortem 2026-12-19) the python.exe aborts in `nvoglv64`
    (identical offset, fastfail 7) were **downstream of a GPU hang the app
    itself created**: attr-texture growth (`ensure_attr`) ran AFTER the
    frame's sort/draw decisions, so the growth paint drew the stale order
    buffer against a freshly `glTexImage2D(NULL)`-allocated texture —
    uninitialized bits decode to giant alpha quads -> fill-rate stall ->
    4101 TDR -> dead-device abort. Scripted benches missed it because m
    sat just under the 7/8 trigger. Rules banked: (a) an eager texture that
    can be swapped mid-frame must be **zero-filled** (a zero attr row is
    invisible) and **allocated before the old one is released**; (b) the
    growth check belongs BEFORE the dispatch it invalidates, forcing a
    same-paint re-bake; (c) vertex shaders must reject non-finite/huge
    unpacked values (4096 px cap) so no garbage row can ever rasterize;
    (d) `ctx.texture()` does NOT raise on failure — moderngl leaves a
    `GL_INVALID_VALUE` and a broken object, so check `ctx.error` after
    big allocations; (e) TDR forensics: System log 4101 timestamps come
    first, the app crash ~4 s later — always check which side hung. The
    GL query pairs (P2d) were exonerated (crashes persisted with them
    off); they remain opt-in as hygiene, not as a fix.

### Next-phase start lines (spec detail in §5)

- **P2a**: DONE 2026-12-18 (window + live-first reject; measured near-no-op
  on this scene — §10 row; the orbit target now belongs to P2c bake
  bandwidth + P4 CPU mirror).
- **P2c**: DONE 2026-12-19 (packed 32 B rows — but NOT as u32 images:
  moderngl 5.13/NVIDIA silently no-ops `uimage2D` stores on image units ≠ 0,
  so the packed words are bit-cast through RGBA32F via intBitsToFloat; the
  vertex unpacks with floatBitsToInt + unpackHalf2x16, GLSL `packed` is a
  reserved word — name it `pw`). The bake oracle must mirror the driver's
  round-TOWARD-ZERO float→half in packHalf2x16 (`splatattr._h16`), bit-parity
  was proven by the alpha test. Remaining VRAM/hitch headroom gained; orbit
  wall unchanged within noise — the dense sort chain's fat is now the
  3.3 M-survivor fetch/bake MATHS, P3 occlusion + P4 CPU mirror are next.
- **P2b**: SKIPPED by measurement (decision recorded in §5).
- **P2d**: DONE 2026-12-18 (`render/gputimer.py`, honest
  `splat_sort_gpu_ms` / `splat_draw_gpu_ms` in bench + --csv, A/B inert).
- **P3**: `render/splatoccl.py` (port reduce.ts 8/32px grids + nodesRemoved
  rule), auto-suspend <8 %; `splat.color_update_angle` geometry/colour split.
- **P4**: `render/splatpack_gpu.py` compute repack → atlas uploads from raw
  arrays, no numpy in paint (kills the 630 ms load hitch).
- **P5**: behind-penalty ×5 + cool-down on top of the existing freeze;
  **P6**: per §5 after a go/no-go review against P2–P4 numbers.

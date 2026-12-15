# Investigation: splat render FPS and attribute-path frame spikes

## Goal
Get the GPU splat pass fast on the RTX 2060 (5M-splat `piazzo` capture in
`splat_scene.json`) without order flicker, targeting 60+ fps in the app while
orbiting. Current state is correct but slow; see "Current state".

## Background (what was established, in order)

1. **The app ran the CPU sort fallback for a long time.** `app/main.py` asked
   for GL 3.3, so `viewport._gpu_sorter` was None and every sort ran on the CPU
   (30-440 ms per frame). Fixed: `main.py` now requests GL 4.3 (`fmt.setVersion(4, 3)`).
   Check any run log for `GL 4.3.0 ... gpu_sorter on`.

2. **Measurement pitfalls.** The bench and probe scripts force GL 4.3
   themselves, so they exercise the GPU path. "fps" in these scripts is
   `1 / median paint time`, not delivered frames. Some early runs looked fast
   only because the 5M capture was off screen (4 ms frames vs 30 ms).

3. **Flicker on orbits, root cause 1 (fixed).** Attribute (slim) path bakes
   screen positions at sort time and does not follow the camera between
   re-sorts. Hysteresis reuse then drew stale positions. Fix in use: the app
   draws the fat vertex program (`attr=False` in `viewport_splats._paint_splats`).

4. **Flicker, root cause 2 (fixed).** The old GPU sort used 1024 depth buckets
   with atomic placement, so splats in one bucket came out in random index
   order. Within a bucket the error reached a full bucket width (~0.6-0.8
   units here), and bucket edges moved as the camera moved. Fixed by
   `src/mindmap/render/splatsort_passes.py`: an exact three-pass stable LSD
   radix sort on the full 32-bit depth key (11-bit digits, 8192-entry groups,
   bitonic in-group ranking). Verified: 0 depth-order violations on 200k
   splats across 3 views; identical pixels across fresh sorts; new test
   `test_gpu_sort_is_exact_depth_order` in `tests/unit/test_splat_sort_gpu.py`.

5. **Cost of the exact sort.** Clean-ish numbers (RTX 2060, 1280x760 harness,
   `scripts/bench_splat_fps.py splat_scene.json`):
   - Bucket sort + fat draw (old): static ~21.6 ms, orbit p50 24.5 / p95 27.6 ms.
   - Exact sort + fat draw (current): static ~43-45 ms, orbit p50 ~70 ms.
   - Probe `probe_locality.py`: draw in index order = 26.9 ms; draw in exact
     depth order = 36.7 ms (file order) and 51 ms (after the Morton reorder,
     reverted). The depth-ordered draw jumps randomly through the splat
     arrays (index space), so the per-instance texel fetches miss cache.

6. **Tried and reverted:**
   - Morton (Z-curve) storage reorder at decode (`assets/splat_order.py`,
     deleted). Made depth-ordered draw slower (37 -> 51 ms). Also doubled decode time.
   - Slim attribute path with re-sort on every camera move (no hysteresis):
     static 16 ms (~61 fps), but orbit and static frames show spikes: p95
     160-650 ms, max up to 1.5 s. Cause NOT found. Reverted to fat draw.

7. **Machine noise.** Late runs showed the GPU at 98% utilisation with 2.5 GB
   used while the benchmark was not running (other GPU apps: Chrome,
   Creative Cloud, etc.). Before continuing, close GPU-heavy apps and confirm
   with `nvidia-smi --query-gpu=utilization.gpu --format=csv` that the GPU is idle.

## Current state of the code (as of this plan)
- `render/splatsort_passes.py`: INIT / GHIST / COLSCAN / SCATTER shaders (exact radix).
- `render/splatsort_gpu.py`: `GpuSplatSorter.sort_into` dispatches prep, init,
  3 x (ghist, colscan, scatter), then a draw barrier. `_grow_pairs`,
  `_grow_colpre`. Prep (`_CS_PREP`) still writes `dep` tags and `rng`, and
  optionally the F3 attribute texture (`attr` param).
- `render/splatgpu.py`: `SplatGpu.draw(..., attr=...)`, indirect draw via
  `buf_cmd` (instanceCount set by the GPU). `ensure_attr()` allocates the
  attribute texture (+64 B/splat).
- `app/viewport_splats.py` `_paint_splats`: hysteresis gate
  (`view_resort_needed`, 1 deg / 1% distance, `SPLAT_SORT_*` constants),
  cull padding `pad_px` (2 deg). Draw currently `attr=False`.
- Stale-attribute condition for the slim path is NOT in the code now.

Known gaps still open: the attribute path is disabled in the app. Functions.md
§7 F3 says so; §13 documents the exact sort.

## Investigation plan (next session)

### Step A: clean baseline
1. Confirm the GPU is idle (see point 7). Abort if utilisation > 5%.
2. Run `.\.venv\Scripts\python scripts\bench_splat_fps.py splat_scene.json` 3 times,
   record static / orbit p50 and p95, and the `GL` line.
3. Run `probe_locality.py` (in `AppData\Local\Temp\opencode`, recreate if
   missing: loads the scene, measures exact-order draw vs index-order draw).

### Step B: find the spikes in the slim path
Hypotheses, most likely first:
1. **Image-store writes in prep.** `PREP_ATTR_BODY` writes the attribute texture
   with `imageStore` per splat (4 texels, `ivec2` via `%`/`/` on a 2D tiled texture).
   Check `attr` texture tiling width `w_attr` and the `bind_to_image` call in
   `sort_into`. Test: time one sort with attr on vs off, and per-frame GPU time with
   `GL_TIME_ELAPSED` queries around prep.
2. **Barrier cost.** `_BITS_DRAW` includes TEXTURE_FETCH and SHADER_IMAGE_ACCESS
   (0x8, 0x20). A full cache flush each sort could stall. Test: remove those bits
   in a scratch copy and see if spikes go away (correctness is then unverified
   but the timing signal is informative).
3. **Driver texture re-validation.** Writing a `RGBA32F` texture via `imageStore`
   and reading it via `texelFetch` in the same frame may force a driver copy.
   Test: double-buffer the attribute texture (write set B while draw reads set A).
4. **VRAM pressure.** Count GPU memory: core, shape, SH, attr, ka/kb/ia/ib, dep,
   order, colpre. For 5M this should be ~1.3-1.5 GB; the app also holds the
   scene textures. Check `nvidia-smi` while running the bench.

Measurement method for spikes: record per-frame paint times with timestamps
(as in `AppData\Local\Temp\opencode\run_orbit_ui.py`, which logs p50/p95 every
2 s) and correlate spikes with sorts (sort count per frame) and attr writes.

### Step C: decide the draw path
- If the slim path can be made spike-free, keep the exact sort plus slim draw
  with the stale-attribute condition restored (re-sort on any camera move in
  the slim path, or per-frame attr rewrite). Re-check the flicker with
  `probe_lag.py` (on-frame vs fresh-truth diff must stay 0.000) and
  `probe_determinism.py`.
- If not, consider a gather pass: write the per-splat data into sorted order
  (sequential reads in the draw). Trade: one extra scattered write per sort.

### Step D: Step 2 work (out of scope here)
Spatial chunking and LOD are still required for 120 fps at 20M+ splats.

## Verification checklist for any change
- `.\.venv\Scripts\python -m pytest tests -q` (597 tests, architecture 500-line
  rule included; module `splatsort_gpu.py` is near the limit).
- Determinism: `probe_determinism.py` -> |render-prev| = 0.0.
- Exact order: `tests/unit/test_splat_sort_gpu.py`.
- Lag: `probe_lag.py` -> on-frame vs truth = 0.000 (reuse frames must match a fresh sort).
- Update `Functions.md` (§7 F3, §13) and run `.\.venv\Scripts\graphify.exe update .`.
- Do not claim fps numbers without a clean GPU; list the GPU utilisation before each run.

## Key files
- `src/mindmap/render/splatsort_passes.py` (exact radix passes)
- `src/mindmap/render/splatsort_gpu.py` (prep shader, dispatch, buffers)
- `src/mindmap/render/splatattr.py` (attribute prep chunks, `PREP_ATTR_BODY`)
- `src/mindmap/render/splatgpu.py` (SplatGpu textures, draw, `buf_cmd`)
- `src/mindmap/render/splatshaders.py` (`VERT_SPLAT` fat, `VERT_SPLAT_ATTR` slim)
- `src/mindmap/app/viewport_splats.py` (`_paint_splats`, hysteresis, cull params)
- `src/mindmap/render/splatsort.py` (`view_resort_needed`, CPU oracle)
- `scripts/bench_splat_fps.py` (whole-viewport benchmark)
- `Functions.md` §7 (splat section) and §13 (known gaps)

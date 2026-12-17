# LodDiagnostics — piazzo full-PLY vs SOG-LOD visual A/B

Purpose: check whether the adaptive LOD chunk loading (the `lod-meta.json`
bundle path) reproduces the full `piazzo.ply` render. The LOD was generated
from that exact PLY (level-0 count 4,998,001 == `element vertex 4998001`).

**Status: the test confirmed the user-visible bug, two fixes were applied in
the app, and the artifacts below are the AFTER-fix state** (see "Findings"
for what the bugs were).

## Artifacts (the requested four, regenerated post-fix)

| file | what it is |
|---|---|
| `full.json` / `full.png` | scene importing `assets/splats/piazzo.ply`, auto-fitted, rotated upright (rot_x = −π/2), camera eye **at the asset centre** looking along the capture's forward (+Z), captured after every GPU record uploaded |
| `lod.json` / `lod.png` | same, importing `assets/splats/piazzo/lod-meta.json` — now places within 0.15 % scale / 0.2 world units of the PLY, and `splat_uploads_done()` clears |
| `*_diag.json` | placement + per-settle LOD stats + GPU-cache pending-upload dump |
| `lod_log.txt` | settle trace of the lod run |
| `diff_heat.png` | amplified \|full − lod\| of the two PNGs above |

A/B numbers, `full.png` vs `lod.png` (same camera convention, each scene
centred on its own asset):

| metric | before fixes | after fixes |
|---|---|---|
| MAE | 23.3 / 255 | **4.96 / 255** |
| PSNR | 17.96 dB | **30.15 dB** |
| SSIM | 0.2071 | **0.9057** |
| px > 0.2 diff | 11.7 % | **0.11 %** |
| LOD fit scale | 21.583 (−2.0 %) | **22.051 (−0.15 % vs PLY)** |
| LOD seat | 149.34 (+9.8) | **139.70 (+0.15 vs PLY)** |
| stranded GPU records | 109 (uploads never done) | **0 (`uploads_done: true`)** |

## How to regenerate

```
.\.venv\Scripts\python.exe testing\LodDiagnostics\lod_diag.py ^
    --file assets/splats/piazzo.ply ^
    --scene-out testing/LodDiagnostics/full.json ^
    --png-out testing/LodDiagnostics/full.png ^
    --rot-x -1.5707963267948966 --timeout 300

.\.venv\Scripts\python.exe testing\LodDiagnostics\lod_diag.py ^
    --file assets/splats/piazzo/lod-meta.json ^
    --scene-out testing/LodDiagnostics/lod.json ^
    --png-out testing/LodDiagnostics/lod.png ^
    --rot-x -1.5707963267948966 --timeout 300

.\.venv\Scripts\python.exe testing\LodDiagnostics\diff.py ^
    testing/LodDiagnostics/full.png testing/LodDiagnostics/lod.png

.\.venv\Scripts\python.exe testing\LodDiagnostics\check_l0_vs_ply.py   # CPU-only
```

`lod_diag.py` drives the real app (MainWindow, `add_asset_paths`, the paint
pumps) and only captures once the bundle refine has settled: no in-flight
decodes, no refining/prefetch blocks, drawn level histogram == wanted level
histogram, and every **live** (visible-drawn/blend/prefetch) GPU record ready.

## Findings (the two bugs, fixed in the app)

1. **Stranded GPU uploads kept `splat_uploads_done()` False forever**
   (fixed in `viewport_splat_refine.py::_bundle_prune_gpu` +
   `gpu_cache.py::GpuCache.drop`).
   `viewport_splats.py` gates readiness on *every resident record in the whole
   GPU cache*. Stage-A/coarse records of blocks that scrolled off-screen (or
   changed level) while still partially uploaded had no draw node any more, so
   nothing ever called `rec.upload()` again — they sat resident at 0 % forever
   (109 of them on this test), and the `--screenshot` readiness gate could
   therefore never open for a bundle scene. Refinement now releases resident
   records that are neither ready nor live; the CPU payload stays, so a block
   that comes back just re-uploads.

2. **Stage-A placement drift vs the PLY path** (fixed in
   `assets/sog_lod.py::sample_positions` + `viewport_splat_bundle.py::_bundle_place`).
   Placement (pivot = median, seat = p1 floor, fit = p1–p99 extent) was
   computed from the ~78k-splat COARSEST level. Decimation prunes exactly the
   sparse tails percentiles measure, so on piazzo: p1 floor 1.08 units high,
   depth p1 4.34 units off → the bundle loaded **2 % mis-scaled and ~10 world
   units floated** vs the same `.ply` (this is why the two images used to
   score SSIM 0.21). The bundle is now placed from a bounded, fixed-seed
   uniform sample (262k splats) of its own **level-0** means textures — level 0
   *is* the source capture (verified: `check_l0_vs_ply.py`, spans match the PLY
   to 6e-4). The sample runs on the decode pool in parallel with Stage A
   (means-only decode, ~+0.1 s wall here), so nothing uploads before placement
   is final and no record ever needs moving. Note: uniform-random, not
   regular-stride sampling — striding aliases with splat ordering and reopens
   the p1/p99 bias (~0.47 raw units at 262k; random: 0.01).

3. **The adaptive selection itself was fine**: with `lod_budget=12M` > the
   5M-splat scene, `fit_ramp_q` returns the "budget affords everything" branch
   (q = −11) and all 44–46 visible blocks settle at L0 within seconds.

## Known gaps of this harness

* The settle gate ignores fully-uploaded off-screen records (correct; they
  don't affect the frame).
* Both scenes save with empty `fillers`; opening them in the app heals the
  skyline fillers back in (D21/D22), the saved frames here have none.


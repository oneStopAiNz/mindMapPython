# LOD captures — 2026-12-17

Viewport screenshots from the ramp-LOD debugging session (live app, real GPU,
`--screenshot`-style grabs after the pipeline settled). All LOD shots are
`heavySplatsLOD.json` (bundle = 7 levels, 53.7 M → 0.84 M splats); the
reference is `heavySplatsFull.json` (raw `scene.ply`, 53.7 M splats, ~12.7 GB,
takes ~60 s to decode). Runtime config at capture time:
`lod_budget 12 M, sh_degree 1, gpu_cache_gb 8`.

## The A/B pair that matters

| file | what it shows |
| --- | --- |
| `2026-12-17_fullPLY_reference.png` | **The target look**: full PLY, its authored camera. Everything at native resolution. |
| `2026-12-17_lod_settled_church.png` | LOD scene, its authored camera, captured 20 s after open (converged: `refining=0`). Facade L1–L2 (~1.5 px splats); softness vs the reference is the 12 M-of-53.7 M budget spent where you look. |
| `2026-12-17_lod_d100_block_overlay.png` | The same view, settled, with every block whose rendered splats exceed 2.5 screen px boxed and labelled (block, drawn level, splat px). Used to find the blue-circled smears: the window/door blobs belong to blocks b201/b225 — canopy whose box SURROUNDS the eye (face distance 0). |
| `2026-12-17_lod_settled_near_pinned.png` | After the q-gate fix: budget pressure now spares the foreground (`need~0` blocks pinned at their finest level). Grass speckle largely gone; drawn hist now starts with 13–15 blocks at **L0**. |
| `2026-12-17_lod_before_after_nearpin.png` | Side-by-side of `lod_camera_d100.png` (before) and `lod_settled_near_pinned.png` (after). |

## Timeline of the LOD view (same scene)

| file | what it shows |
| --- | --- |
| `2026-12-17_lod_scene_open_early.png` | Frame grabbed as soon as Stage A + uploads finished — refinement NOT yet done, everything coarse. The look you reported as "chunks don't load". |
| `2026-12-17_lod_camera_d100.png` | Settled, camera distance 100 (authored pose). |
| `2026-12-17_lod_camera_d250.png` | Settled after pulling back to 250 — the ramp re-fits, foreground grass/cemetery gets its levels via the blend bands, no boundary patches snap. |
| `2026-12-17_lod_camera_d550_rings_overlay.png` | Pulled back to 550 with the `*` ring overlay on: the level-boundary spheres (√2 apart) + block boxes coloured by their wanted level. |

## The broken-frame demos (why scene-file swaps fail)

The bundle node and the PLY node place the same capture at **different world
poses** (`pos y = -188.6` + extra pitch/yaw are the bundle frame's pivot
compensation; the PLY uses `pos y = 0`, `rot = (-1.4724, 0, 0)`).

| file | what it shows |
| --- | --- |
| `2026-12-17_fullPLY_wrong_LOD_transform.png` | PLY rendered with the LOD scene's *transform* → scene ~190 units below ground, yawed: vegetation smudges. |
| `2026-12-17_fullPLY_wrong_LOD_camera.png` | PLY, correct transform, but the LOD scene's *camera* → content hangs at the top of frame. |
| `2026-12-17_lod_wrong_fullPLY_camera.png` | LOD bundle viewed through the PLY scene's camera → different framing (the two placements differ). |

`heavySplatsFull.json` in the repo root is now fixed (valid JSON, PLY transform
+ PLY camera) and reproduces the reference shot.

Capture drivers: `%TEMP%\opencode\lod_settle_shot.py`, `lod_motion_shots.py`,
`lod_full_shot.py` (real Qt platform — do NOT set `QT_QPA_PLATFORM=offscreen`,
QOpenGLWidget cannot paint there on this machine).

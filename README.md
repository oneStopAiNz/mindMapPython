# MindMapApp

A pure-native Python re-implementation of the **3D spatial mind-map** from
`https://1stopai.co.nz/sandbox2` ("MindMap Example"), plus a new GLB asset
capability (200 high-resolution `.glb` meshes per scene with per-frame
camera-frustum visibility culling).

- **Build plan:** [`PLAN.md`](PLAN.md) — stack decision (Option B: PySide6 + moderngl),
  architecture, subsystems, 15-week milestone schedule, budgets, risks, DoD checklist.
- **Historical spec:** [`docs/parity-spec.md`](docs/parity-spec.md) — the full
  feature / keyboard-shortcut / camera-control specification reverse-engineered from
  the deployed web app. **Since 2026-12-04 (PLAN.md §12 D25) web-parity is no longer a
  constraint** — the app extends beyond the web UI (menu bar, mouse up/down pan, gizmo
  sizing); `scene.json` file-compatibility with the web app is deliberately kept.

## Quick orientation

```
MindMapApp/
├── PLAN.md              # what gets built, in what order, and how it is verified
├── README.md
├── assets/              # sample .glb validation corpus (user-provided; see tests/assets/)
├── docs/
│   ├── parity-spec.md   # recovered spec (features, shortcuts, camera, scene.json schema)
│   └── captures/        # golden reference screenshots from the web app + manifest.json
├── src/mindmap/         # package (spec_constants + contract-encoded keymap live today)
├── tests/               # unit/ compat/ assets/ (counts in Status below)
└── (packaging/ created during Phase 14 — see PLAN.md §4)
```

## Status

**§14 checklist COMPLETE · Phases 0, 3, 4, 5, 6, 9, 10, 11, 12 ✅ (2026-12-04).**

New since persistence & scale — **web-faithful persistence (Phase 11)**: SAVE emits files the
deployed web app itself could load (key order, Vector3/Euler `{isEuler,_x…}` shapes,
the inverted `light.enabled` quirk mirrored raw, override-hex precedence, links on
start topics only; 15 corpus round-trip tests) — and **GLB assets at scale (Phase 12)**:
the 4 sample meshes import with mipmapped textures, ground-seat automatically, and a
generated **200-asset scene paints ~16.3 ms/frame** with 41 drawn / 159 frustum-culled
nodes, SHA1 geometry dedupe (4 uploads, 21.9 MB resident under a 4 GB LRU cache with
cooldown + CPU-retained re-upload), quarantine for bad/Draco files, and CLI flags
`--assets DIR` / `--perf N`. Asset manifests persist inside `scene.json` under an
additive `assets` key the old web ignores harmlessly.

- Window boots natively: **Qt menu bar** (File / Edit / Transform / View / Help — the
  web blue-rail functions transferred there, see D25), header quick strip (Shadow Toggle /
  Add Topic / **Add GLB** / Save / Load), sliding text & color popups,
  Add-Topic modal with the spec's exact fields (incl. the unused intensity slider).
- Viewport: grid ground, fog, topic boxes w/ spec light rig (Lambert preview), link
  curves + arrow cones, axis marker, selection wireframe — and now **extruded beveled
  3D text labels** on every topic (helvetiker JSON → contours → earcut caps → bevelled
  extrusion, multi-line; `t`-edit rebuilds live).
- **Transform gizmo** (`w/e/r` modes, `q` pure-select hide-gizmo, `d` duplicate): constant-screen-size
  arrows/cones/plane-quads + rotate circles + scale cubes, analytic ray picking,
  constrained drag with **live link-curve rebuild**, hover highlight, orbit suppressed
  while dragging. Topic picking upgraded to true ray→AABB.
- Mouse scheme (D25-extended): left-pan / **middle-drag pans up & down (world Y)** /
  right-orbit / wheel-zoom / dblclick-fly — plus the old `screen-space panning`
  toggle now genuinely pans along the camera plane. Exponential.InOut tweens,
  100–800 clamps, polar ≤90°.
- **Gizmo size shortcut:** `+`/`-` (also `=`/`_`) scale the whole transform gizmo
  (×1.25 steps, clamped 0.001–3.0, default 0.4, `Ctrl+0` or View→Transform resets) —
  geometry, pick tolerances and drag math all derive from the factor; and the
  gizmo **auto-shrinks near the pivot** (its world floor is capped at the camera
  distance) so zooming in never engulfs the view. In the keymap as
  `gizmo_grow`/`gizmo_shrink`; in the menu bar under **Transform**.
- scene.json LOAD works against the real web corpus (camera pose, topics, links,
  rotation); SAVE writes preview-format JSON — byte-perfect web schema at Phase 11.
- Tooling: `--screenshot` CI capture, `MINDMAP_GIZMO=rotate|translate|scale` boot env
  for per-mode captures, `scripts/diag_standalone.py` Qt-free engine harness.
- **Shadow Toggle is real now (Phase 9):** faithful three.js SAO port — 7-sample×4-ring
  spiral + depth-limited gaussian blur (r8/σ4), app params verbatim
  (intensity 0.009, bias −0.122, scale 3.78, kernelRadius 12.87), fed from the render
  target's depth texture; contact darkening matches the web's subtle AO signature.
- **Phase 5 wired:** `PageUp/PageDown` child-link tour (incl. the §7.2 double-advance
  quirk), `[`/`]` camera-pose history (D4-complete: web's first-press crash clamped),
  `m` animated glitch shader ported verbatim from the extracted mw-class source,
  per-topic point lights in the lambert pass (light button / `l` dims real lighting),
  ground double-click moves the insertion marker and Add-Topic places at it (§7.5 quirk).
- **Filler skyline (Phase 3):** the 3×500 spec-exact towers (unclamped colors, seeded
  ranges) render as baked world-space buffers — one draw per cluster; saved & restored
  with the scene, so loading a web `scene.json` reproduces its exact 1500-cube layout
  (verified vs `scene_boot.json`; diagnostic SSIM 0.463, framing-limited until Phase 13).
- **Parity corrections D15/D16:** Delete and `d` behave like the web — filler cubes only
  (base topics are undeletable there); fillers use baked buffers, not fragile
  divisor-instancing. Topic-light strength recalibrated (k=0.08): 9.9% pixel response,
  peak Δ130 — visible and web-plausible.
- **Radial 3D widget — RETIRED (D26, 2026-12-04):** the half-disc fan menu UI
  (`viewport_widget.py`, billboard/splash GL programs, icon textures, paint pass,
  BTN click routing, `MINDMAP_WIDGET` hook) was removed — the user plans a
  different interaction. Its Qt-free core helpers stay in `mindmap.render.widget`
  (fan layout, gear anchors, `billboard_basis`, `pick_button`, `splash_mesh`) with
  the §3.6 constants, bundled icons and unit tests kept for the future design.
  The widget's actions remain on keys (`l` light, `c` color, `t` text) and the menu bar.
- **Assets are interactive (D20):** click a GLB — it selects (yellow world-AABB
  wireframe), drags with the **gizmo** (`w/e/r/q/f/d` all work; culling
  bounds and picks update live during the drag), double-click flies to it,
  Delete removes it (deliberate extension of web-parity D15 for the new type),
  and every move/rotate/scale persists through SAVE (manifest synced from live
  nodes). Ground-seating applies exactly once, including duplicates.
- **Texture fix:** trimesh 5.x renamed `PBRMaterial.image` → `baseColorTexture`
  (found by probing your files); float-vs-uint8 baseColorFactor now detected.
  All four samples verified with their 1024² maps — see
  `docs/captures/app_asset_selected_2026-12-04.png` (fireplace, frames, headstones).
- Boot envs for CI captures: `MINDMAP_SAO=0|1`, `MINDMAP_GIZMO=…`, `MINDMAP_GLITCH=uid`,
  `MINDMAP_LIGHTOFF=all|uid,…`, `MINDMAP_ADDGLB=a;b…`, `MINDMAP_SELECTASSET=i`.
- **Save/load stability (D21):** ground-seating now lives in a computed `seat_lift`
  instead of mutating the authored transform — repeated save→load cycles keep assets
  exactly in place (verified: 3 cycles bit-identical via `scripts/check_seat_drift.py`).
  Loading legacy preview-era saves with `"fillers": []` regenerates the skyline
  instead of showing an empty world. *One migration note:* scene files saved by the
  buggy build may carry a single baked-in extra lift — drag those assets down once
  (or re-import) and they're exact forever after.
- **Starting fresh**: the app has no auto-persistence — closing & relaunching always
  yields the clean boot scene; old scene files load only when you choose LOAD.
- **Legacy files self-heal (D23)**: scene files saved by the buggy builds had the
  ground-seating lift baked into asset positions. The loader now detects that exact
  signature (multiples of the default-scale lift) and strips it on load — assets
  land grounded, the status bar reports `auto-healed N legacy asset lift(s)`, and
  the next SAVE re-writes the file clean forever. Deliberate heights are untouched
  (signature is tight; guarded by tests).
- **Loads are GL-safe (D24)**: rebuilding GPU buffers during LOAD must happen with the
  widget context current — silently dropped GL calls used to make the whole skyline
  vanish when loading scene files (data fine, nothing drawn). Fixed with an explicit
  makeCurrent/doneCurrent discipline + deferred rebuild path; your `scene.json` now
  renders the full 1500-tower skyline, grounded parlour asset, links and topics.
- **D25 (parity constraint lifted + shell UX, 2026-12-04):** the webApp 1:1 contract is
  retired as a gate — `test_keymap_contract.py`/`test_scene_controls_contract.py` now pin
  app behaviour/regression values instead of "identical to web"; spec doc marked
  historical. Three features landed on that freedom: native **menu bar** carrying the
  former blue-FAB-rail functions (View → Camera Home / Link Helpers ✓ / Select Mode ✓ /
  Screen-Space Pan ✓ / Shadow ✓, plus File/Edit/Transform/Help and a live controls sheet),
  **middle-drag up/down panning**, and **`+`/`-` transform-gizmo scaling**. Ctrl-chords
  route to menus; bare letters stay with the keymap.
- **162 tests green**: keymap behaviour + app-added gizmo-size keys, spec numerics,
  matrix convention, tween easing, orbit clamps, **vertical/screen-space pan**,
  typeface/textgeom (cap orientation & winding), gizmo math (pick +
  axis/plane/circle/scale drag deltas + **size-factor**), filler spec + codec + slab picking +
  delete/duplicate behaviour, radial-widget **core layout/pick math** (UI retired, D26),
  corpus schema + web-shape round-trips, GLB pipeline (culler/cache/payload/manifest)
  and asset interactivity (adapter, save-sync, delete/duplicate, textures-present).

Known gaps (tracked in PLAN §7): framing-matched SSIM harness (13), packaging (14),
Draco decoding (R5/D18 — quarantines cleanly today), PBR-exact material shading
calibration (Phase 13 item, cosmetic not behavioral).

Run it:
```powershell
cd MindMapApp; .venv\Scripts\python -m mindmap.app.main                          # interactive
.venv\Scripts\python -m mindmap.app.main tests\compat\corpus\scene_boot.json     # open a web-saved scene
.venv\Scripts\python -m mindmap.app.main --assets assets                         # queue every .glb in a folder
.venv\Scripts\python -m mindmap.app.main tmp\scene200.json --perf 150            # 200-asset cull/perf gate
```

Loading a GLB into the running app (any of):
- **ADD GLB** button in the header — multi-select files; they appear at the
  insertion marker (double-click ground to move it first, like the web's Add Topic)
- **drag & drop** `.glb` files anywhere onto the window
- launch with `--assets <folder>`; or a scene.json with an `"assets"` manifest
- status bar reports `ready/pending/quarantined` per import

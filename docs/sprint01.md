# Sprint 01 — Project Distillation & Session Handoff
*(2026-12-03 → 12-04 · supersedes chat history; pair with `docs/parity-spec.md` and `PLAN.md`)*

## 1. What this is

**MindMapApp** = pure-native Python re-implementation of the user's old web app
`https://1stopai.co.nz/sandbox2` ("MindMap Example"): a 3D spatial mind-map —
topic boxes with extruded 3D labels on a neon grid plane, infinite filler
skyline, curved link arrows, Blender-style gizmo + shortcuts, SAO ambient
occlusion, radial 3D icon menu, `scene.json` persistence — PLUS a new
capability: **GLB asset scenes (200 files, frustum-culled, VRAM-budgeted)**.
Deploy targets: **Windows + Linux**.

Stack (locked, PLAN §2): **PySide6 + moderngl** (inside QOpenGLWidget), numpy,
trimesh, mapbox-earcut, Pillow, platformdirs, pytest(+qt). No browser engine
(Option B per user), no VTK. Decision log D1–D24 in PLAN §12.

Repo root: `C:\Users\User\knowledgeGrower\MindMapApp` (own git repo, `main`).
The web app is still live and is our only **oracle** — captures/corpus were
harvested from it; re-verify anything doubtful there before it disappears.

## 2. Where we stand

- **Tests: 143 passing** (`.venv\Scripts\python.exe -m pytest -q`), `--check` OK.
- **Phases done:** 0 (bridge) · 0.5 (UI shell) · 3 (world+skyline) · 4-core
  (3D beveled text) · 5 (tour/poses/glitch/lights/marker) · 6-core (gizmo +
  ray-AABB picking) · 9 (faithful SAO) · 10 (radial widget) · 11 (web-faithful
  scene.json codec) · 12 (GLB pipeline @200 nodes: 41 drawn/159 culled, ~16.3 ms
  paint, sha1 dedupe, 21.9 MB resident @4 GB cap).
- **Remaining:** Phase 13 (framing-matched golden SSIM harness + material/text
  calibration), Phase 14 (PyInstaller Win+Linux packaging), R1 **Linux has never
  been run** (everything so far is Windows/NVIDIA RTX 2060), R5 Draco decoding,
  R6 200-*unique*-file VRAM stress, polish items in §8 below.
- Latest commits: `0cd30c6` D24 GL-context discipline · `86849bb` D23 legacy
  auto-heal · `fff751b` D22 derived seating · `fa2aba0` D21 · `e5f9c24` D20.

## 3. Architecture map (src/mindmap/)

```
app/       main.py (CLI+env hooks) · window.py (Qt shell, drag-drop, keymap wire)
           viewport.py (THE engine integration hub: GL passes, picking, selection,
           assets, widget, popups plumbing) · keymap.py (17-binding contract) ·
           dialogs.py (AddTopic modal, ColorPanel, TextPanel) ·
           slides.py (PanelSlider: popup open/close slide queue, Qt-free)
render/    matrix.py (mathematical matrices; ALWAYS upload via mb()) ·
           camera.py (OrbitControls clone: left=pan/right=orbit/wheel=dolly,
           clamps 100-800, polar<=90) · tween.py (Exponential.InOut only) ·
           typeface.py + textgeom.py (helvetiker JSON -> contours -> earcut caps
           -> 4-level bevel; SIZE=100) · gizmo.py (TransformControls clone +
           TransformAdapter for asset nodes) · sao.py (faithful SAO+blur port) ·
           sceneops.py (PoseHistory, tour_step w/ §7.2 quirk, marker, filler codec)
assets/    glb.py (trimesh payload, sha dedupe, quarantine kinds) ·
           culler.py (Gribb-Hartmann planes + vectorized AABB) ·
           gpu_cache.py (budget/LRU/cooldown, GL-free via injected alloc/free) ·
           manifest.py (layout/normalize)
io/        scene_json.py (web-shape codec — key order, isEuler Euler, inverted
           light.enabled semantics mirrored RAW, additive "assets" key) ·
           also the topic colour model: component_colors / set_component_color /
           as_rgb01 over the three *HexColorOverride rows (spec §3.5)
data/      bundled web assets (helvetiker json, grid.jpg, icons + _alpha PNGs)
docs/      parity-spec.md (IMMUTABLE contract) · captures/ (14 web goldens +
           app_* milestones + manifest.json) · sprint01.md (this file)
tests/     unit/ (contracts+math) · compat/ (corpus schema + round-trips) ·
           assets/ (samples pipeline + interactivity) — corpus = 3 real web saves
scripts/   repro_user_flow.py · check_seat_drift.py · diag_standalone.py (Qt-free
           render test) · diag_filler_load.py · make_scene200.py · check_tex.py ·
           compare_ssim.py (diagnostic SSIM)
```

## 4. House rules (violating these caused every post-Phase-9 bug)

1. **No GL calls outside `initializeGL`/`paintGL` or an explicit
   `makeCurrent()/doneCurrent()` block** (D24 — silent no-op on Windows;
   `QOpenGLWidget`'s internal FBO is ALSO not reliably readable in-paint:
   we render to our own RT FBO, blit to present, screenshot reads the RT — D11).
   Enforced in code since D29: `Viewport._gl_current` is True only inside those
   callbacks, and `_rebuild_dynamic` / `_rebuild_filler_gpu` / `_text_gc_drain`
   DEFER (dirty-flag + `update()`) when it is False — calling them from a
   button/key handler released stale handles and killed unrelated objects
   (the SAO quad: shadows off forever, `scripts/check_sao_mask.py`).
2. **Matrices**: numpy = mathematical (clip = M @ p). GLSL upload ONLY via
   `mb(M)` (= M.T bytes). Attributes need `M.T.reshape(16)`. moderngl 5.13 has
   NO sane mat4-attribute divisor grammar — that's why fillers use baked
   merged buffers (D16) and assets use per-node uniform `u_model`.
3. **Ground-seating of assets is DERIVED** from payload `seat_min_y` × current
   scale at every use — never stored/mutated (D22; D20's `seat=False` and
   D21's `seat_lift` snapshot were both wrong).
4. **Scene files**: transforms stay authored; manifest synced from live nodes on
   save (positions user moved persist); legacy files with baked lift are
   auto-healed on load (D23: signature = k × seat@scale100, k 1..4).
5. **Web quirks are reproduced verbatim** unless consciously changed in the
   decision log (e.g. Delete/`d` touch only filler cubes + assets — topics are
   undeletable in the web; §7.2 PageUp double-advance kept; empty fillers in a
   loaded file regenerate the skyline).
6. `docs/parity-spec.md` is the contract — don't edit it except by re-running
   recovery; corrections go to PLAN decisions.
7. In this shell harness: avoid PowerShell here-strings and complex `-c` quote
   nesting (scanner/parse failures); write a temp script file instead.

## 5. Run / verify commands

```powershell
cd C:\Users\User\knowledgeGrower\MindMapApp
.venv\Scripts\python -m mindmap.app.main                      # interactive
.venv\Scripts\python -m mindmap.app.main scene.json           # open file
.venv\Scripts\python -m mindmap.app.main --assets assets      # queue folder
.venv\Scripts\python -m mindmap.app.main tmp/scene200.json --perf 150   # cull gate
.venv\Scripts\python -m mindmap.app.main --screenshot out.png [file]    # CI grab
.venv\Scripts\python -m mindmap.app.main --check
.venv\Scripts\python.exe -m pytest -q                          # 143 tests
```

Env hooks for deterministic captures: `MINDMAP_SAO=0|1`,
`MINDMAP_GIZMO=translate|rotate|scale`, `MINDMAP_GLITCH=<uid>`,
`MINDMAP_LIGHTOFF=all|uid,..`, `MINDMAP_WIDGET=1`, `MINDMAP_ADDGLB=a.glb;b.glb`,
`MINDMAP_SELECTASSET=i`.

In-app: header SHADOW TOGGLE(SAO) / ADD TOPIC / **ADD GLB**(+drag-drop anywhere,
lands at insertion marker) / SAVE / LOAD · FABs home|link-helpers|select-mode|
screen-pan · keys `w e r q d Delete s f l c t m PageUp PageDown [ ] Ctrl+Enter` ·
double-click ground moves insertion marker; double-click object flies to it.

## 6. Data contract snapshots

- scene.json: `fillers, topics, camera, target` (+ additive `assets`) — key
  order and `isEuler/_x/_y/_z/_order` shapes enforced by `tests/compat/test_roundtrip.py`.
- assets entry: `{file, name, transform:{position,rotation,scale[3]}, visible, cullable}`.
- Sample corpus assets: 4 ComfyUI GLBs, single-mesh ~150k tris, **1024²
  baseColorTexture via trimesh 5.x `PBRMaterial.baseColorTexture`** (NOT
  `.image` — trimesh 4 alias), factors float 0..1 vs uint8 both handled.
- `docs/captures/manifest.json` maps every golden + app milestone capture.

## 7. User-reported bugs this sprint (story compression — for pattern memory)

1. "Light toggle does nothing" → decay:0 attenuation semantics ignored → 2/255
   delta (D14, k recalibrated 0.08).
2. "Assets not selectable / no textures" → Phase-12 scope gap (D20 interactivity:
   adapter, delete/dup, save-sync) + trimesh 5.x property rename (probe-driven).
3. "Skyline gone + asset floating after save→load" (twice) → seating baked into
   transform (D21 partial) → stale seat snapshot vs scaling (D22 derived seat;
   repro_user_flow.py now guards it) → legacy files auto-healed (D23).
4. "Loaded smaller cubes transparent" → GL context not current during load
   rebuild = silently dropped buffers (D24 makeCurrent discipline).
5. "Colors of light/text/box don't map to the components + Apply leaves the
   popup open" (D28) → two single-slot shortcuts: `ColorPanel.current` shared by
   three rows (last pick won, box colour shown everywhere), and one `_anim_target`
   shared by both panels (`_close_popups()` slides color *then* text, so the first
   slide was overwritten).
6. "After loading a scene the shadow is off and won't come back" (D29) → the
   color popup's Apply ran `_rebuild_dynamic()` from a button handler: context
   existed but was **not current**, so the stale-handle releases deleted an
   unrelated VAO (the post-chain quad). Guarded by `Viewport._gl_current`.
Pattern: **data correct + GPU records exist + nothing drawn ⇒ check context
currency, then draw-state, then geometry.** And: **one field cannot hold N
peers' state** — a UI with three rows or two panels needs three/two slots.

## 8. Sprint 02 backlog (prioritized)

1. **Linux validation (R1)** — venv, pytest, app run + `--screenshot`,
   SAO/gizmo/asset captures on a Linux box; Wayland/xcb note in README §11;
   fix whatever moderngl/Qt6 differences surface. *Nothing Linux-verified yet.*
2. **Phase 13 golden harness** — framing-matched capture (hide FAB rail/header,
   exact web canvas size/aspect), SSIM gates vs `docs/captures/*` (home, focus,
   gizmo modes, SAO on/off pair, light on/off pair), per-glyph text diff, PBR-ish
   material calibration pass (asset brightness, ground grid color vs goldens).
3. **Phase 14 packaging** — PyInstaller specs both OSes, bundled data files,
   clean-machine smoke, optional installer/AppImage; `--check` as post-install hook.
4. R6: 200-*unique*-GLB stress (real dedupe-busting + VRAM eviction/cooldown,
   async loader pool via QThreadPool if pump stalls).
5. R5/D18: real Draco decode path (`.[draco]` extra) + synthetic draco fixture.
6. Polish: widget fan-order confirmation if web source resurfaces (D17); gizmo
   circle thickness (currently 1px lines vs web ribbons); "m" glitch text-space
   quirk; docs/shortcuts.md (D8); ADD GLB remember last dir (done) + scale pref.

## 9. New-session onboarding (first 30 minutes)

```powershell
cd C:\Users\User\knowledgeGrower\MindMapApp
git log --oneline -8; .venv\Scripts\python.exe -m pytest -q   # expect green
# read: docs/sprint01.md (here) -> PLAN.md §7 table + §12 decisions + §15 remaining
#       docs/parity-spec.md on demand (the contract)
```
Then pick §8 item 1 or 2. Do NOT re-derive spec values from memory — the spec
file and tests/ are authoritative. Re-run `scripts/repro_user_flow.py` before/after
anything touching seating/loads.

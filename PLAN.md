# MindMapApp — Detailed Build Plan

**Stack decision: Option B — pure-native Python 3D application. No embedded browser engine.**

- Contract history: every behavioral/visual requirement was defined by [`docs/parity-spec.md`](docs/parity-spec.md), recovered verbatim from the deployed web app (`1stopai.co.nz/sandbox2`, "MindMap Example"). **Since 2026-12-04 (D25) the web-parity constraint is lifted: the spec is a historical reference, and the app may diverge from the web UI/UX deliberately.** File-format compatibility with web `scene.json` (§5) is *kept* — it is a feature, not a constraint. Deviations are logged in §12 (Decision Log).
- Target platforms: Windows 10/11 and modern Linux (glibc ≥ 2.31, OpenGL ≥ 3.3). Desktop-only.
- New capability beyond the web app: **GLB asset scenes — 200 high-resolution `.glb` files per scene, visibility toggled per-frame by camera-frustum culling.** (spec §1 is silent on it; requirements in subsystem §6.13 and Phase 12.)

## 0. STATUS — Sprint 01 complete (2026-12-04) → full handoff in `docs/sprint01.md`

**DONE (Windows-tested, 162 app tests green; 168 with the root gates):** Phases 0, 0.5 (UI shell), 3, 4-core,
5, 6-core, 9, 10, 11, 12 — the app boots native with 3D text, skyline, SAO,
every web shortcut incl. quirks, gizmo, radial widget, web-faithful scene.json
both directions, ADD GLB / drag-drop imports, and the 200-asset frustum-cull
perf gate (~16 ms paint, 41 drawn / 159 culled, sha1 dedupe, VRAM cache).

**LEFT TO DO → §15 (Sprint 02 backlog, prioritized):** ① Linux validation (R1 —
nothing Linux-tested yet), ② Phase 13 framing-matched golden SSIM harness +
material/text calibration, ③ Phase 14 PyInstaller packaging, ④ R6 200-unique-
file stress, ⑤ R5 Draco decode path, ⑥ polish (D17 fan order, gizmo ribbon
width, docs/shortcuts.md).

**House rules that the sprint's bugs taught (enforce always):** no GL calls
outside init/paint/makeCurrent (D24) · matrices uploaded only via `mb()` ·
asset ground-seating derived from current scale, never stored (D22) · web
quirks reproduced verbatim unless consciously changed in §12.

---

## 1. Goals

| # | Goal | Measure |
|---|---|---|
| G1 | Functional parity with the web mind-map app — **constraint lifted 2026-12-04 (D25)**, kept as baseline | All keyboard/mouse bindings and UI surfaces (spec §3–§4) still work; the app now adds beyond the web (menu bar, middle-drag vertical pan, gizmo-size keys) without a parity gate |
| G2 | Visual parity of the boot scene & saved scenes | SSIM ≥ 0.97 at fixed camera poses vs. web captures (tolerance rationale §13-R6) |
| G3 | File compatibility | Python app loads any `scene.json` saved by the web app and vice-versa, byte-equivalent semantics (spec §5) |
| G4 | 200-GLB scenes at 60 fps with frustum toggling | Perf budget §9 met on a mid-range GPU (GTX 1660 / RX 6500 XT class) |
| G5 | Deployable Python app on both OSes | PyInstaller onefile `.exe` + Linux onefile/`.deb`, launched from console, no install-time network |
| G6 | Pure Python — no Chromium/WebView, no Blender, no VTK | Import graph contains only: PySide6, moderngl, numpy, Pillow, trimesh, pygltflib, mapbox_earcut, Draco lib |

## 2. Tech stack (final)

| Concern | Choice | Why / notes |
|---|---|---|
| App shell & UI | **PySide6** (Qt 6.6+) | Native windows on Win+Linux, LGPL dynamic-linking friendly for packaging; header/FABs/modals/popups become real Qt widgets (spec §3) |
| 3D viewport | **moderngl** inside a `QOpenGLWidget` (core profile ≥ 3.3) | Thin, explicit GL — full ownership of draw calls (required for §6.13 culling/eviction). Bridge pattern verified in the Phase-0 spike; fallback = `moderngl-window` Qt integration or `QOffscreenSurface` for headless |
| Math | **numpy** + small hand-rolled mat4/quat/frustum helpers | Determinism + speed; culling tests vectorized |
| GLB loading | **pygltflib** (spec-complete parse) + **trimesh** (scene assembly), **fast-draco** for compressed meshes | Coverage decision from §"requirement 1" analysis: full glTF 2.0 incl. Draco; per-file quarantine on failure |
| 3D text | **Port of three.js ExtrudeGeometry algorithm** over the original `helvetiker_bold.typeface.json` + `mapbox_earcut` triangulation | Same source font data + same algorithm = the only path to geometric parity of bevel-text (spec §2 "Topic text"); no freetype/TTF involved |
| Tweening | ~120-line internal module | Only easing used app-wide is **Exponential.InOut** (spec §2/§4.2); no external dep |
| Post-FX | Port of three.js **SAOShader** GLSL (MIT) to moderngl FBO chain | Exact numeric params (spec §2 "Post chain"); RenderPass→SAO→Output |
| Materials | Direct-light Cook–Torrance (GGX) `MeshStandardMaterial` subset | 4 scene lights + per-topic lights (spec §2); empirical tuning vs golden images (§13-R4) |
| Settings/state | `platformdirs` + JSON | Cross-OS config paths; window geometry, recent scenes, culling/VRAM settings |
| Packaging | **PyInstaller** (both OSes); Inno Setup (optional Win installer); `.deb` via pyinstaller + fpm or AppImage (optional Linux) | Onefile targets G5; Nuitka kept as later optimization only |
| Testing | pytest + pytest-qt; golden-image harness with `moderngl` standalone/EGL context | CI can run headless (llvmpipe on Linux for smoke; full SSIM gates run on real GPU machines) |

Licensing summary (§13 also): three.js (MIT, shader/geometry algorithm port), helvetiker typeface (Apache-2.0), `grid.jpg` + icon PNGs + example scenes (user-owned assets, copied into repo), PySide6 (LGPL), moderngl/trimesh/pygltflib/mapbox_earcut/fast-draco (MIT).

## 3. Architecture

```
┌───────────────────────────────────────────────────────────────┐
│  app/  PySide6 shell                                          │
│   ├─ MainWindow: header bar, FAB rail, modals, popups (§6.12) │
│   ├─ Viewport widget (QOpenGLWidget → GLContext)              │
│   └─ Input routing: keymap registry, pointer events           │
├───────────────────────────────────────────────────────────────┤
│  domain/  Mind-map model (pure Python, no GL)                 │
│   ├─ Topic · TopicLink · FillerCluster · AxisMarker           │
│   ├─ SelectionModel (single / multi nodesSelected)            │
│   ├─ PoseHistory (cameraPoses + [ ] index)                    │
│   └─ SceneModel  ←→  scene.json  (io/)                        │
├───────────────────────────────────────────────────────────────┤
│  render/  Engine                                              │
│   ├─ camera: PerspectiveCam + OrbitControls clone + tweens    │
│   ├─ materials: StandardMat · BasicMat · AnimatedSDF · fog    │
│   ├─ postchain: FBO → SAOPass → Output                        │
│   ├─ gizmo: Transform clone · boxhelper · radial widget       │
│   ├─ picking: raycaster (AABB→triangle)                       │
│   └─ text: typeface parser · extruder · beveler               │
├──────────────────────────────────────────────────────────────┤
│  assets/  GLB subsystem (§6.13)                               │
│   ├─ LoaderPool (async, trimesh/pygltflib + draco)            │
│   ├─ GpuCache (LRU, VRAM cap, eviction on cull)               │
│   ├─ Culler (frustum planes × world AABB)                     │
│   └─ InstanceGroup (shared VAO + per-node matrices)           │
├──────────────────────────────────────────────────────────────┤
│  io/  persistence · migration · quarantine logs               │
└───────────────────────────────────────────────────────────────┘
```

Rules:
- `domain/` is GL-free and Qt-free → unit-testable everywhere.
- `render/` never mutates domain state directly; it reflects it each frame (single source of truth = domain model). This makes the web app's "mesh is the data" quirks (spec §7) explicit instead of implicit.
- The per-frame light-flash trick (spec §7.3) is reproduced in the render loop as `topic_light.visible = rendered_last_frame and not override`.

## 4. Repository layout

```
MindMapApp/
├── PLAN.md                     # this file
├── README.md
├── pyproject.toml              # deps, entry point mindmapapp=src
├── docs/
│   ├── parity-spec.md          # recovered contract (do not edit; re-copy if re-analyzed)
│   └── captures/               # golden reference PNGs from the web app (Phase 13)
├── src/mindmap/
│   ├── app/  main.py, window.py, viewport.py, keymap.py, popups.py, fabrail.py, modals.py, settings.py
│   ├── domain/  scene.py, topic.py, link.py, filler.py, selection.py, poses.py, placement.py
│   ├── render/  context.py, camera.py, controls.py, tween.py, shaders/, materials.py,
│   │            post_sao.py, gizmo.py, boxhelper.py, radial_widget.py, raycast.py,
│   │            textgeom.py, typeface.py, world.py (floor/fog/lights/fillers)
│   ├── assets/  loader_pool.py, glb.py, gpu_cache.py, culler.py, instancing.py, manifest.py
│   ├── io/  scene_json.py, compat.py (vectors for spec §5), quarantine.py
│   └── data/  helvetiker_bold.typeface.json, grid.jpg, icons/*.png  (bundled assets)
├── tests/  unit/, render/, golden/, compat/   # see §10
└── packaging/  mindmapapp.spec, win.iss.in, linux/ (deb/appimage recipes)
```

## 5. Persistence & data model

- `io/scene_json.py` implements spec §5 exactly:
  - Read: tolerant of web-produced field quirks (`rotation._x/_y/_z` Euler triples, `enabled` = *!overrideTurnOff*, links on start-topic only, `helperPosition`, `uid` = old three uuid strings — treated as opaque keys, uuid5 fallback for app-created topics).
  - Write: same field names/order/format (`indent=4`), so a web→py→web round trip re-loads unchanged in the browser. G3 test suite drives this (§10, compat tests).
- New scene sections are **additive-only** top-level keys (`"assets"`, `"app"`) so old browsers ignore them:
```jsonc
"assets": [{ "file": "models/lantern.glb", "name": "…",
             "transform": {"position":[…], "rotation":[…], "scale":[…]},
             "visible": true, "cullable": true }]
```
- Settings (`platformdirs`): VRAM cap (default 4 GB), culling on/off, LOD pre-decimation on/off, auto-open last scene.

## 6. Subsystem plans

### 6.1 GL context & viewport
`QOpenGLWidget` (core 3.3, vsync on) → `moderngl.Context` created with Qt loader while context current; `resizeGL` drives camera aspect with the `−62 px` header offset convention (spec §2 canvas row). Fallback path: `moderngl_window.internals` Qt backend if the direct bridge fights us. Headless: EGL/OSMesa (Linux CI) + WGL (Windows CI) standalone contexts for golden tests.

### 6.2 Orbit-controls clone (spec §4.2)
Exact mapping LEFT=PAN / MIDDLE=DOLLY / RIGHT=ROTATE / WHEEL=zoom; damping 0.05 frame-rate-independent exponential decay; spherical clamp `maxPolar=90°`, radii 100–800; `screenSpacePanning` toggle drives pan basis; disabled externally while gizmo drags. Unit tests: pure-math controller fed synthetic pointer deltas.

### 6.3 Tweens (spec §2 fly offsets)
Global tween scheduler; `Vector3.to()` equivalent API; Exponential.InOut only; used by camToHome, fly-to, widget open/close, pose tours, drag-follow updates.

### 6.4 Materials & lights
GGX direct lighting w/ roughness/metalness matching spec values (fillers/ground 0.4/0.1); fog `exp² 0.002 × black` applied in fragment; color values >1 **not clamped** (spec §2 fillers row); 4-light rig exact (spec table rows Light A–D). Per-topic point lights: intensity 10, distance 200, decay 0 at (0,+130,−50) (spec §2).

### 6.5 World: floor, fillers, axis marker
Floor: 1e5-scaled quad, mirrored-repeat 2048×8192 grid.jpg, max anisotropy; raycast plane at y≈0.5 for Ground picking & placement. Fillers: 3×500 `instanced` draws (spec §2 positions/seed persisted via scene.json, boot seed regenerated to match §6 example behavior — new random per fresh boot is *also* what the web app does; saves make it deterministic). AxisMarker (HELPER_axis) 80-unit XYZ, moves on ground dblclick (spec §3/§4.1).

### 6.6 3D text (hardest parity item)
`typeface.py` parses helvetiker JSON glyph outlines (moveTo/lineTo/quadratic/bezier) → contours; curve subdivision @12; `textgeom.py` re-implements ExtrudeGeometry: triangulate faces via mapbox_earcut with hole even-odd rule; bevel = contour offset by bevelSize 5 with thickness 2 and 3 segments (three defaults), steps 1; centering, `rotateY(π)`, scale 0.1, position/attachment per spec §7.9. Multi-line `\n` message → stacked lines (as original renders "Topic 1\nGreat Stuff"). Golden-diffed per glyph (§13-R3 tolerance).

### 6.7 Picking
NDC via viewport rect (not window) → unproject → ray; per-node AABB → Möller–Trumbore on domain geometry caches; hit priority = web's painter list order (`scene.children` order reproduced via deterministic node layering). BTN_/HELPER_ dispatch table replicates spec §4.1 mouse-up semantics (arrow clicks are no-ops — quirk reproduced).

### 6.8 Transform gizmo clone
Translate: 3 axis arrows + 3 plane squares + center; Rotate: 3 torus circles + trackball fallback; Scale: 3 arms + 3 face cubes + uniform center. Modes via `w/e/r`, space local/world via `q` (spec §4). Drag pipeline: ray-plane constraint solve → mutate domain transform → orbit lock → **link-follow attach/detach + curve rebuild** (spec §4.1 final row) — reproduced by parenting the link end-node transforms under the dragged topic during drag, decomposing world matrices on release.

### 6.9 Post chain — SAO (spec §2, §3.1)
RenderPass-equivalent into (color, depth-texture) FBO → ported SAOShader (samples 2? defaults + app-set params verbatim: 0.009 / −0.122 / 3.78 / 8 / 12.87) → Output. "SHADOW TOGGLE" enables/disables pass 1 only (and we reproduce the web quirk that real shadow maps are never active — spec §7.11).

### 6.10 Selection overlay & radial widget
Yellow BoxHelper line cube; half-disc splash (CircleGeometry(50,25,0,π) ≡ 25-seg half disc, black 0.95 alpha, camera-facing, scale-x 0.8 tween); 6 arc buttons (r=30 @45°, center (0,9,0), depth-test-off second pass); icons from bundled PNGs w/ alpha; settings/light/color buttons functional, typography/dimensions/back remain **console-log-equivalent no-ops** (parity; flagged in decision log).

> **RETIRED 2026-12-04 (D26):** the radial-menu UI component (`app/viewport_widget.py`, its billboard/splash GL programs/buffers, icon texture loading, paint pass, click interception and the `MINDMAP_WIDGET` boot hook) has been **removed** — the user plans a different interaction for it. The Qt-free layout/pick utilities (`render/widget.py`), the §3.6 constants in `spec_constants.TOPIC`, the bundled icons and their core unit tests are **kept** for that replacement. Selection overlay (wireframe + gear-free picking) and all popup actions remain reachable via keys and the menu bar.

### 6.11 Input layer
`keymap.py` = data-driven registry of the 17 bindings (spec §4) with the `showText` suppression guard and `!control.enabled` guards per action; `d`'s "selected must not be text mesh" rule; `l` arity rule (1 vs 2 nodes). All actions are domain methods → shortcuts and menus converge on the same code path (cleaner than the web original, same observable behavior). *(D26: radial-widget BTN clicks no longer converge — the UI is retired; the keymap table also carries the app-added `+/-` gizmo-size rows.)*

### 6.12 Qt UI shell
Header toolbar: SHADOW TOGGLE / ADD TOPIC / SAVE / LOAD (spec §3.1) incl. modal fields and the *unused intensity slider* reproduced (§12-D5). FAB rail: 4 buttons with the two greyed-state bindings (select-mode-off grey; screen-space-pan-on grey) — *(transferred into the native menu bar's View menu, D25; rail deleted)*. Text popup: sliding frameless panel, 300 px, responsive font sizes 18/22/26, Ctrl+Enter commit semantics incl. "delete-then-create" quirk (spec §7.8). Color popup: three swatch rows + **hue/sat-value popover with presets** — a faithful mini color picker is ~300 lines of QWidget painting; ngx-color's exact layout is a UI approximation, behavior (live change / apply overrides / cancel restore) is exact (spec §3.5).

### 6.13 GLB asset subsystem (new capability)
- **Load**: `loader_pool.py` QThreadPool workers → pygltflib parse → draco decode if KHR_draco_mesh_compression → trimesh assembly → numpy arrays; per-file quarantine log; `max_files=200`, dedupe identical file hashes → shared geometry records.
- **GPU residency**: `gpu_cache.py` LRU under configurable VRAM cap; visible-first upload order; evict→disk/RAM-cache on long-hidden (hysteresis: evict after N frames hidden + timer).
- **Culling**: `culler.py` Gribb–Hartmann plane extraction per frame; vectorized AABB×6-plane test over all 200 nodes (< 1 ms); `visible=false` manifest flag OR culled → node skipped entirely (no draw, no texture bind).
- **Instancing**: `instancegroup` merges same-geometry assets; culling is per-instance AABB with packed-matrix rebuild.
- **Optional LOD**: pre-pass decimation (`trimesh.simplify_quadric_decimation`) generating low-res buffers for far-band nodes; off by default; on when scene triangle budget > 15 M.
- **Interaction**: asset nodes are pickable meshes participating in the same raycast/pick dispatch as topics (so future features hang naturally); gizmo attach works on them too.

## 7. Milestones

| Phase | Scope (subsystems) | Est. | Key deliverable | Acceptance gate |
|---|---|---|---|---|
| 0 ✅ | Spike + skeleton: repo, pyproject, Qt+moderngl bridge both OSes, CI smoke — DONE Win side (RT-FBO render + present-blit + tex-read; matrix convention locked by tests/unit/test_matrix.py) | 1 wk | Scene renders offscreen & on-screen identically; --screenshot CI mode | Spike doc + green CI |
| 0.5 ✅ | (early pull-in) UI shell: header/FABs/modals/popups/keymap wiring | — | Interactive app booting to preview scene | smoke.png verified || 1 | render core: nodes/transforms, perspective cam, frustum planes, textures, instanced draw, GLB hello (trimesh box) | 1 wk | First GGX-lit GLB render | Unit tests: math/culling vectors |
| 2 | controls + tweens (6.2, 6.3) | 0.5 wk | Damped pan/orbit/dolly at spec constants; camToHome | Feels-identical check vs web; unit tests |
| 3 ✅ | world: floor, fog, lights, fillers (6.4, 6.5) | 1 wk | Skyline of 3×500 spec-exact boxes (unclamped colors, ranges verified) rendered from baked world-space buffers, 1 draw/cluster; fillers persisted in save & restored from web corpus — boot scene capture now shows the saved 1500-cube layout | SSIM 0.463 diagnostic vs 01_home (framing + material-model gap → Phase 13) |
| 4 ✅-core | text pipeline (6.6) | 1.5 wk | Extruded beveled 3D labels on all topics (`render/typeface.py` + `textgeom.py`; earcut caps, forced cap windings, multi-line) | Per-glyph diff vs web deferred to Phase 13 SSIM |
| 5 ✅ | topics/links/filler-domains + animated shader (6.10 domain part, spec §2 topic rows) | 1 wk | PageUp/PageDown tour (with §7.2 quirk), `[`/`]` pose history (D4-complete), `m` glitch shader verbatim, per-topic point lights in lambert, insertion-marker dblclick + placement quirk | Tour/pose/marker logic unit-tested (13 in test_sceneops_sao) |
| 6 ✅-core | picking + gizmo clone (6.7, 6.8) | 1 wk | w/e/r/q/d live: real ray-AABB topic picking, translate/rotate/scale gizmo with analytic handle picking + constrained drag, live link rebuild on drag | Interaction script test (unit-tested math; web's attach/detach quirk superseded by model-driven links) |
| 7 | input layer full (6.11) | 0.5 wk | All 17 bindings incl. suppression guards | keymap spec table test |
| 8 | Qt UI shell + popups + placement (6.12, axis-marker flow) | 1 wk | Header/FABs/modals/popups parity incl. quirks | Manual QA sheet §14 |
| 9 ✅ | SAO postchain (6.9) | 1 wk | Faithful SAOShader+DepthLimitedBlur port, RT depth-texture feed (D13), SHADOW TOGGLE live; on/off measured: −6.5% mean luminance, localized darkening up to −132/chan on ~4.8% of px | Golden AO-pair diff vs web in Phase 13 |
| 10 ✅ → retired | floating radial 3D widget (6.10) | 1 wk | ~~Billboard half-disc splash (r50/25seg/α.95) + arc-fanned textured icon buttons (settings ⚙ toggles menu with 350 ms fade tween, 💡 live light-toggle w/ dark-grey state tint, 🎨 opens color popup, typography/dimensions/back = parity stubs reporting console-only), BTN picking before scene selection, light button hidden for non-topic selections. Layout order of the fan is an inference (D17 — web ships no opened-menu capture); constants exact.~~ **UI retired by D26 — `render.widget` helpers + tests kept for the user's replacement.** | core widget tests green; `MINDMAP_WIDGET=1` hook removed |
| 11 ✅ | persistence compat (spec §5) | 1 wk | io/scene_json.py codec: key ORDER, Vector3/Euler shapes, links-on-start-topic, helperPosition, override precedence, raw-mirrored inverted `light.enabled`, spawn-vs-current pos, camera pitch/yaw euler, uuid4 ids, additive `assets` key; SAVE writes web-loadable files | 15 roundtrip/shape tests over the 3-file corpus |
| 12 ✅ | GLB subsystem (6.13) | 1.5 wk | 200-node scene @ ~16.3 ms paint: sha1 dedupe (4 uploads), Gribb–Hartmann frustum cull (41 drawn/159 culled per frame), 4 GB LRU GPU cache w/ cooldown + CPU-retained re-upload, textured lambert (mipmaps, ground-seating), quarantine {not-found, parse, draco-required}, headless pump, `--assets DIR` / `--perf N` CLI | perf/dedup/cache/culler/payload tests green |
| 13 | golden/QA hardening (spec §9 checklist) | 1 wk | Capture set + SSIM CI job | All §14 items green on Win+Linux |
| 14 | packaging & docs (PyInstaller win/linux, README, shortcuts help text file) | 1 wk | Installable artifacts G5 | Clean-machine install test |
| | **Total** | **≈ 15 wks** | | |

## 8. Definition of Done (parity checklist — mirrors spec §9)

- [ ] Boot scene at home pose SSIM ≥ 0.97 vs web capture
- [ ] All 17 keyboard actions from spec §4, from fresh start, with popup-suppression rules
- [ ] Mouse map spec §4.1 & §4.2 (incl. left=pan/right=orbit swap — the most-visible non-default)
- [ ] Fly/focus/tour tweens: durations 1000/1500 ms, Exponential.InOut, settle `target+(0,100,−200)`
- [ ] ADD TOPIC modal flow (fields + unused intensity quirk) & axis-helper placement quirk
- [ ] `l` link-creation on 2 shift-clicked topics; link curves live-update during drags
- [ ] Color popup apply/cancel override semantics; `m` animated shader; per-topic light `l`/BTN
- [ ] Save↔Load: py→web→py byte round trips on 3 real web-saved scenes
- [ ] Shadow Toggle = SAO on/off with exact params; no true shadow maps
- [ ] Quirks reproduced or consciously fixed **only** per §12 log
- [ ] 200-GLB scene: 60 fps pan, culled nodes cost zero draw calls, VRAM under cap
- [ ] PyInstaller onefile runs on clean Win 10 + Ubuntu 22.04 machine, offline

## 9. Performance budgets

| Metric | Budget | Enforcement |
|---|---|---|
| Frame time @1080p | ≤ 16.6 ms w/ 200 GLBs + mindmap scene | golden perf CI run on real GPU |
| Culling pass | ≤ 1 ms / 200 AABB tests | vectorized, unit-benchmarked |
| Visible triangles/frame | ≤ 20 M (mid GPU) | budget warning + auto-LOD opt-in |
| Draw calls | ≤ 300 culled scene | instancing + merges |
| VRAM | ≤ 4 GB cache cap (user-configurable) | LRU eviction stats |
| Cold load 200 GLBs | ≤ 25 s async, viewport interactive immediately | progress UI; quarantine for bad files |
| RAM | ≤ 8 GB peak @ 200 × ~500 k tris | geometry dedupe + typed arrays |

## 10. Testing strategy

1. **Unit (no GPU)**: controls math, tween easing, frustum extraction, AABB tests, raycast (Möller–Trumbore vs analytic), typeface parse → contour counts, scene.json codecs (property-based: random valid scenes round-trip), keymap registry completeness against spec §4 table (the test literally encodes the contract).
2. **Render tests (GPU)**: golden images at fixed poses — home, each example topic closeup, gizmo modes, SAO on/off, popup-open states. SSIM thresholds per capture; baseline PNGs come from the web app via the browser MCP script in `tests/golden/capture_web/`.
3. **Compat**: corpus of web-saved `scene.json` files (the original 4-topic scene + user exports) → load → save → re-load in browser (manual once, automated structurally).
4. **Interaction scripts**: offscreen "puppeteer-style" driver posting synthetic Qt events through the app (select → w → drag delta → verify domain transform + link update; t → type → Ctrl+Enter).
5. **Perf**: fixed benchmark scene committed under `tests/perf/` (synthetic GLB set generated once), CI reports fps/drawcalls/VRAM artifacts.

## 11. Packaging & deployment

- Windows: PyInstaller onefile spec (hidden-imports for moderngl, trimesh, PySide6 plugins), data-files for `src/mindmap/data/`; optional Inno Setup with per-user install; console flag switch.
- Linux: PyInstaller onedir + launch script; `.deb` via fpm (deps: libgl1, libegl1, libxkbcommon, libxcb-* set) and optional AppImage. Qt platform plugin default `xcb` (Wayland noted as caveat, §13-R8).
- `python -m mindmapapp` dev mode + `mindmapapp scene.json` CLI arg to open a scene at launch.
- No runtime network access anywhere (Firebase/Stripe/gtag from the web shell are all dropped — they were never part of the mind map app, spec §1).

## 12. Decision Log (spec §8 resolved)

| ID | Decision |
|---|---|
| D1 | **Option B** chosen — native moderngl engine, no embedded three.js, no VTK. |
| D2 | 200-GLB scenes via spec-free asset pipeline §6.13 with frustum culling + VRAM eviction (user requirement 2026-12-03). |
| D3 | Quirks spec §7.2 (PageUp double-advance), §7.5 (axis 0-coordinate), §7.6 (unused intensity), §7.8 (delete-before-create), §7.11 (no real shadow maps), stubs in radial widget: **reproduce verbatim** — parity first; fixes only behind hidden compat flags if they ever bite. |
| D4 | Quirk §7.1 (`[`/`]` crash on empty pose list): **guarded** — no-op with status-bar hint. (Crash fidelity serves nobody.) |
| D5 | Touch gestures: **dropped** (desktop target). Orbit/pan via mouse fully covers the parity behavior on desktop; deviation accepted. |
| D6 | USDZ export/import: **out of scope** (latent in web app, no UI). Revisit post-parity; `usd-core` would be the Python route. |
| D7 | Color popover UI is a faithful re-implement (hue bar + SV square + presets), not pixel-identical ngx-color DOM. Behavioral contract intact. |
| D8 | In-app shortcut help: the web app ships **none**; we keep parity (no help panel), but ship `docs/shortcuts.md` for users. |
| D9 | Python 3.11 unavailable on dev machine → venv on **3.12.10**; `requires-python >=3.12`. All wheels install clean. |
| D10 | Sample GLB corpus (`assets/*.glb`, user-provided 2026-12-03): 4 ComfyUI files, single-mesh ~150k tris, PNG texture, no extensions. Draco coverage tests still needed at Phase 12 via synthetic compressed variants (plan R5 stands). |
| D11 | **Presentation architecture:** render into our own moderngl render-target FBO, then `copy_framebuffer(qt_fbo, rt)` as present, and screenshot from the RT. QOpenGLWidget's internal FBO proved not reliably readable in-paint on the dev driver (blank grabs). Consequence: screen, `--screenshot`, and future golden-diff harness all read byte-identical content. `scripts/diag_standalone.py` remains as the Qt-free engine test harness. |
| D12 | TextGeometry `size` default is **100** in modern three (spec §2 wording said 74 from an older three doc; measured label cap-height in web captures confirms 100). Pinned by `tests/unit/test_textgeom.py::test_dimensions_sane`. Bevel is a simplified 4-level ring model (visually equivalent at 0.1 mesh scale); per-glyph geometric parity gates in Phase 13. |
| D13 | **SAO integration (Phase 9):** faithful port of three SAOShader + DepthLimitedBlurShader math (7×4 spiral, rand-hash angles, gaussian r8/σ4 blur, depthCutoff 0.01·(far−near), app params verbatim) — but fed by our render-target's **depth texture** instead of RGBADepthPacking (`DEPTH_PACKING=0` branch of the original shader, which three itself uses when the ext exists), and composed by explicit multiply rather than CustomBlending. Pose history quirk extended (D4-complete): the web's index drift makes the **first** `[` crash even with poses recorded; we clamp to newest — clearly intended behavior. |
| D14 | **Topic-light attenuation (user-reported "toggle does nothing"):** the web uses `decay: 0, distance: 200`, which in three means essentially **no falloff inside the cutoff** (constant intensity). Our first attempt squared a linear ramp with k=0.02 → peak contribution ~2/255 = invisible. Now: near-constant within the 200-unit radius with a 20-unit soft fade edge. k recalibrated 0.15 → **0.08** after Phase 3 fillers exposed over-tinting of neighbouring towers. Verified on web-corpus scene: light-on vs all-off mean luminance 13.9 → 11.8, 9.9% of px respond, peak Δ130. |
| D15 | **Delete/'d' parity correction (found implementing fillers):** the original's `deleteSelected()`/duplicate loops ONLY over `fillers.cubesObjs` — base topics can never be deleted or duplicated by keys in the web app (topics only vanish on scene reload). Our earlier topic delete/duplicate was a deviation; corrected. §7.4 re-read: "Delete removes the selected filler cube; keyboard topic-creation first removes the selected filler, then spawns at its spot". |
| D16 | **Filler geometry strategy:** baked CPU-transformed merged buffers (one static VBO pair + one draw per cluster, re-baked on filler delete/duplicate) instead of divisor-based GL instancing — moderngl 5.13's divisor/layout grammar is fragile and version-specific (probe-verified failures); 54k verts/cluster is negligible. Revisit only if Phase 12 profiling demands it. |
| D17 | **Widget fan order = reconstruction:** the deployed app never renders an opened menu in any recoverable capture, so button ORDER on the arc (color→typography→dimensions→back→light from angle 0, 45° steps) is inferred from `mainMenuButtons` push order + arc constants; sizes/positions/behaviors/textures/stubs are exact per code. If the original source resurfaces and disagrees, this is the only line item to re-check. |
| D18 | **Draco scope (Phase 12):** sample corpus is uncompressed, so the decoder bridge is detection + clean quarantine (`draco-required` + install hint); `pip install ".[draco]"`/trimesh activates real decoding later without touching the pipeline (R5 stays open until Draco assets appear). Asset shading = lambert-family albedo path (ambient-weighted 0.7/0.18 floor + topic-light contributions + fog), tuned against the web's fog-darkened look; full PBR-identical materials are a Phase 13 calibration item, not a behavioral gap. |
| D23 | **Legacy-file auto-healing (user request 2026-12-04):** files saved by the D20-era build baked the lift into `assets[].transform.position.y` as exact multiples of (seat at authored scale 100). The loader detects that signature (k x base, k in 1..4, tight tolerance) and strips it at ready — the asset lands grounded, the LOAD status bar reports `auto-healed N legacy asset lift(s)`, and the next SAVE persists the clean position, healing the file permanently. Deliberate y values that don't match are never touched (guarded by test). |
| D24 | **GL context discipline on load (user-reported "transparent filler cubes"):** `load_state` rebuilt filler/link/text GPU objects directly — but QOpenGLWidget makes the GL context current only inside initializeGL/paintGL; GL calls outside are silently dropped on Windows, so a loaded scene had valid data and "existing" GPU records that drew nothing (skyline vanished; happened on LOAD/launch-load, never plain boot — hence the odd reproducibility). Fixed: load_state wraps all release+rebuild in makeCurrent()/doneCurrent(); a deferred `_links_dirty`/`_filler_dirty` path covers loads before the first GL init, and paint consumes `_links_dirty`. Verified against your actual `scene.json` — skyline restored both in-session and at launch. House rule now: **no GL calls outside paint/init/makeCurrent**. |
| D19 | **UI deviation — `ADD GLB` header button + drag-drop import** (user request 2026-12-04): the web header had only Shadow/Add Topic/Save/Load; assets are a new capability with no original affordance, so the shell gains one more button. Imports queue at the insertion marker (same coordinate the §7.5 quirk uses), row-placed 160 apart, ground-seated, default scale 100. Everything else stays 1:1. CI parity hook: `MINDMAP_ADDGLB=a.glb;b.glb`. Fixed alongside: `set_assets` now deep-copies node transforms, so the ground-seating lift can no longer double-apply via the manifest. |
| D20 | **Asset interactivity (user-reported 2026-12-04):** GLB assets are now first-class scene citizens — ray-AABB picking (conservative world bounds, nearest-hit shared queue with topics/fillers), transform gizmo via `TransformAdapter` (dict-view of node.transform so Gizmo math runs unmodified), Delete/`d` for assets as a *deliberate D15-extension* (topics still undeletable per web), live bounds recompute on drag (culling/pick stay correct), SAVE/manifest sync from runtime nodes (moves/rotates/scales persist), dblclick-fly and `f` work on assets. Textures fixed too: trimesh 5.x renamed `PBRMaterial.image` -> `baseColorTexture` (probe-driven), float-vs-uint8 baseColorFactor now detected; all 4 samples verified 1024² maps. CI hooks: `MINDMAP_SELECTASSET=i`. |
| D21 | **Save/load stability fixes (user-reported 2026-12-04):** (a) ground-seating no longer mutates the authored transform (superseded by D22's derived seat). (b) Loading a scene whose `fillers` are missing/empty regenerates a fresh 3×500 skyline. (c) Regression tests for both. |
| D22 | **Seating is DERIVED, never stored (user-reported repeat 2026-12-04):** D21 moved the lift to a stored `seat_lift` snapshot computed once at ready — but gizmo SCALING changes the required lift, so live view, saved file, and reload disagreed (asset sank while scaling; jumped on reload — the user's "floating" report, repro: scripts/repro_user_flow.py showed bottom -16.81 before / 0.00 after). Now `_asset_seat(node) = -seat_min_y * current_scale_y` is computed at every use (paint/bounds/pick) from cached payload bounds + live scale: grounded while scaling, and live == save == reload by construction (verified bottom 0.00 both sides; 3-cycle drift check constant). Filler regen hardened to also catch legacy files with clusters whose `cubes: []` (list truthy but empty). |
| D23 | **Legacy-file auto-healing (user request 2026-12-04):** scene files saved by the D20-era build carry the old baked lift in `assets[].transform.position.y` as exact multiples of (seat at authored scale 100). The loader detects that signature (k x base, k in 1..4, tight tolerance) and strips it at ready — the asset lands grounded and the next SAVE re-persists the clean position, healing the file permanently. Deliberate y values that don't match the signature are never touched (guarded by test). Status bar reports `auto-healed N legacy asset lift(s)` on LOAD. |
| D25 | **Parity constraint lifted + shell UX features (user request 2026-12-04):** the 1:1 webApp parity contract is no longer binding. `docs/parity-spec.md` becomes a historical record (banner added; contents unchanged); `tests/unit/test_keymap_contract.py` / `test_scene_controls_contract.py` stop asserting "identical to web" and pin app behaviour/regression values instead. On top of that freedom, three shell features land: (1) **middle-drag pans the view up/down** along world Y (`OrbitCamera.pan_vertical`, clamped −100..600; wheel dolly unchanged) and the long-dead `screen_space_panning` branch in `pan()` now actually pans the camera plane; (2) **`+`/`-` (aliases `=`/`_`) scale the transform gizmo** — `Gizmo.size_factor` (×1.25 steps, clamp 0.4..3.0, `Ctrl+0`/menu reset) which every handle geometry, tolerance and drag derives from `Gizmo.size()`; keymap gains `gizmo_grow`/`gizmo_shrink`; (3) **native Qt menu bar** (`app/menubar.py`: File / Edit / Transform / View / Help) — the four blue FAB-rail buttons (camera home, link helpers, select mode, screen-space panning) transfer to **View** as menu items/checkable actions and the rail is deleted; menus use Ctrl-chords (window's `keyPressEvent` now passes Ctrl+key through to Qt) so legacy bare letters stay owned by the keymap; Help shows a live controls sheet generated from the keymap table. |
| D26 | **Radial menu UI retired (user request 2026-12-04):** "destroy the UI component but keep the core utility functions" — the user has a different idea for that interaction. Removed: `app/viewport_widget.py` (WidgetMixin: frame/paint/tween/click), the `p_bill` program + billboard-quad/splash VBOs + icon-texture loading (`_load_icon`) in `Viewport.initializeGL`, the `_paint_widget` pass, the BTN click-priority block in `mousePressEvent`, `on_widget_action` wiring in `window.py`, and the `MINDMAP_WIDGET=1` boot hook. Kept: `render/widget.py` (fan layout, gear anchors, `billboard_basis`, `pick_button`, `splash_mesh`), `TOPIC.splash_*/button_arc_*` constants, bundled icon PNGs, and `tests/unit/test_widget.py` core tests (its 4 Viewport-UI tests deleted with the component). Behaviour gaps closed elsewhere: light toggle stays on `l`/💡-equivalent menu, color/text popups on `c`/`t` + Edit menu. |
| D27 | **Gizmo default = smallest (user request 2026-12-04):** `Gizmo.size_factor` now starts at `SIZE_DEFAULT` (= `SIZE_MIN` = 0.4), and `Ctrl+0`/menu reset returns to that default instead of ×1.0. Safe because every handle geometry, pick tolerance and drag derives from `size()` — the gizmo shrinks uniformly, visuals and hit-testing stay in sync. `+`/`-` still traverse the full 0.4..3.0 range; unit tests made factor-relative (plus a `test_default_size_is_smallest` guard). |
| D28 | **Color-popup bugs (user report 2026-12-05):** (a) *Light/Text/Box did not map to the topic components* — `ColorPanel` held one shared `current` colour, so the last swatch picked won and Apply painted that single colour over the light, the text mesh and the box, while `set_colors` showed the box colour in all three rows. Each row now owns its colour, opens the picker on its own value, and Apply writes the three independent `lightHexColorOverride / textHexColorOverride / boxHexColorOverride` values (new Qt-free `component_colors` / `set_component_color` / `as_rgb01` in `io/scene_json.py`); the paint passes read their own component colour (`_paint_topic_lights` / `_paint_topic_boxes` / `_paint_text_labels`) and picking previews live, as the web's `handleColor(hex, which)` did, with Cancel restoring the pre-popup snapshot. (b) *Apply left the popup on screen* — the slide animation kept a single shared `_anim_target`, and `_close_popups()` slides the color panel and then the text panel, so the second call clobbered the first and only the text panel moved. Sliding now lives in `app/slides.py::PanelSlider` (one queue slot per panel; panels hide once parked off-screen-left). |
| D29 | **Shadows died after `color → SAVE → LOAD` (user report 2026-12-05):** the SAO mask came back uniformly white (std 0) for every frame after the load and SHADOW TOGGLE did nothing. Cause: the color popup's Apply ran `Viewport._rebuild_dynamic()` straight from a button handler. There `self.ctx` exists but the context is **not current** (Qt only guarantees it inside GL callbacks — the D24 rule), so the `release()` calls ran against stale handles and destroyed an unrelated object: the post-chain's fullscreen-quad VAO. Every later paint cleared the mask and the quad drew nothing → shadow off, permanently. Fix: `Viewport._gl_current` (True only inside `initializeGL`/`paintGL`/an explicit `makeCurrent` block) now gates GL-object churn — `_rebuild_dynamic`, `_rebuild_filler_gpu` and the new `_text_gc_drain` DEFER through the existing `_links_dirty`/`_filler_dirty` flags plus `update()` when it is False; `set_message` queues released text buffers on `_text_gc` instead of freeing them inline; and colour-apply no longer asks for a geometry rebuild at all (colours are per-frame uniforms). Covers the same latent violation in the gizmo-drag, add/delete/duplicate, select-mode and text-commit paths. Guards: `tests/unit/test_gl_context_discipline.py`, `scripts/check_sao_mask.py` (real-frame mask stats, PASS/FAIL), `scripts/repro_shadow_sao.py` (SAO on/off screenshot pairs before/after the load). |

## 13. Risks & mitigations

| ID | Risk | Impact | Mitigation |
|---|---|---|---|
| R1 | Qt↔moderngl context bridge friction on some Linux drivers | blocker-grade | Phase 0 spike **is** the de-risker; fallbacks: moderngl-window Qt backend, WGL/EGL standalone share, or QWidget+PyOpenGL raw (engine keeps thin `GpuBackend` interface so swapping stays cheap) |
| R2 | Bevel-text geometry mismatch vs three ExtrudeGeometry | SSIM fails | Diff-driven dev loop on glyphs (Phase 4 gate per-glyph); algorithm port from three source (MIT), not re-invented |
| R3 | SAO shader port ≠ three's exact depth sampling (logarithmic depth buffer off by default though) | AO look off | tune against web captures with only the 5 documented params as degrees of freedom; depth via `texture2D` same formula |
| R4 | GGX-vs-three shading small deltas (tone mapping default NoToneMapping, LinearSRGB output) | color drift | match pipeline exactly: no tonemap, sRGB-correct framebuffer off/linear out as web does; golden-diff catch |
| R5 | Draco extension wheel gaps | load failures | fast-draco pinned; quarantine + clear error surfacing; corpus of 20 varied GLBs in CI |
| R6 | 200 high-res GLBs VRAM | stutter | budgets §9 enforced; eviction hysteresis; auto-LOD option |
| R7 | PyInstaller + moderngl/trimesh hidden imports | broken exe | packaging tested from Phase 1 (CI artifact smoke), not at the end |
| R8 | Wayland/x11/GL differences (LLVMpipe CI too slow for SSIM) | QA gaps | GPU-having CI runner tags; xcb-forced fallback; Linux matrix on Ubuntu LTS + Fedora |
| R9 | Gizmo drag-feel mismatch (TransformControls constraints math) | parity feel | reproduce constraint-by-axis math from three source (MIT); interaction test vs recorded web drag deltas (Phase 6) |
| R10 | Scale: it's an engine project — scope creep (USDZ/touch/AI features tempting) | schedule | G-list frozen at §1; anything else goes to a post-1.0 backlog file |

## 14. Immediate next steps (pre-Phase-0 checklist) — ✅ COMPLETE 2026-12-03

1. ✅ Created venv (`.venv`, **Python 3.12.10** — see D9), repo skeleton per §4, `pyproject.toml` with §2 deps, editable install, `pytest` wired.
2. ✅ Bundled owned assets (15/15 fetched & magic-verified): `src/mindmap/data/fonts/helvetiker_bold.typeface.json`, `textures/grid.jpg`, all icon PNGs (+`_alpha` variants), `icons/home.svg`. `mindmapapp --check` validates presence.
3. ✅ Captured 14 golden PNG/JPG references from the live web app → `docs/captures/` with `manifest.json` documenting pose/action/what-each-shows (incl. live-confirmation of quirks §7.8 keyboard-add-replace and color-popup-toggles-select-mode).
4. ✅ Captured 3 real `scene.json` exports → `tests/compat/corpus/`: boot, keyboard-add-EDITED (5 topics/1499 cubes), override-applied (3 links). Corpus schema tests pass.
5. ✅ Contract tests written & passing: `tests/unit/test_keymap_contract.py` (17 bindings + suppression guards), `tests/unit/test_scene_controls_contract.py` (all spec §2/§4.2 numerics). **46 passed / 0 skipped.**

### 14.1 Capture-session findings (amend spec interpretation)
- `box/text/lightHexColorOverride` are **always present** in saved `topicBox` (written by `addTopic()` from `colorList`) — compat loader must not treat them as optional-legacy.
- Link records are stored **only on the start topic**; a duplicate link between the same pair is legal and renders two overlapping curves (two arrow cones back-to-back).
- Deleting a *topic* can shrink `fillers[].cubes` (spec §7.4 mechanism confirmed in real saves).
- From home pose, Topic 3 is occluded by skyline fillers — dblclick/shift-click targeting in tests must fly via Topic 1's `PageDown` tour or orbit around (see manifest note on `08_filler_fly.png`).

---

## 15. Sprint 02 — What's Left (prioritized, with acceptance criteria)

| # | Work | Scope | Acceptance |
|---|---|---|---|
| 1 | **Linux validation (R1)** | First-ever Linux run: create venv, `pip install -e ".[test]"`, pytest, `--check`, interactive app, all env-hook captures (`MINDMAP_SAO/GIZMO/GLITCH/ADDGLB/SELECTASSET`), `--perf 150`. Fix moderngl/Qt6/GL-driver deltas (expect: WGL→GLX/EGL paths, context-current quirks, font paths case-sensitivity, xcb vs Wayland). Document distro matrix in README. | Same green suite + visually equivalent captures on Linux; known-gaps list updated |
| 2 | **Phase 13 — golden SSIM harness** | Framing-matched capture mode (exact web canvas size/aspect, rail/header hidden via flag) → SSIM gates vs `docs/captures/` goldens: home, per-topic focus, gizmo 3 modes, SAO on/off pair, light on/off pair, corpus-boot; per-glyph text diff harness for `Topic 1\nEdited Stuff` etc.; then calibrate: ground grid color/repeat look, topic emissive balance, filler tower tone, asset material (PBR-ish pass), link arrow size. CI job runs it on GPU runner tags. | PLAN §1 G2 metric: SSIM ≥ 0.97 on framing-matched frames, or consciously amended in §12 with achieved numbers |
| 3 | **Phase 14 — packaging** | PyInstaller specs (Win + Linux onedir, `--collect-all PySide6`/trimesh hooks), bundled `data/`, entry `mindmapapp`, `--check` as post-install smoke; optional Inno Setup / `.deb`/AppImage; clean-VM test. G5: double-click runnable, offline, both OSes. | Artifacts install + boot scene renders on clean machines |
| 4 | **R6 — 200-unique stress** | Generate/fetch 200 distinct high-poly GLBs (not the 4-file dedupe case): real VRAM pressure → LRU eviction/cooldown/re-upload churn under the 4 GB cap, async loader pool (QThreadPool) if the 2/frame pump shows stalls; report fps/draws/evictions vs §9 budgets. | Budget table §9 met or explicitly amended |
| 5 | **R5 / D18 — Draco** | Install `.[draco]` extra path; synthetic Draco-compressed fixture generator; decode via fast-draco/pygltflib; quarantine only if decode fails. Fixture tests. | Draco GLBs load on both OSes or quarantine reports actionable |
| 6 | **Polish** | D17 fan-order confirmation if web source resurfaces · gizmo rotate-circle ribbon thickness (1px lines now vs web) · `docs/shortcuts.md` (D8) · ADD GLB scale preference memory · asset pick tolerance for big sparse models · wheel-zoom direction sanity on trackpads | Individually trivial; batch before Phase 13 numbers |

**Start-anywhere note:** item 1 first if a Linux box is available; else item 2
(it exposes real visual gaps and gates everything later). Re-run
`scripts/repro_user_flow.py` + `scripts/check_seat_drift.py` before and after
any change touching seating/persist/loads (they are the regression tripwires
from Sprint 01's D21–D24 arc).

---

*Version 1.1 — plan authored 2026-12-03, status refreshed 2026-12-04 (Sprint 01 complete; see docs/sprint01.md).* 

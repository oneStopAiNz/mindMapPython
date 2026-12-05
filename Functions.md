# MindMapApp — Complete Functionality Report

A pure-native Python (PySide6 + moderngl) re-implementation of the 3D spatial
mind-map from `https://1stopai.co.nz/sandbox2`, extended well beyond the web
original (the parity constraint was lifted by decision **D25**, 2026-12-04).
The app renders a black "digital city" void with fog, a glowing grid floor, a
random skyline of filler cubes, and a mind-map made of **topics** (colored boxes
with extruded 3D text labels) connected by **yellow curved links with arrow
cones**, plus **GLB 3D-model assets** you can import and annotate.

Primary sources: `docs/parity-spec.md` (historical recovery record),
`src/mindmap/app/` (the interactive shell), `src/mindmap/spec_constants.py`
(all tuning values).

---

## 1. Running the application

```powershell
.venv\Scripts\python -m mindmap.app.main                          # interactive GUI (default boot map)
.venv\Scripts\python -m mindmap.app.main scene.json              # open a scene file at launch
.venv\Scripts\python -m mindmap.app.main --check                  # headless self-test (deps, bundled data, contract values)
.venv\Scripts\python -m mindmap.app.main --screenshot out.png     # capture first frames and exit (CI smoke)
.venv\Scripts\python -m mindmap.app.main --assets DIR             # queue every *.glb in DIR (grid layout)
.venv\Scripts\python -m mindmap.app.main tmp\scene200.json --perf 150   # render N frames, print perf stats, exit
```
(`src/mindmap/app/main.py`)

CI/automation boot environment variables: `MINDMAP_GIZMO=translate|rotate|scale`,
`MINDMAP_SAO=0|1`, `MINDMAP_GLITCH=<uid>`, `MINDMAP_LIGHTOFF=all|uid,uid`,
`MINDMAP_ADDGLB=a.glb;b.glb`, `MINDMAP_ASSET_LABEL=text`, `MINDMAP_SELECTASSET=i`.

When a scene file is given on the command line, the default boot map is never
built; the file streams in through a floating **progress wheel** instead, and a
failed load falls back to the default map.

---

## 2. Window & UI surfaces

(`src/mindmap/app/window.py`, `menubar.py`, `dialogs.py`, `slides.py`, `loading.py`)

- **Title bar**: "MindMap Example", default size 1280×760, dark theme (QSS).
- **Header quick-action strip** (top of window):
  | Button | What it does |
  |---|---|
  | SHADOW TOGGLE | Turns the SAO ambient-occlusion post-process on/off |
  | ADD TOPIC | Opens the Add-Topic modal |
  | ADD GLB | Multi-file picker to import GLB models |
  | SAVE | Save scene → `scene.json` file dialog |
  | LOAD | Load scene → file dialog (opens to the web corpus folder) |
  | OUTLINER | Toggles the Scene Outliner window (§2, "Scene Outliner") |
- **Native menu bar** (replaces the web app's blue floating-button rail, D25):
  - **File**: Save Scene… `Ctrl+S` · Load Scene… `Ctrl+O` · Add GLB Assets… `Ctrl+I` · Exit `Ctrl+Q`
  - **Edit**: Undo `Ctrl+Z` · Redo `Ctrl+Shift+Z` · Add Topic… `Ctrl+T` · Duplicate `Ctrl+D` · Delete · Focus Selection `Ctrl+F` · Edit Text · Topic Color · **Sub-Scene (open/create)** `Ctrl+Shift+O` (§6.10)
  - **Transform**: Translate/Rotate/Scale gizmo · Local/World space toggle · Gizmo Bigger `Ctrl++` · Gizmo Smaller `Ctrl+-` · Gizmo Size Reset `Ctrl+0`
  - **View** (checkable, kept in sync with keyboard state): Camera Home `Ctrl+H` · Show Link Helpers `Ctrl+L` · Select/Edit Mode `Ctrl+E` · Screen-Space Panning `Ctrl+Shift+S` · Shadow Toggle (SAO) `Ctrl+A` · **Scene Outliner** `Ctrl+G` (the checkmark mirrors the window state — closing it from its own title bar unticks it too)
  - **Help**: Mouse && Shortcuts… — a controls sheet **generated live from the keymap**, so it can never drift from actual bindings.
- **Status bar**: every action reports there (selections, edits, imports, undo state).
- **Sliding overlay panels** (over the viewport, slide-in animation like the web popups):
  - **ColorPanel** — Light / Text / Box rows + Apply/Cancel (§6.4).
  - **TextPanel** — label editor with transform sliders (§6.6).
- **ProgressOverlay**: floating animated wheel during scene loads, with staged
  labels ("Decoding scene data" → "Building N topics" → "Restoring skyline" →
  "Queueing N GLB assets" → "Scene built").
- **Drag & drop**: drop `.glb` files anywhere on the window to import them (§7).
- **Scene Outliner** (`app/outliner.py`) — a slim element tree of the open scene:
  - Open via the **OUTLINER** header button or **View ▸ Scene Outliner `Ctrl+G`**.
    The first open **spawns it as its own window** beside the main window's top
    right. Drag its title bar back over the main window to **dock** it into the
    right side (resizable via the splitter); drag it out again to re-float.
    While floating the frame carries minimize + maximize buttons, so the
    outliner can be **maximized into a dedicated outline screen**.
  - Groups: **TOPICS** — nested along the link direction (parent → children),
    so linked topics break down like the mind map actually is;
    **GLB ASSETS** — one row per model, with `· loading` / `· failed` /
    `· hidden` state suffixes; **SKYLINE** — the three filler clusters, and a
    cluster lists its cubes lazily when expanded (a 1500-cube skyline costs
    nothing until opened).
  - **Row naming rule:** the text assigned to the entity wins — the topic /
    asset `message` ("Characters", "Cemetery Plot"); entities with no assigned
    text fall back to *type + scene ordinal*: `Topic 3`, `Asset 2`, `Cube 117`.
  - Two-way selection: **click a row** = the same select path a 3D pick uses
    (gizmo + wireframe attach identically), **double-click / Enter** flies the
    camera to it, and any viewport selection highlights the row (a collapsed
    cluster highlights the cluster instead). The tree tracks renames, adds,
    deletes, imports, loads and undo/redo through a 300 ms scene-signature
    poll that only runs while the window is visible.
  - **Keyboard-safe focus:** clicking a row leaves focus in the tree, but the
    tree hands every keypress to the app first — the viewport shortcuts
    (`w/e/r/q/s/f/l/c/t/m/o/d`, `Delete`, `[` `]`, `PageDown`/`PageUp`) fire while
    the outliner is focused, docked **or** floating (Ctrl-chords in a floating
    window are matched against the menu bar directly, since Qt scopes
    `WindowShortcut` actions to their own window). Keys the app doesn't claim
    stay with the tree: arrows navigate, Right expands a skyline cluster,
    Enter/Space activates.

---

## 3. Object types in the scene

| Type | What it is | Pickable? | Movable? | Delete? |
|---|---|---|---|---|
| **Topic** | Colored box + extruded beveled 3D text label + optional point light | yes (ray→AABB) | gizmo w/e/r | `Delete` (also removes its links) |
| **Link** | Directed yellow CatmullRom curve (20 segments, +10 y mid-raise) with an arrow cone at the midpoint | no (arrows are decorative) | follows its topics live | indirectly — delete an end topic, or undo (§5) |
| **Filler cube** | One of the 3×500 skyline towers (20×20 footprint, height 10–90, spec colors, unclamped) | yes | gizmo | `Delete`; `d` duplicates |
| **GLB asset** | Imported 3D model (textures, mipmaps, auto ground-seating) with optional light + text label | yes (AABB) | gizmo via transform adapter | `Delete`; `d` duplicates |
| **Insertion marker** | XYZ axis helper, size 80, marks where the next topic/asset is placed | no | double-click ground to move | — |
| **Ground** | Infinite grid plane (grid.jpg, repeat 2048×8192) | yes (as "no object") | — | — |

Lighting: two directional lights (pure blue + 0x002288, intensity 3), ambient
0x555555, a grey point light at (0,200,200), plus one point light per topic
(colored, intensity 10, offset +130y −50z). Fog: exponential², black, density
0.002. Default camera: fov 60, position (0,200,−400).

---

## 4. Selection

(`viewport.py` mouse handlers, `viewport_pick.py`)

- **Left-click** (edit mode ON): raycast pick — nearest AABB hit among topics,
  filler cubes and ready assets becomes the selection; a yellow selection
  wireframe (BoxHelper-style, 0xFFFF00) is drawn and the transform gizmo
  attaches. Clicking empty ground deselects.
- **Shift + left-click**: multi-select, buffered to the **last two** picks —
  this is the ingredient for link creation (§5).
- **Double-click object**: selects it and flies the camera to its bounding-box
  top-center (1500 ms tween, pose recorded).
- **Double-click ground**: moves the insertion marker there and flies the
  camera — the next Add Topic / GLB import places at the marker.
- **Outliner rows** (§2): click = select through the same pick-apply path,
  double-click / Enter = select + fly. The highlighted row always mirrors
  the current selection.
- Selection state is captured/restored by undo/redo.

---

## 5. Creating and destroying links

(`viewport_actions.py: light_or_link()`, `delete_selected()`, `history.py`)

A **link is a directed edge** `{"a": parent, "b": child}` stored on the topic
list and rendered as a yellow curved line with an arrow cone pointing at the
child.

### Create

1. Make sure edit/select mode is on (`s`, if you turned it off).
2. **Shift+click the first topic** (this will be the link's start/parent).
3. **Shift+click the second topic** (the end/child — the arrow points here).
4. Press **`l`**.

Status bar confirms `link created <a> <-> <b>`. Rules:

- Both entries must be **topics**; picking two cubes/assets returns
  `link failed: not both topics` and nothing happens.
- Exactly one selected **topic** (or asset) instead makes `l` toggle its
  **point light** — the key is deliberately arity-based.
- The multi-select buffer holds only the last two picks, so `Shift+click A →
  Shift+click B → l` is the whole recipe; selection is cleared after linking.
- Creating a link is one **undo step** — `Ctrl+Z` removes it again.

### Destroy

There is **no direct "delete this link" UI** (link lines/arrows are not
pickable). Links disappear in exactly three ways:

1. **Delete either end topic** — select the topic and press `Delete`; every
   link whose `a` or `b` matches the removed topic's uid is pruned at the same
   time (`delete_selected()` filters `self.links`), so no dangling arrows or
   curves are left.
2. **Undo** the creation (`Ctrl+Z`) — undo snapshots include the full link list.
3. **Load a different scene**, which replaces `links` wholesale.

### Related link features

- **Show/hide arrow cones**: View → Show Link Helpers (`Ctrl+L`)
  (`toggle_link_helpers`) — hides all link helper arrows without touching the
  link data.
- **Live follow**: dragging a topic with the gizmo rebuilds its link curves
  every frame (`_rebuild_dynamic` on each drag move).
- **Graph navigation**: `PageDown`/`PageUp` tour the selected topic's linked
  neighbours (fly-to each, wrapping) — see §8.
- **Persistence**: links save **only on the start topic** as
  `{parent, child, helperPosition}` — byte-compatible with the web app's
  `scene.json` (`io/scene_json.py`).

---

## 6. Editing functionality

### 6.1 Add Topic

`ADD TOPIC` button / Edit menu / (web path) — modal with the original's exact
fields: Title, Color (default white here; web default #000000), "Add Light?"
checkbox (default on), Light Intensity slider 1–10 (**collected but unused** —
a faithfully replicated web quirk, spec §3.3). The topic spawns at
(0, 70, 0) with scale (50,100,50); x/z of 0 are replaced by the insertion
marker position (spec §7.5 quirk), so double-click ground first to aim.

### 6.2 Delete

`Delete` key / Edit menu removes the current selection — **topics, GLB assets
and filler cubes alike**. Deleting a topic prunes its links. (On the web,
topics were undeletable; this app intentionally diverges — D15→D25.)

### 6.3 Duplicate

`d` duplicates filler cubes (copy stays in the same cluster) and GLB assets
(offset +160 x, own uid, annotations copied). Topics are **not** duplicated
by `d` (original design). The gizmo moves to the copy.

### 6.4 Colors (ColorPanel, key `c`)

Sliding panel with three **independent** rows — **Light / Text / Box** — each
opening a color picker. Selecting a swatch live-previews the material in the
viewport; **Apply** writes per-component hex overrides
(`lightHexColorOverride` etc.) into the topic/asset's save data; **Cancel**
restores the exact pre-open state. Works for both topics and GLB assets.

### 6.5 Transform gizmo (keys `w` `e` `r` `q`)

- `w` translate, `e` rotate, `r` scale — enables + shows the gizmo on the
  selection; `q` flips local⇄world space.
- Constant screen-size arrows/cones/plane quads, rotation rings, scale cubes;
  hover highlight; analytic ray picking of handles; constrained drag.
- Dragging a topic live-rebuilds its link curves and arrow cones; orbit is
  suppressed while dragging; each drag gesture = exactly one undo step.
- **Size**: `+`/`=` and `-`/`_` scale the whole gizmo ×1.25 per press
  (clamped 0.4–3.0), `Ctrl+0` resets — geometry, pick tolerance and drag math
  all follow the factor.

### 6.6 Text labels (TextPanel, key `t`)

Sliding popup editing the selected topic's or asset's 3D label:

- Multi-line plain text; **Ctrl+Enter commits**, **Esc closes + reverts**.
- Transform sliders on top of the baked absolute: **font size** (50–300 % per
  sweep), **offset X/Y/Z**, **rotation X/Y/Z (deg)** — each shows the
  resulting absolute value live.
- **Apply** bakes the deltas into the stored transform and re-bases the
  sliders, so repeated applies grow past one sweep (font > 300 %).
- Committing text on a topic rebuilds the extruded beveled label geometry
  (helvetiker_bold, curveSegments 12, bevel thickness 2 / size 5).
- **Nothing/a filler is selected** when you commit: per the web's keyboard-add
  path (spec §7.8), a filler cube is consumed and a **new topic spawns** at
  its position +20y with a random color and a light.

### 6.7 Lights

Per-topic (and per-asset) point lights toggled by `l` with one node selected
(§5) — the light dims real lighting; state persists in `scene.json`
(`light.enabled`, the inverted-override quirk kept). `MINDMAP_LIGHTOFF` env for CI.

### 6.8 Animated "glitch" shader (key `m`)

Applies the ported three.js animated ShaderMaterial to the selected topic's
box + text: two orbiting rect-blob SDFs driven by `u_time += 0.01/frame`.
Persists with the topic (`glitch` flag), reverts with undo.

### 6.9 Undo / Redo

(`history.py` — full-scene snapshots of topics, links, filler cubes, asset
nodes + selection descriptor)

- `Ctrl+Z` / `Ctrl+Shift+Z` (menu Edit); menu items auto-enable/disable.
- Every scene-changing operation records one step: add/delete/duplicate,
  link creation, gizmo drags, text commits, color applies, asset import and
  annotation, glitch.
- Popup lifetimes are **scoped**: Cancel discards the scope, each Apply is its
  own step, an entire `t`-commit gesture (delete+create included) is one step.
- A loaded scene starts a fresh timeline; there is no auto-persistence, so
  undo never crosses a load.

### 6.10 Sub-scenes (key `o`)

(`app/subscene.py` — app addition, 2026-12-06)

Select a **topic** or a **GLB asset** (filler cubes and empty selection are
refused with a status message) and press `o` (or Edit ▸ Sub-Scene):

- **No sub-scene linked yet** → a popup asks for the new scene's name. The app
  then:
  1. creates a **folder named after the current scene** (its file stem) beside
     the scene file — e.g. `scene.json` → folder `scene/`,
  2. writes `<folder>/<Name>.json` with a **basic setup**: the grid ground
     (procedural — it paints in every scene) plus a **single skyline cube**
     centered on the origin and the home camera; no topics,
  3. stores the file path (relative to the scene folder, e.g.
     `scene/Cave.json`) as the entity's **`subscene` attribute**,
  4. **saves the current scene** (via its known path; a never-saved boot scene
     triggers a Save dialog first) with that link included,
  5. **opens the new scene** through the usual staged loader + progress wheel —
     the viewport now shows the sub-scene and it becomes the current scene.
- **Already linked** → no popup: the linked scene loads straight into the
  viewport. If the file is missing on disk it is re-seeded with the basic
  setup first ("(recreated)" in the status bar).
- Names are sanitized to filesystem-safe stems (separators/illegal chars →
  `_`, traversal neutralized); an existing target file is reused, never
  clobbered. Relative link paths mean scene + sub-scene folders can be moved
  together as a unit.
- Persistence is additive-only: topics gain an optional `"subscene"` key after
  `uid` (absent when unlinked, so the frozen web key order holds) and asset
  manifest entries carry `"subscene"`; the web app ignores both. The attribute
  is part of the undo fingerprint.

---

## 7. GLB assets

(`viewport_assets.py`, `assets/`, `AssetImportDialog`)

- **Import**: `ADD GLB` button (multi-select) · drag-and-drop `.glb` onto the
  window · `--assets DIR` CLI · `"assets"` manifest inside `scene.json` ·
  `MINDMAP_ADDGLB` env. Placed at the insertion marker.
- **Per-file import prompt**: attach a Light?, add a Text label (+text),
  Brightness slider 0.5×–2.5×. Cancel keeps defaults — import never blocks.
- **Pipeline**: trimesh/pygltflib parsing, mipmapped textures, automatic
  ground-seating (computed `seat_lift`, never mutating authored transforms —
  repeated save→load cycles keep assets exactly in place, D21), SHA1 geometry
  dedupe, VRAM-budgeted LRU GPU cache with cooldown + CPU-retained re-upload,
  per-frame camera-frustum culling (200-asset scene ≈16 ms/frame, 41 drawn /
  159 culled). Bad/Draco files are **quarantined**, reported in the status bar.
- **Interactive** (D20): click-select (yellow AABB wireframe), gizmo move/
  rotate/scale, double-click fly-to, `d` duplicate, `Delete` remove, `c`
  colors, `t` label, `l` light — everything a topic can do.
- Manifests persist additively inside `scene.json` under `"assets"` — the old
  web app ignores the key harmlessly, so files stay bidirectionally compatible.
- **Legacy self-heal** (D23): files saved by an early buggy build carrying a
  baked-in ground lift are detected and stripped on load ("auto-healed N
  legacy asset lift(s)" in the status bar).

---

## 8. Camera & navigation

(`render/camera.py`, `render/tween.py`, `viewport_actions.py`)

| Input | Action |
|---|---|
| Left-drag | Pan (world-plane by default; camera-plane when screen-space panning is ON) |
| Middle-drag | Pan **up/down along world Y** (app addition, D25) |
| Right-drag | Orbit |
| Wheel | Dolly in/out (clamped 100–800 distance) |
| Touch 1-finger / 2-finger | Pan / Dolly+Rotate |

- Orbit with damping (factor 0.05); polar angle clamped ≤ 90° — never below
  the floor.
- All programmatic moves are **Exponential.InOut tweens** on both camera
  position and orbit target, settling at `center + (0, 100, −200)`:
  Camera Home 1000 ms, focus/`f` 1000 ms, double-click fly 1500 ms, tour 1000 ms.
- **Camera Home** (View menu, `Ctrl+H`): tween back to (0, 200, −400)→origin.
- **Focus** (`f` / `Ctrl+F`): fly to the selection's bounding-box center and
  record the pose.
- **Pose history** (`[` / `]`): step backwards/forwards through recorded fly
  poses (wrapping). Web crashed on an empty list; here it no-ops with
  "no saved poses" (decision D4).
- **Child tour** (`PageDown` / `PageUp`): walk the selected topic's linked
  neighbours in order, flying to each; wraps. The PageDown→PageUp double-advance
  off-by-one (spec §7.2) is faithfully reproduced.

---

## 9. Rendering & visual features

(`viewport_paint.py`, `viewport_postfx.py`, `render/`, `app/shaders.py`)

- Full moderngl pipeline: ground grid + fog + 4-light rig, filler skyline as
  baked world-space buffers (one draw per cluster), topic boxes, **extruded
  beveled 3D text** (helvetiker typeface JSON → contours → earcut caps →
  bevel), yellow link curves + arrow cones, axis marker, selection wireframe,
  screen-space-constant transform gizmo.
- **SAO ambient occlusion** — a faithful three.js SAO port (7-sample × 4-ring
  spiral + depth-limited gaussian blur, params verbatim: intensity 0.009,
  bias −0.122, scale 3.78, kernel radius 12.87). This is what SHADOW TOGGLE
  flips; true shadow maps never rendered in the original either (spec §7.11).
- Animated glitch shader (§6.8); per-topic colored point lights in the
  Lambert pass.
- Device-pixel-ratio-aware render targets, resize handling, frame-grab
  support (`--screenshot`).

---

## 10. Persistence — `scene.json`

(`io/scene_json.py`, `app/loading.py`, `viewport_actions.py`)

- **SAVE** writes 4-space-indented JSON with camera position/rotation, orbit
  target, topics (uid, posList/colorList/scaleList, message, addLight, mesh
  transforms, color overrides, light state, outgoing links), filler cube
  layout, and the additive `assets` manifest. **Byte-shape-faithful** to the
  deployed web app (verified by a 15-test round-trip corpus): the web app can
  load files this app saves, and vice versa.
- **LOAD** (File menu, LOAD button, CLI argument): staged, timer-driven
  rebuild with the floating progress wheel; detach gizmo → decode → topics →
  links → fillers → asset queue → selection re-arm → GL-safe rebuild
  (makeCurrent discipline, D24).
- **Healing**: legacy saves with missing/empty fillers regenerate the skyline
  (D21/D22); legacy asset lift signatures are stripped (D23).
- **`subscene` links** (§6.10): topics carry an optional additive `"subscene"`
  key after `uid` (never emitted when unlinked, so the frozen web topic shape
  is untouched); asset manifest entries carry `"subscene"` too. Paths are
  stored relative to the scene file's directory.
- **Current-scene awareness**: the window remembers the path it saved to or
  loaded from (`MainWindow.scene_path`, set by SAVE, LOAD, `open_scene` and the
  CLI argument). It drives the `o` sub-scene folder name and link resolution;
  an unsaved boot scene is asked to SAVE first.
- **No auto-persistence**: relaunching always yields the clean boot scene;
  your work survives only in saved files.
- The **boot scene** itself (4 topics "Topic 1/2/3" + "SubTopic 1", 2 links,
  3×500 fillers) is deterministic data in `app/bootscene.py`.

---

## 11. Keyboard reference

Bare keys route through `app/keymap.py`; Ctrl-chords route through the menu
bar (D25). Global keys are suppressed while a popup panel is open. They also
keep working when the **Scene Outliner** tree holds focus — docked or floating
the tree forwards every press to the keymap/menu chain first (§2).

| Key | Action |
|---|---|
| `w` / `e` / `r` | Gizmo translate / rotate / scale (enables gizmo) |
| `q` | Toggle gizmo local ⇄ world space |
| `+` `=` / `-` `_` | Scale transform gizmo up / down (×1.25, clamp 0.4–3.0) |
| `d` | Duplicate selected filler cube / asset |
| `Delete` | Delete selected topic (+ its links) / asset / filler cube |
| `s` | Toggle select/edit mode (gizmo + widget visibility) |
| `f` | Focus selection — fly + record pose |
| `l` | 1 node → toggle light · **2 topics → create link** |
| `c` | Color popup (Light/Text/Box overrides) |
| `t` | Text popup (label + transform) |
| `m` | Apply animated glitch shader to selected topic |
| `o` | Sub-scene: open linked scene of selected topic/asset, or create one (asks name) |
| `PageDown` / `PageUp` | Tour linked children back / forward |
| `[` / `]` | Camera pose history prev / next |
| `Ctrl+Enter` | (inside text popup) commit text / create topic |
| `Esc` | (inside text popup) close + revert un-applied preview |
| `Ctrl+S` / `Ctrl+O` | Save / Load scene |
| `Ctrl+I` | Add GLB assets |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Undo / Redo |
| `Ctrl+T` / `Ctrl+D` / `Ctrl+F` | Add Topic / Duplicate / Focus |
| `Ctrl+Shift+O` | Sub-Scene (menu twin of `o`) |
| `Ctrl+H` | Camera home |
| `Ctrl+L` | Toggle link arrow helpers |
| `Ctrl+E` | Toggle select/edit mode |
| `Ctrl+Shift+S` | Toggle screen-space panning |
| `Ctrl+A` | Toggle SAO "shadow" |
| `Ctrl+G` | Toggle the Scene Outliner window (§2) |
| `Ctrl++` / `Ctrl+-` / `Ctrl+0` | Gizmo bigger / smaller / reset |

## 12. Mouse reference

| Input | Action |
|---|---|
| Left-click | Select object (edit mode ON) |
| Shift+left-click | Multi-select last two picks (→ `l` links topics) |
| Double-click object | Fly to it (1500 ms, pose recorded) |
| Double-click ground | Move insertion marker + fly |
| Left-drag | Pan |
| Middle-drag | Pan up/down (world Y) |
| Right-drag | Orbit |
| Wheel | Dolly |
| Gizmo drag | Move/rotate/scale with live link-curve rebuild |
| Drag `.glb` onto window | Import asset(s) |

---

## 13. Deliberate quirks, retired features & known gaps

- **Replicated web quirks** (unless noted): unused Add-Topic intensity slider
  (§3.3); axis-marker-substituted topic placement at x/z = 0 (§7.5); PageUp
  tour double-advance (§7.2); "delete-then-create" keyboard topic path
  (§7.8); inverted light-enabled serialization; links saved on start topics
  only.
- **Fixed where the web crashed**: `[`/`]` on empty pose history no-ops (D4).
- **Retired**: the 3D floating radial widget (half-disc splash + 6 icon
  buttons) was removed in **D26** — its functions remain on keys (`l`, `c`,
  `t`) and the menu bar. Its layout/pick math is kept tested in
  `mindmap.render.widget` for a future UI.
- **Not wired**: USDZ export/import existed latently in the web bundle and is
  not exposed here.
- **Known gaps** (PLAN §7): framing-matched SSIM harness (Phase 13),
  packaging (Phase 14), Draco decoding (quarantines cleanly instead),
  PBR-exact material calibration (cosmetic).

---

## 14. Where to look in the code

| Feature | Module |
|---|---|
| App entry / CLI | `src/mindmap/app/main.py` |
| Window shell, popups, actions | `src/mindmap/app/window.py` |
| Scene Outliner dock (element tree, float/dock/maximize) | `src/mindmap/app/outliner.py` |
| Menu bar + controls sheet | `src/mindmap/app/menubar.py` |
| Keyboard registry | `src/mindmap/app/keymap.py` |
| Mouse, picking, selection | `src/mindmap/app/viewport.py`, `viewport_pick.py` |
| Edits: add/delete/duplicate, **links**, tours, camera api | `src/mindmap/app/viewport_actions.py` |
| Sub-scenes (`o`): seed, folder naming, link persistence | `src/mindmap/app/subscene.py` |
| Undo/redo snapshots | `src/mindmap/app/history.py` |
| GLB pipeline | `src/mindmap/app/viewport_assets.py`, `src/mindmap/assets/` |
| Scene codec (`scene.json`) | `src/mindmap/io/scene_json.py` |
| Staged loading + progress wheel | `src/mindmap/app/loading.py` |
| Camera, tweens, gizmo, SAO, text geometry | `src/mindmap/render/` |
| Tuning constants | `src/mindmap/spec_constants.py` |
| Historical web spec | `docs/parity-spec.md` |

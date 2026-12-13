# MindMapApp — Complete Functionality Report

A pure-native Python (PySide6 + moderngl) re-implementation of the 3D spatial
mind-map from `https://1stopai.co.nz/sandbox2`, extended well beyond the web
original (the parity constraint was lifted by decision **D25**, 2026-12-04).
The app renders a black "digital city" void with fog, a glowing grid floor, a
random skyline of filler cubes, and a mind-map made of **topics** (colored boxes
with extruded 3D text labels) connected by **yellow curved links with arrow
cones**, plus **GLB 3D-model assets and Gaussian splat captures** you can
import and annotate.

Primary sources: `docs/parity-spec.md` (historical recovery record),
`src/mindmap/app/` (the interactive shell), `src/mindmap/spec_constants.py`
(all tuning values).

---

## 1. Running the application

```powershell
.venv\Scripts\python -m mindmap.app.main                          # interactive GUI (default boot map)
.venv\Scripts\python -m mindmap.app.main scene.json              # open a scene file at launch
.venv\Scripts\python -m mindmap.app.main --check                  # headless self-test (deps, bundled data, contract values)
.venv\Scripts\python -m mindmap.app.main --screenshot out.png     # wait for asset loads (GLB+splat) to drain, capture, exit (CI smoke)
.venv\Scripts\python -m mindmap.app.main --assets DIR             # queue every *.glb/*.ply/*.splat in DIR (grid layout)
.venv\Scripts\python -m mindmap.app.main tmp\scene200.json --perf 150   # render N frames, print perf stats, exit
.venv\Scripts\python -m mindmap.app.main monkeyPaw.json --export-html viewer.html  # headless HTML viewer export, then exit
```
(`src/mindmap/app/main.py`)

CI/automation boot environment variables: `MINDMAP_GIZMO=translate|rotate|scale`,
`MINDMAP_SAO=0|1`, `MINDMAP_GLITCH=<uid>`, `MINDMAP_LIGHTOFF=all|uid,uid`,
`MINDMAP_ADDGLB=a.glb;b.glb`, `MINDMAP_ASSET_LABEL=text`, `MINDMAP_SELECTASSET=i`,
`MINDMAP_IMAGES_DIR=folder` (relocates the image-attachment library; default
`assets/images` beside the GLB assets folder),
`MINDMAP_EXPORT=out.html` (GUI boot exports the LIVE viewport to a
self-sustaining HTML viewer after load, prints `[export-html]`, then exits —
the env hooks above are reflected in the exported file exactly as in the
window).

When a scene file is given on the command line, the default boot map is never
built; the file streams in through a floating **progress wheel** instead, and a
failed load falls back to the default map.

### Distribution build — MindMapApp.exe

(`packaging/mindmapapp.spec` + `packaging/launcher.py`, build with
`.\scripts\build_exe.ps1` — 2026-12-12 addition)

`build_exe.ps1` regenerates the app icon (`scripts\make_icon.py`), runs
PyInstaller **onefile** (`console=False`, versioned metadata, `packaging\version.txt`),
copies the `assets/` demo GLBs **next to the exe** (plain data, replaceable
without rebuilding), adds a short `README-DISTRIBUTION.txt` and zips everything
to `dist\MindMapApp-<version>-win64.zip`. Unused Qt modules (WebEngine, Pdf,
QML/Quick, Network…) are excluded so the exe stays lean. `-SkipAssets` builds
without the demo models.

On another Windows 10/11 desktop the zip is all that is needed — no Python, no
venv — but the machine still needs a GPU driver with **OpenGL 3.3 Core** (the
floor; the app requests 4.3 Core and gets the best available, so splat
captures fall back to the CPU sorter below 4.3 — same requirement as running
from source). The exe accepts the identical CLI above
(`MindMapApp.exe scene.json`, `--check`, `--export-html`, …). Notes: the first
launch after copy is slower (onefile unpacks to `%TEMP%` each start), and
unsigned-exe warnings (SmartScreen / antivirus) are expected — see §13. In a
frozen build the image-attachment library defaults to `assets\images` **beside
the exe**, and File ▸ Load Scene starts in the home folder (no test corpus
next to the exe).

---

## 2. Window & UI surfaces

(`src/mindmap/app/window.py`, `menubar.py`, `dialogs.py`, `slides.py`, `loading.py`, `scenenav.py`)

- **Title bar**: "MindMap Example", default size 1280×760, dark theme (QSS).
- **Header quick-action strip** (top of window):
  | Button | What it does |
  |---|---|
  | ‹ Back / ⌂ / Forward › (pill buttons, left end) | Walk the linked scene-file history (§6.11). They replaced the old "MindMap Example" title label — the native window title still shows it. Back/Forward disabled when there is nothing on that side; ⌂ disabled while already home. Tooltips name the target file |
  | SHADOW TOGGLE | Turns the SAO ambient-occlusion post-process on/off |
  | ADD TOPIC | Opens the Add-Topic modal |
  | ADD 3D | Multi-file picker to import GLB models and Gaussian splat captures (`.glb` `.ply` `.splat`) |
  | IMAGES | Opens the standalone Image Gallery window (§6.12); if the current topic/asset selection owns images, the gallery opens pre-filtered to it |
  | SAVE | Save scene → `scene.json` file dialog |
  | LOAD | Load scene → file dialog (opens to the web corpus folder) |
  | OUTLINER | Toggles the Scene Outliner window (§2, "Scene Outliner") |
- **Native menu bar** (replaces the web app's blue floating-button rail, D25):
  - **File**: Save Scene… `Ctrl+S` · Load Scene… `Ctrl+O` · Go Back `Alt+Left` / Scene Home `Alt+Home` / Go Forward `Alt+Right` (§6.11) · Add 3D Assets… `Ctrl+I` (GLB + splats, §7) · **Export HTML Viewer…** `Ctrl+Shift+H` (§6.13) · Exit `Ctrl+Q`
  - **Edit**: Undo `Ctrl+Z` · Redo `Ctrl+Shift+Z` · Add Topic… `Ctrl+T` · Duplicate `Ctrl+D` · Delete · Focus Selection `Ctrl+F` · Edit Text · Topic Color · **Attach Images…** `Ctrl+Shift+I` (`i`) (§6.12) · **Sub-Scene (open/create)** `Ctrl+Shift+O` (§6.10)
  - **Transform**: Translate/Rotate/Scale gizmo · Local/World space toggle · Gizmo Bigger `Ctrl++` · Gizmo Smaller `Ctrl+-` · Gizmo Size Reset `Ctrl+0`
  - **View** (checkable, kept in sync with keyboard state): Camera Home `Ctrl+H` · Show Link Helpers `Ctrl+L` · Select/Edit Mode `Ctrl+E` · Screen-Space Panning `Ctrl+Shift+S` · Shadow Toggle (SAO) `Ctrl+A` · **Image Gallery…** `Ctrl+Shift+G` (§6.12) · **Scene Outliner** `Ctrl+G` (the checkmark mirrors the window state — closing it from its own title bar unticks it too)
  - **Help**: Mouse && Shortcuts… — a controls sheet **generated live from the keymap**, so it can never drift from actual bindings.
- **Status bar**: every action reports there (selections, edits, imports, undo state).
- **Sliding overlay panels** (over the viewport, slide-in animation like the web popups):
  - **ColorPanel** — Light / Text / Box rows + Apply/Cancel (§6.4).
  - **TextPanel** — label editor with transform sliders (§6.6).
- **ProgressOverlay**: floating animated wheel during scene loads, with staged
  labels ("Decoding scene data" → "Building N topics" → "Restoring skyline" →
  "Queueing N 3D assets" → "Scene built").
- **Drag & drop**: drop `.glb`/`.ply`/`.splat` files anywhere on the window to import them (§7); drop **image** files (png/jpg/jpeg/gif/bmp/webp/tif) to attach them to the selected topic/asset with tags (§6.12).
- **Image Gallery** (`app/gallery.py`) — the standalone picture viewer; full
  description in §6.12. Opened via the IMAGES header button or
  **View ▸ Image Gallery…** `Ctrl+Shift+G`; it is a separate top-level window
  (like the floated outliner), so it can be dragged onto a second screen and
  maximized; the gallery keys are local to that window and never reach the
  viewport keymap.
- **Scene Outliner** (`app/outliner.py`) — a slim element tree of the open scene:
  - Open via the **OUTLINER** header button or **View ▸ Scene Outliner `Ctrl+G`**.
    The first open **spawns it as its own window** beside the main window's top
    right. Drag its title bar back over the main window to **dock** it into the
    right side (resizable via the splitter); drag it out again to re-float.
    While floating the frame carries minimize + maximize buttons, so the
    outliner can be **maximized into a dedicated outline screen**.
  - Groups: **TOPICS** — nested along the link direction (parent → children),
    so linked topics break down like the mind map actually is;
    **3D ASSETS** — one row per model (GLB or splat capture), with `· loading` / `· failed` /
    `· hidden` state suffixes; **SKYLINE** — the three filler clusters, and a
    cluster lists its cubes lazily when expanded (a 1500-cube skyline costs
    nothing until opened).
  - **Row naming rule:** the text assigned to the entity wins — the topic /
    asset `message` ("Characters", "Cemetery Plot"); entities with no assigned
    text fall back to *type + scene ordinal*: `Topic 3`, `Asset 2`, `Cube 117`.
  - Two-way selection: **click a row** = the same select path a 3D pick uses
    (gizmo + outline attach identically), **double-click / Enter** flies the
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
| **Topic** | Colored box + extruded beveled 3D text label + optional point light | yes (ray→AABB) | gizmo w/e/r | `Delete` (also removes its links); `d` duplicates |
| **Link** | Directed yellow CatmullRom curve (20 segments, +10 y mid-raise) with an arrow cone **snapped on the line at its midpoint** | yes — sphere raycast around the arrow (`Ctrl+L` must show it) | gizmo (translates the arrow; the curve re-bends to keep passing through it) | arrow selected → `Delete`; or delete an end topic; or undo (§5) |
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

- **Left-click** (edit mode ON): raycast pick — nearest hit among topics,
  filler cubes, ready assets and **link arrow anchors** (sphere around the
  curve anchor, radius `TOPIC.arrow_pick_radius` + distance slack) becomes the
  selection (the *active* pick); every selected object is highlighted with a
  Blender-style **stroke around its silhouette** — the selection is rendered
  solid into a 2-channel mask and the post chain strokes the mask's edge with
  a constant ~3 px border (§9) — and the transform gizmo attaches. Boxes
  (topics/cubes) and GLB assets share this one mechanism, so an asset's
  internal parts produce ONE clean border with no lines across the surface.
  Only **link arrows** still get the small yellow wire box (their tiny cones
  would read as a blob). Clicking empty ground deselects.
- **Shift + left-click**: multi-select, buffered to the **last two** picks —
  this is the ingredient for link creation (§5). The shift-clicked pick ALSO
  becomes the active selection: the gizmo moves to it, its outline goes bright
  and the outliner row follows, while any other buffered pick keeps a dimmer
  outline (before 2026-12-09 a shift-click changed nothing in the viewport).
  Link arrows are ignored by `l` (it needs two topics).
- **Double-click object**: selects it and flies the camera to its bounding-box
  top-center (1500 ms tween, pose recorded). **Double-click a dragged link
  arrow instead**: releases its anchor back to the live midpoint (one undo
  step, §5).
- **Double-click ground**: moves the insertion marker there and flies the
  camera — the next Add Topic / GLB import places at the marker.
- **Outliner rows** (§2): click = select through the same pick-apply path,
  double-click / Enter = select + fly. The highlighted row always mirrors
  the current selection.
- Selection state is captured/restored by undo/redo.

---

## 5. Creating and destroying links

(`viewport_actions.py: light_or_link()`, `delete_selected()`, `release_link_arrow()`,
`viewport_pick.py` arrow picking, `history.py`)

A **link is a directed edge** `{"a": parent, "b": child, "helper": …}` stored on
the topic list and rendered as a yellow curved line with an arrow cone. The
optional `helper` triple is the link's **anchor**: the world point the arrow
sits at *and* the control point the curve bends through — the arrow is the
line's functional midpoint, not decoration.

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
  Shift+click B → l` is the whole recipe (B ends up the *active* outline);
  selection is cleared after linking.
- Creating a link is one **undo step** — `Ctrl+Z` removes it again.

### The draggable arrow (anchor)

- **Unpinned (default)**: `helper` is absent/None — the curve uses the web
  control (chord midpoint + 10 y) and the arrow sits **on the curve** at its
  midpoint (chord + 5 y), so it visually follows its topics while you drag them.
- **Click the arrow** (edit mode): it becomes the selection — a yellow wire
  box appears around it and the gizmo attaches **on the line at the arrow**.
- **Drag any gizmo handle** (translate modes; works in `w`, and the plane
  squares): the anchor follows the cursor 1:1, the app converts it to the
  underlying curve control (`C = 2M − chord-mid`), the line re-bends so its
  **midpoint stays exactly under the arrow**, and the arrow turns **orange**
  (`TOPIC.arrow_pinned_color`) to show it is anchored. The whole gesture is
  one undo step. Arrow and curve are two views of one anchor: they never
  drift apart — if the topics afterwards move, the anchored arrow slides with
  the curve, keeping the same relationship to the line.
- **Double-click the orange arrow** releases it back to the auto midpoint
  (`release_link_arrow`, one undo step).
- Rotate/scale gizmo modes (`e`/`r`) on a selected arrow are inert no-ops —
  the arrow has no orientation of its own; it aims along the curve.

### Destroy

Links go away in four ways:

1. **Select the arrow and press `Delete`** (or Edit menu) — the whole link
   (curve + anchor) is removed in one undo step.
2. **Delete either end topic** — every link whose `a` or `b` matches the
   removed topic's uid is pruned at the same time (`delete_selected()` filters
   `self.links`), so no dangling arrows or curves are left.
3. **Undo** the creation (`Ctrl+Z`) — undo snapshots include the full link list
   (with pinned helpers) and restore an arrow selection too.
4. **Load a different scene**, which replaces `links` wholesale.

### Related link features

- **Show/hide arrow cones**: View → Show Link Helpers (`Ctrl+L`)
  (`toggle_link_helpers`) — hides all link helper arrows without touching the
  link data; hidden arrows are also **not pickable** (nothing invisible is
  grabbable).
- **Live follow**: dragging a topic with the gizmo rebuilds its link curves
  every frame (`_rebuild_dynamic` on each drag move); unpinned arrows follow,
  pinned ones hold.
- **Graph navigation**: `PageDown`/`PageUp` tour the selected topic's linked
  neighbours (fly-to each, wrapping) — see §8.
- **Persistence**: links save **only on the start topic** as
  `{parent, child, helperPosition}` — byte-compatible with the web app's
  `scene.json` (`io/scene_json.py`). A dragged (pinned) arrow's position is
  what `helperPosition` stores; a file whose link lacks the field decodes to
  the auto midpoint, and saving fills in the computed one.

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

`Delete` key / Edit menu removes the current selection — **topics, GLB assets,
filler cubes and link arrows alike** (a link arrow selects its whole link, so
`Delete` on an orange/yellow arrow drops the curve + anchor). Deleting a topic
additionally prunes all its links. (On the web, topics were undeletable; this
app intentionally diverges — D15→D25.)

### 6.3 Duplicate

`d` / Edit→Duplicate duplicates **any selection**: a topic (fresh uid, offset
+160 x, colours/light/glitch/text transforms/subscene copied, **links not**
copied, tour index reset), a filler cube (copy stays in the same cluster), or
a GLB asset (offset +160 x, own uid, annotations copied). The gizmo moves to
the copy. (The original web design D15 made topics non-duplicable — lifted
here, matching the D25 delete divergence.)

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
- **Drag feel**: the move is measured from where you *grabbed* the handle
  (deltas, not absolute projections), axis drags solve closest-approach
  cursor-ray→axis, and plane drags ride a screen-facing plane at the gizmo
  depth — so nothing jumps to the cursor on the first twitch and no cursor
  position makes the numbers diverge anymore.
- Dragging a **link arrow** (translate modes) pins its anchor and re-bends the
  curve live; rotate/scale modes are guaranteed no-ops on arrows (§5).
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

### 6.11 Scene back / home / forward (header pills, `Alt+Left` / `Alt+Home` / `Alt+Right`)

(`app/scenenav.py` — app addition, 2026-12-06; replaced the header title label)

Browser-style history over scene **files**, reachable from the three pills at
the header's left end (or File ▸ Go Back / Scene Home / Go Forward):

- Every completed scene switch records it: entering a sub-scene with `o`
  (§6.10), LOAD, or a CLI scene file push the scene you *left* onto the back
  stack and clear the forward stack. A never-saved boot scene and a reload of
  the same file record nothing.
- **‹ Back** pops the back stack (the file you came from — typically the parent
  scene) and pushes the current one onto forward; **Forward ›** does the
  reverse. Stack depth is capped (24). Both loads run through the usual staged
  loader + progress wheel, and drop any open popup edit first (same contract
  as LOAD).
- A failed Back/Forward load (missing/broken file) **restores the stacks
  exactly** — history is never eaten by a click that didn't land — and the
  status bar reports `scene nav: could not open …`.
- **⌂ Home** (the icon pill between them) returns to the session's **first
  anchored scene file** — the CLI argument, the first LOAD/sub-scene commit,
  or the *first SAVE* of a never-saved boot scene (so home is always the root
  of the `o` folder tree, never a sub-scene). The anchor is set once and
  sticks. Going home is a fresh **goto**: the scene you leave is recorded
  (Back steps back out of home) and forward clears. If the home file went
  missing on disk the click reports `home scene … is missing on disk` and
  loads nothing.
- Empty side / already home = disabled pill; the tooltip always names the
  target file (`Back to Cave.json`, `Home to scene.json`) or explains why
  there's nothing to go back to.
- `SceneNavHistory` is pure Python (Qt-free) — unit-tested in
  `tests/unit/test_scene_nav.py`.

### 6.12 Image attachments & the gallery viewer (key `i`, IMAGES button)

(`mindmap/images.py`, `app/images_ui.py`, `app/gallery.py`,
`app/gallery_tags.py`, `app/image_canvas.py` — app addition, 2026-12-10)

**Attaching.** Select a **topic** or **GLB asset** and press `i`
(or Edit ▸ Attach Images… `Ctrl+Shift+I`, or drag image files onto the
window): pick one or more pictures (png · jpg · jpeg · gif · bmp · webp ·
tif · tiff), and the **tag dialog** opens — a "Tags for all" line plus one tag
field per file (comma/semicolon separated; deduped case-insensitively). Each
chosen file is **copied** into the assets folder under `images/` under a fresh
uid, and its metadata is saved next to it with the **same uid stem**:

    assets/images/<uid>.png        the picture (original format kept)
    assets/images/<uid>.json       {"uid", "file", "title", "owner", "tags", "created"}

The sidecar's `owner` is the link: `{kind: topic|asset|library, uid, label}` —
the topic/asset uid the image was attached to, with a name snapshot. Nothing
is added to the topic/asset itself and `scene.json` stays otherwise untouched,
so attachments live independently of scene saves and stay shared across
scenes. Nothing is selected? The images still import — onto the gallery's
**Unsorted** shelf (owner kind `library`) instead of being refused.
`MINDMAP_IMAGES_DIR` relocates the folder; in a packaged exe build the default
is `assets\images` next to the exe (the repo layout does not exist there).

**Viewing.** The **Image Gallery** window (IMAGES header button /
View ▸ Image Gallery… `Ctrl+Shift+G` / opened automatically after an attach
if it was already up) is a full viewer over every `<uid>.json` in the folder:

| Control | What it does |
|---|---|
| Search box | tag text search — comma/space tokens, **AND**, substring, case-insensitive |
| Tag sidebar | every library tag + its image count; check tags to filter (checks AND onto the search) |
| Thumbnail strip | click or `←`/`→`/`Space` to flick through the filtered set (wraps) |
| Canvas | mouse **wheel zooms at the cursor**, **drag pans**, `+`/`-` step, `0`/Fit, `1` for 1:1 |
| `▶ Slideshow` / `P` | auto-advance with a selectable interval (1–10 s) |
| `⛶ Fullscreen` / `F` / double-click | borderless presentation (chrome rows hidden); `Esc` leaves |
| Caption | position, file title, **live owner** name (kind + missing detection), tags, pixel size |
| Tag editor | chips of the current image — **click a chip to remove** the tag; type + `Enter` to add (commas = several). Every edit writes straight back to that image's `<uid>.json` |
| Owner chip / filter | opened from a selection with images, the gallery starts filtered to that owner; click the chip to clear |
| Import… / `I` | add pictures to the library (dropping files on the gallery does the same) |
| Re-attach | relink the current image to whatever the viewport has selected now — fixes images orphaned by duplicates and imports from the Unsorted shelf |
| Delete / `Del` | remove picture + sidecar after a confirm |

Tag edits are persistent library state, not scene edits: they survive reloads,
apply wherever the entity appears, and are **not undoable** with `Ctrl+Z`.
When an owner was deleted or is absent from the current scene the caption
reads `… (missing)` — the images stay in the library and can be re-attached.

**Identity.** GLB asset entries in `scene.json` carry a stable `"uid"` (topics
always had one): `_new_asset_node` reuses it across save/load so image owner
links keep resolving. Files saved **before** the uid existed (typical of older
sub-scenes) get a uid *derived deterministically* from `(file, name,
occurrence)` at load, so an asset's identity — and therefore its attached
images — stays the same on every reload instead of being re-rolled to a fresh
random uuid. A freshly `ADD GLB`-imported placement instead gets its own
random uuid4 (distinct even when it shares a file/name with an existing
asset). `d` duplication still mints a fresh uid — and deliberately does **not**
copy image attachments; re-attach them from the gallery if you want the copy to
show them too.

### 6.13 HTML viewer export (File ▸ Export HTML Viewer… `Ctrl+Shift+H`)

(`src/mindmap/htmlexport/`, GUI glue `app/export_html.py`)

Packs the **current scene graph into ONE self-sustaining `.html`** — no
network, no side files, no libraries: the viewer JS, CSS, GLSL, every scene,
sub-scene, GLB model and texture is embedded. It is a read & navigate format
only: **no edit features** (no gizmo, popups, undo, header buttons).

* **What travels 1:1:** the whole `o` sub-scene graph (linked files loaded
  recursively from disk, cycles capped; a missing link is seeded with the
  same basic setup the app would create and tagged "(recreated)" in the
  viewer); topics with their Light/Text/Box colours, point lights (24-cap,
  app order), extruded 3D text (Python-baked helvetiker meshes), glitch
  flags; links with curves + arrow cones (orange when pinned); the 3×500
  skyline; every GLB parsed through the app's own `assets.glb` pipeline —
  geometry deduped by SHA1, textures re-encoded PNG-in-base64, D22 seating
  and D23 legacy-lift healing applied so models land exactly where the app
  shows them; per-scene cameras + the insertion marker.
* **Viewport state at export time** is baked in: SAO on/off, link-helper
  visibility, screen-space panning, and (CLI mode) every `MINDMAP_*` env
  hook plus `--assets` — a file exported from a booted scene looks like
  that scene, including headless `--export-html` runs.
* **Gallery attachments ride along (§6.12):** the exporter scans the same
  image library the gallery uses (`MINDMAP_IMAGES_DIR`, default
  `assets/images`) and embeds every picture whose sidecar `owner.uid` names
  an exported topic/asset — original bytes kept (tiff converted to PNG),
  identical files deduped to one blob. In the viewer, selecting an entity
  with pictures shows a **thumbnail strip**; press **`i`** (or click a
  thumbnail) for the lightbox with the gallery canvas controls: wheel zoom
  at the cursor, drag pan, `←`/`→` browse, `+`/`-` step, `0` fit, `1` 1:1,
  `Esc` closes.
* **Viewer controls** (documented in an in-page help card, `H` hides it):
  left-drag pan (world or camera plane per the exported panning flag),
  middle-drag up/down, right-drag orbit (damping-free, same clamps:
  distance 100–800, polar ≤ 90°, target-Y band), wheel dolly, click select
  (+shift, last-two buffer) with the Blender-style silhouette stroke,
  double-click object = fly (1500 ms tween), **`f`** = focus selection
  (1000 ms, Exponential.InOut, settle +100y −200z), **`o`** = open the
  selected topic/asset's embedded sub-scene, **`Esc`/`Backspace`** = back
  toward the parent scene (from a sub-scene it exits it; at the root it
  reports "already at scene home"), `Alt+Left/Home/Right` = full embedded
  scene history (browser-chord fallbacks provided because Alt+Left is
  often swallowed by the browser). All camera/tween values come from
  `spec_constants` through the payload `style` dict (single source of
  truth; a parity test pins the shader constants).
* **Rendering parity:** hand-ported WebGL2 twin of the moderngl pipeline —
  ground grid, fog, 4-light rig + per-entity point lights, Lambert/text/tex
  passes, the three.js-faithful SAO chain (same params, blur weights from
  the Python `render/sao.py`), and the selection mask + stroke post passes.
* **Where it lands:** GUI asks for a path (defaults `<scene-stem>.html`
  beside the scene, unsaved boot scene exports the LIVE state; queued GLBs
  are pumped first so no model is skipped). CLI runs fully headless:
  `mindmapapp scene.json --export-html out.html`. Large graphs are large
  (the monkeyPaw set ≈ 250 MB html): `--split` writes a `<name>.bin`
  gzipped sidecar instead — keep the pair together and open it over a tiny
  local HTTP server (double-clicking a split export hits `file://` fetch
  restrictions; the single file double-clicks fine).
* Report lines list scenes/topics/assets/parts/quarantined; unresolvable or
  Draco GLBs are quarantined silently-for-viewer exactly like the app.

---

## 7. GLB assets & Gaussian splats

(`viewport_assets.py`, `viewport_splats.py`, `assets/`, `AssetImportDialog`)

- **Import**: `ADD 3D` button (multi-select) · drag-and-drop `.glb`/`.ply`/`.splat`
  onto the window · `--assets DIR` CLI · `"assets"` manifest inside `scene.json` ·
  `MINDMAP_ADDGLB` env. Placed at the insertion marker.
- **Per-file import prompt**: attach a Light?, add a Text label (+text),
  Brightness slider 0.5×–2.5×. Cancel keeps defaults — import never blocks.
- **Pipeline**: trimesh/pygltflib parsing, mipmapped textures, automatic
  ground-seating (computed `seat_lift`, never mutating authored transforms —
  repeated save→load cycles keep assets exactly in place, D21), SHA1 geometry
  dedupe, VRAM-budgeted LRU GPU cache with cooldown + CPU-retained re-upload,
  per-frame camera-frustum culling (200-asset scene ≈16 ms/frame, 41 drawn /
  159 culled). Bad/Draco files are **quarantined**, reported in the status bar.
- **Interactive** (D20): click-select (silhouette stroke, §4/§9), gizmo move/
  rotate/scale, double-click fly-to, `d` duplicate, `Delete` remove, `c`
  colors, `t` label, `l` light — everything a topic can do.
- Manifests persist additively inside `scene.json` under `"assets"` — the old
  web app ignores the key harmlessly, so files stay bidirectionally compatible.
  Each entry now also carries a stable additive `"uid"` (see §6.12): an asset
  keeps one identity across save/load, which is what image-attachment sidecars
  link to. `d` duplicates still mint a fresh uid (attachments are not copied).
- **Legacy self-heal** (D23): files saved by an early buggy build carrying a
  baked-in ground lift are detected and stripped on load ("auto-healed N
  legacy asset lift(s)" in the status bar).

### 7.1 Gaussian splat captures (`.ply` / `.splat`)

(`app/viewport_splats.py`, `assets/splat.py`, `render/splatsort.py`,
`render/splatgpu.py`, shaders `VERT_SPLAT`/`FRAG_SPLAT`)

- **What**: 3D Gaussian Splatting captures — photoreal point-cloud "photos"
  rendered as depth-sorted anisotropic gaussians (EWA splatting, full SH
  bands 0–3). Import the same way as GLBs (`ADD 3D`, drop, `--assets`,
  `MINDMAP_ADDGLB`); manifest entries are distinguished by
  `"kind": "splat"` (auto-detected from the `.ply`/`.splat` extension).
- **Formats**: standard 3DGS binary `.ply` (INRIA/Postshot layout, full or
  DC-only SH) and antimatter15 `.splat` (32 B records, or legacy 16 B ones
  rendered as isotropic spheres). Y-down captures are auto-flipped upright
  and origin-normalized at decode; `f_rest` stays in the capture frame so
  view-dependent colour matches the source renderer. (`.ksplat`/`.spz`
  remain future options — every exporter toolchain round-trips through the
  two supported containers.)
- **Entity parity**: splats are full asset entities — click-select, gizmo
  move/rotate/scale, `d` duplicate, `Delete`, titles (`t`), image
  attachments (§6.12), optional point lights (`l`), colours (`c`), sub-scene
  links, and undo, all through the same `asset_nodes` machinery.
- **Pipeline**: streamed decode with a per-frame byte budget (a gigabyte PLY
  never blocks the UI; ~0.3 s for a 395 k-splat capture), SHA1 dedupe,
  VRAM-budgeted LRU cache of GPU texture packs (RGBA32F core / RGBA16F shape
  + SH, texel-fetch instanced quads — GL 3.3-safe), frustum culling per
  node, and a **GL 4.3 compute counting-sort** re-sorting 5M splats in
  ~3 ms/frame entirely on-device (no main-thread work, no readback; the
  permutation is written straight into the instance order VBO). On pre-4.3
  drivers the viewport falls back to a CPU bucket sort, re-run only while
  the camera moves — comfortable to ~1.5M splats. Benchmark harness:
  `scripts/bench_splat_sort.py` (`splat_sort_ms` / `splat_draw_ms` perf
  keys; 5M on an RTX 2060: 3.3 ms sort / 15.2 ms draw / 353 ms CPU-fallback).
  Oversized quads (e.g. a capture scaled far beyond its native size) are
  capped adaptively at 12.5% of viewport height, which suppresses the
  needle-fringe sparse export shells show when blown up.
- **Paint order (supersedes D-b)**: splats draw AFTER all opaque passes
  (ground, fillers, GLB assets, topics, links, text) and before the gizmo —
  depth-tested, alpha-blended, no depth write. A splat cloud therefore
  blends OVER models behind it, while a nearer model/text occludes the
  splats correctly (matches three.js transparent-object ordering). The scene
  render target carries a second color attachment recording accumulated splat
  coverage; the SAO composite fades occlusion out there, so ambient-occlusion
  shadows never streak across splat surfaces.
- **Selection visual**: splats have no mesh to silhouette, so the selection
  stroke traces their oriented AABB box instead of a snug hull (§13).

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
  bevel), yellow link curves + arrow cones, axis marker, **selection strokes**
  (silhouette mask pass + post-chain edge stroke: active pick bright yellow,
  additional Shift-picks orange, constant screen-space width;
  `viewport_outline.py` + `FRAG_SEL_OUTLINE`), screen-space-constant transform
  gizmo.
- **SAO ambient occlusion** — a faithful three.js SAO port (7-sample × 4-ring
  spiral + depth-limited gaussian blur, params verbatim: intensity 0.009,
  bias −0.122, scale 3.78, kernel radius 12.87). This is what SHADOW TOGGLE
  flips; true shadow maps never rendered in the original either (spec §7.11).
- Animated glitch shader (§6.8); per-topic colored point lights in the
  Lambert pass.
- **Gaussian splat pass** (§7.1): instanced quad + texelFetch shader pair,
  alpha-blended and depth-tested without depth write, painted AFTER all
  opaque geometry; its coverage attachment (scene RT index 1) makes the SAO
  composite skip splat pixels, so GLB/text/SAO no longer float over clouds
  that are nearer (supersedes the original D-b ordering).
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
  load files this app saves, and vice versa. Asset entries now carry a
  `"kind"` key (`"glb"` default when absent — old files load unchanged, web
  still ignores the whole list): `"splat"` entries are Gaussian captures (§7.1).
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
- **Image attachments** (§6.12) do NOT live in `scene.json`: the pictures are
  files under `assets/images/` (the GLB folder's sibling; `MINDMAP_IMAGES_DIR`
  relocates) named by uid, and each uid has a matching `<uid>.json` sidecar
  with the tags + `{kind, uid, label}` owner link. Saving/loading a scene never
  touches them; the gallery scans the folder. Asset manifest entries gained a
  stable additive `"uid"` key so those owner links survive save/load cycles.
  **Legacy files** whose assets predate the `"uid"` key have it *derived from
  `(file, name, occurrence)`* at load (deterministic, so links stay put across
  reloads) rather than re-rolled randomly — the fix for images appearing
  detached from an asset in a sub-scene.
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
| `d` | Duplicate selected topic / filler cube / asset |
| `Delete` | Delete selected topic (+ its links) / asset / filler cube |
| `s` | Toggle select/edit mode (gizmo + widget visibility) |
| `f` | Focus selection — fly + record pose |
| `l` | 1 node → toggle light · **2 topics → create link** |
| `c` | Color popup (Light/Text/Box overrides) |
| `t` | Text popup (label + transform) |
| `m` | Apply animated glitch shader to selected topic |
| `o` | Sub-scene: open linked scene of selected topic/asset, or create one (asks name) |
| `i` | Attach image file(s) + tags to the selected topic/asset (assets/images uid + sidecar; §6.12) |
| `PageDown` / `PageUp` | Tour linked children back / forward |
| `[` / `]` | Camera pose history prev / next |
| `Ctrl+Enter` | (inside text popup) commit text / create topic |
| `Esc` | (inside text popup) close + revert un-applied preview |
| `Ctrl+S` / `Ctrl+O` | Save / Load scene |
| `Ctrl+I` | Add 3D assets (GLB models + Gaussian splat captures) |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Undo / Redo |
| `Ctrl+T` / `Ctrl+D` / `Ctrl+F` | Add Topic / Duplicate / Focus |
| `Ctrl+Shift+O` | Sub-Scene (menu twin of `o`) |
| `Ctrl+Shift+I` | Attach Images… (menu twin of `i`) |
| `Ctrl+Shift+H` | Export HTML Viewer… — self-sustaining read-only viewer (§6.13) |
| `Ctrl+Shift+G` | Open the Image Gallery window (§6.12) |
| `Alt+Left` / `Alt+Right` | Scene file back / forward — header pills (§6.11) |
| `Alt+Home` | Scene file home — the session's first opened/saved scene (§6.11) |
| `Ctrl+H` | Camera home |
| `Ctrl+L` | Toggle link arrow helpers (hidden arrows are un-pickable too) |
| `Ctrl+E` | Toggle select/edit mode |
| `Ctrl+Shift+S` | Toggle screen-space panning |
| `Ctrl+A` | Toggle SAO "shadow" |
| `Ctrl+G` | Toggle the Scene Outliner window (§2) |
| `Ctrl++` / `Ctrl+-` / `Ctrl+0` | Gizmo bigger / smaller / reset |

Gallery-window-local keys (`i`/`←`/`→`/`Space`/`P`/`F`/`Esc`/`Del`/`+`/`-`/`0`/`1`)
live on the Image Gallery widget itself and are **not** part of the viewport
keymap table — see §6.12. They reach the gallery because it is a separate
top-level window (its own focus scope), so they never collide with the bare
viewport keys even when the gallery is open beside the 3D view.

## 12. Mouse reference

| Input | Action |
|---|---|
| Left-click | Select object (edit mode ON) — incl. **link arrows** |
| Shift+left-click | Multi-select last two picks **and** set the active one (outline/gizmo follow) → `l` links topics |
| Double-click object | Fly to it (1500 ms, pose recorded) |
| Double-click link arrow | Release its anchor to the auto midpoint (undoable); unpinned → normal fly |
| Double-click ground | Move insertion marker + fly |
| Left-drag | Pan |
| Middle-drag | Pan up/down (world Y) |
| Right-drag | Orbit |
| Wheel | Dolly |
| Gizmo drag | Move/rotate/scale with live link-curve rebuild |
| Drag `.glb` onto window | Import asset(s) |
| Drag image files onto window | Attach to the selected topic/asset with a tag prompt (no selection → Unsorted shelf, §6.12) |
| Gallery: wheel | Zoom the canvas at the cursor |
| Gallery: drag on canvas | Pan (scroll-hand) |
| Gallery: double-click canvas | Toggle fullscreen presentation |

---

## 13. Deliberate quirks, retired features & known gaps

- **Replicated web quirks** (unless noted): unused Add-Topic intensity slider
  (§3.3); axis-marker-substituted topic placement at x/z = 0 (§7.5); PageUp
  tour double-advance (§7.2); "delete-then-create" keyboard topic path
  (§7.8); inverted light-enabled serialization; links saved on start topics
  only.
- **Packaged exe distribution (2026-12-12, §1)**: the onefile build unpacks to
  `%TEMP%` on every start, so the first launch after a copy takes a few
  seconds; the exe is unsigned, so SmartScreen/antivirus may prompt ("More
  info → Run anyway"). `--check`/`--screenshot`/`--export-html` still print to
  the console, which a double-clicked windowed exe has — run those modes from a
  terminal. In frozen builds the image library lives in `assets\images` next to
  the exe and the Load-scene dialog starts at the user's home folder instead of
  the test corpus.
- **Image attachments are file-side, not scene-side (§6.12)**: importing,
  tagging and re-attaching edit files under `assets/images/` and are **not**
  part of the undo timeline — `Ctrl+Z` never removes a picture or reverts a
  tag. Deleting the owner entity (topic/asset) leaves its images in the
  library as "(missing)" entries the gallery can re-attach; it never deletes
  the files behind your back. Duplicate `d` does not carry a copy's tags.
  Sidecar owner `label` is a snapshot refreshed only via Re-attach; the
  gallery caption always prefers the **live** entity name, falling back to the
  snapshot when the owner is gone.
- **Derived legacy asset uids are file+name scoped (§6.12)**: for pre-uid scene
  files the fallback identity comes from `(file, name, occurrence)`, so two
  *different* scenes that both hold an asset with the same model file and the
  same name will surface the same image set. Saving the scene pins an explicit
  `"uid"` and makes the link scene-local again. Newly `ADD GLB` imports are
  unaffected (they get a random uuid4 immediately).
- **Fixed where the web crashed**: `[`/`]` on empty pose history no-ops (D4).
- **Fixed gizmo drag bugs (2026-12-09)**: `Gizmo.drag` (a) never subtracted the
  begin-time grab offset, so the first mouse move re-applied the
  centre→cursor vector — the "snap-in" every drag started with; (b) hardcoded
  the topic −20 y box offset for every target, so assets / filler cubes /
  link arrows jumped 20 units on their first y-step; (c) projected drags onto
  a ray-plane intersection that exploded as the cursor approached the plane's
  horizon (objects flung offscreen, wildly sensitive). Axis drags now use
  closest-approach on the axis line, plane drags map the cursor on a
  screen-facing plane through the gizmo, all moves are grab-relative deltas,
  and each target's own `_box_y` is respected. Topic dragging keeps its feel;
  asset/filler drags are fixed as a side effect.
- **Link arrows are functional (app divergence, 2026-12-09)**: the web's
  `HELPER_` arrow meshes were decorative (clicks were no-ops). Here the arrow
  *is* the link curve's midpoint — pickable, gizmo-draggable, orange while
  anchored, double-click-releasable, and always drawn exactly **on** its line.
  Internally `helper`/`helperPosition` keeps the web's curve-control meaning
  (so files stay byte-compatible); the app converts control ↔ on-curve anchor
  (`procedural.link_control` / `link_anchor`), so the arrow can never drift
  off the curve.
- **Selection visuals revamp (2026-12-09)**: the single BoxHelper-style yellow
  AABB wireframe is **retired** for topics, filler cubes and assets — it also
  never responded to Shift-picks (the extra picks lived only in the link
  buffer, invisible in the viewport). Selection now draws the way Blender
  does: a solid silhouette mask (R active / G additional) stroked in the
  post chain with a constant-width screen-space border
  (`viewport_outline.py` + `FRAG_SEL_OUTLINE`); every buffered pick outlines,
  active bright yellow, extras orange. An inverted-hull hull rim was tried
  first and **retired the same day**: on multi-part archviz GLBs every inner
  shell/card got its own rim, world-space thickness scaled badly with zoom,
  and boxes don't rim at all (no contour band). Two mask-pass facts worth
  knowing: part VAOs MUST bind the payload index buffer (position alone is a
  vertex table — un-indexed draws connect consecutive vertices into garbage
  lines), the mask texture MUST clamp (not repeat) at S/T — the stroke
  samples ±stroke-width offsets, and REPEAT wrap copies a touching-edge
  silhouette's dilation ring onto the OPPOSITE viewport border (a phantom
  yellow line hugging the frame) — and the pass may not touch the global
  blend func (see the `copy_framebuffer` quirk below). Link arrows
  intentionally keep a small wire box.
- **`copy_framebuffer` leaves GL state behind (quirk, 2026-12-09)**: the
  present-blit at the end of `paintGL` runs with blending enabled and the
  depth test disabled — every following frame therefore starts with
  `GL_BLEND` ON. That is invisible as long as the blend FUNCTION stays at its
  default `SRC_ALPHA/ONE_MINUS_SRC_ALPHA` and every shader writes alpha 1
  (which they do). The selection-mask pass must therefore NOT install an
  additive blend func — it leaks into every scene pass and makes the whole
  viewport ghostly. The mask is drawn un-blended (per-channel slots,
  last-writer-wins where silhouettes overlap) for exactly this reason.
- **Retired**: the 3D floating radial widget (half-disc splash + 6 icon
  buttons) was removed in **D26** — its functions remain on keys (`l`, `c`,
  `t`) and the menu bar. Its layout/pick math is kept tested in
  `mindmap.render.widget` for a future UI. The header's "MindMap Example"
  title label was replaced (2026-12-06) by the scene navigation pills
  (§6.11); the native window title is unchanged.
- **Splat quirks & gaps (§7.1)**: splats never write depth, so splat-vs-splat
  ordering across DIFFERENT captures follows node centroids (one instanced
  pass each) — deeply interpenetrating clouds can sort imperfectly; splats
  cast no SAO onto OTHER objects (they receive none, via the coverage
  attachment, but the AO depth pass stays opaque-only); the selection stroke
  on a splat is its AABB box, not a snug silhouette; the HTML viewer export
  SKIPS splat entries (the static viewer has no splat renderer yet — models,
  text and images still export); the GL 4.3 compute sorter is used when the
  driver provides it, otherwise a CPU bucket sort gates on camera movement
  (~15 ms at 1M splats — big captures stay interactive but re-sort less
  often below 4.3). Legacy 16-byte `.splat`
  files carry no shape data and render as uniform tiny spheres.
- **moderngl texture dtypes (trap, 2026-12-13)**: `dtype="u1"` is an INTEGER
  GPU texture (R8UI/RGBA8UI) — a `sampler2D` reads it as **0** (you would need
  `usampler2D`); `dtype="f1"` is the UNORM byte texture that samples as float.
  The splat-coverage attachment shipped once as u1 and the SAO-fade silently
  no-op'd. Rules of thumb: CPU-readable ≠ shader-readable; gate new render
  targets with a shader-sampling test, never a `tex.read()` test.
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
| Exe packaging: spec, launcher, icon, build script | `packaging/` (`mindmapapp.spec`, `launcher.py`, `version.txt`), `scripts/build_exe.ps1`, `scripts/make_icon.py` |
| Window shell, popups, actions | `src/mindmap/app/window.py` (+ popup glue `color_popup.py`, `text_popup.py`) |
| Scene Outliner dock (element tree, float/dock/maximize) | `src/mindmap/app/outliner.py` |
| Menu bar + controls sheet | `src/mindmap/app/menubar.py` |
| Keyboard registry | `src/mindmap/app/keymap.py` |
| Mouse, picking, selection | `src/mindmap/app/viewport.py`, `viewport_pick.py` |
| Selection stroke (silhouette mask + post edge) | `src/mindmap/app/viewport_outline.py`, `app/shaders.py` (`FRAG_SEL_OUTLINE`), `viewport_postfx.py` |
| Link curves + draggable arrow anchors | `src/mindmap/render/procedural.py` (`link_anchor`), `src/mindmap/render/sceneops.py` (`LinkHelperAdapter`), `viewport_paint.py` (`_rebuild_dynamic`) |
| Edits: add/delete/duplicate, **links**, tours, camera api | `src/mindmap/app/viewport_actions.py` |
| Sub-scenes (`o`): seed, folder naming, link persistence | `src/mindmap/app/subscene.py` |
| HTML viewer export: scenes/assets/textures packing, payload, viewer | `src/mindmap/htmlexport/` (`collect.py`, `build.py`, `bake.py`, `pack.py`, `style.py` + `static/*.js`), GUI glue `src/mindmap/app/export_html.py`, CLI `--export-html` / `MINDMAP_EXPORT` |
| Image attachments: uid store, sidecar tags, search | `src/mindmap/images.py` (Qt-free), `src/mindmap/app/images_ui.py` |
| Image Gallery window: filter, thumbnails, tag chips | `src/mindmap/app/gallery.py`, `src/mindmap/app/gallery_tags.py` |
| Gallery zoom/pan canvas, attach tag dialog | `src/mindmap/app/image_canvas.py`, `app/dialogs.py` (`AttachImagesDialog`) |
| Scene back/home/forward history + header pills (§6.11) | `src/mindmap/app/scenenav.py` |
| Undo/redo snapshots | `src/mindmap/app/history.py` |
| GLB pipeline | `src/mindmap/app/viewport_assets.py`, `src/mindmap/assets/` |
| Gaussian splats: decode / sort / GPU draw / scene pass | `src/mindmap/assets/splat.py`, `src/mindmap/render/splatsort.py` (CPU oracle), `src/mindmap/render/splatsort_gpu.py` (GL 4.3 compute), `src/mindmap/render/splatgpu.py`, `src/mindmap/app/viewport_splats.py`, shaders in `app/shaders.py` (`VERT_SPLAT`/`FRAG_SPLAT`); spike `scripts/diag_splat_standalone.py`, bench `scripts/bench_splat_sort.py` |
| Scene codec (`scene.json`) | `src/mindmap/io/scene_json.py` |
| Staged loading + progress wheel | `src/mindmap/app/loading.py` |
| Camera, tweens, gizmo, SAO, text geometry | `src/mindmap/render/` |
| Tuning constants | `src/mindmap/spec_constants.py` |
| Historical web spec | `docs/parity-spec.md` |

# MindMap App — Reverse-Engineered Specification
*(Source: https://1stopai.co.nz/sandbox2 "MindMap Example" — recovered 2026-12-03 by static analysis of deployed JS bundles + live behavioral verification. This spec is the contract for the Python 1:1 re-implementation.)*

> **⚠ STATUS 2026-12-04 (D25): the parity constraint between this app and the web app was lifted by user request.** This document is now a *historical recovery record*, not an enforced contract; the app intentionally diverges (native menu bar replacing the blue FAB rail, middle-mouse up/down pan, `+`/`-` gizmo-size shortcuts, Ctrl-chord menu keys). The compat corpus/tests keep file-format compatibility with web `scene.json`.

---

## 1. What the app is

A **3D spatial mind-map** rendered in a full-width WebGL canvas (three.js). Visual theme: black "digital city" void with exponential fog, an infinite glowing grid floor, random skyline filler cubes, mind-map **topics as colored blocks with extruded 3D beveled text labels**, connected by **yellow curved lines with 3D arrow cones**, edited through Blender-like keyboard shortcuts + a transform gizmo + a camera that flies between nodes.

Scope boundaries:
- **In scope:** everything on the `/sandbox2` page — the `app-mind-map` component, its header, side buttons, modals, 3D interaction, and `scene.json` persistence.
- **Out of scope:** the surrounding OneStopAI Ionic site (Firebase auth, Stripe, marketing pages, the separate Gaussian-splat viewer that shares the bundle).
- **Latent/unwired:** `exportUSDZ()` / `loadUSDZ()` (USDZ export to `asset.usdz`, USDZ import from a fixed Firebase URL) exist in code but are not wired to the page UI. Optional parity items.

Architecture of the original (for reference): Angular/Ionic component; `WebGLRenderer(antialias:true)` at `devicePixelRatio`; scene runs inside an `EffectComposer` post chain; single global `keydown` handler on `document`; raycasting for all picking; custom Tween (Exponential.InOut easing) for all camera motion.

---

## 2. World / scene constants (exact values)

| Item | Value |
|---|---|
| Canvas | `window.innerWidth × (innerHeight − 62)` (62 px = header offset); width 100%, `heightOffset=62` used in pointer NDC math |
| Background | Black `#000000` |
| Fog | Exponential² fog, black, **density 0.002** |
| Camera | Perspective **fov 60**, near **1**, far **1000**, initial position **(0, 200, −400)**, looking at origin |
| Light A | DirectionalLight, color **pure blue (0,0,1)**, intensity **3**, position **(0, 1500, 1000)**, `castShadow=true`, shadow map **2048×2048** |
| Light B | DirectionalLight, color **0x002288** (decimal 8840), intensity **3**, position **(−1,−1,−1)** |
| Light C | AmbientLight **0x555555** (decimal 5592405) |
| Light D | PointLight, grey **(0.5,0.5,0.5)**, intensity **550**, distance **400**, decay **0.9**, position **(0, 200, 200)** |
| Floor | Plane (translated +0.5 y), scale **(1e5, 2, 1e5)**, name `"Ground"`, `MeshStandardMaterial{color 0xBCBCBC, roughness 0.4, metalness 0.1, map: grid.jpg}`, texture `repeat (2048, 8192)`, mirrored-repeat wrap, max anisotropy; cast + receive shadow flags true |
| Fillers | 3 clusters × **500 boxes**: footprint 20×20, height `80·rand+10` (10–90), `x ∈ [−800, 800]`, `z ∈ [−800+800·g, 800·g+800]` with `g ∈ {0, 1.9, 3.8}`; colors `(0.73,0.73,0.73)`, `(1,2,0)`, `(2,0,0)` (values >1 are NOT clamped — keep as-is); material roughness 0.4, metalness 0.1; positions persisted in save files |
| Selection outline | **BoxHelper, yellow 0xFFFF00**, tone-mapped false |
| Insertion marker | Axis helper (3 colored XYZ lines/arrows, size **80**), name `"HELPER_axis"`, starts at origin; moves on ground double-click |
| Link line | CatmullRom curve through [start, mid+10y, end], **20 segments**, `LineBasicMaterial yellow` |
| Link arrow | Cone(1,2,10) translated +2.5y, merged with Cylinder(0.4,0.6,3,10), `MeshBasicMaterial yellow`, geometry rotated X+90°, **scale (5,5,5)**, placed at curve midpoint +10y, `lookAt` toward end point; name prefix `"HELPER_"` |
| Topic text | `TextGeometry`-style: helvetiker_bold typeface, **curveSegments 12, bevelThickness 2, bevelSize 5, bevelEnabled**, rotated **Y by π**, scaled **0.1**, centered over box top, attached as child of topic box; `MeshStandardMaterial{color = topic color, flatShading:false}` |
| Topic light | PointLight (topic color), intensity **10**, distance **200**, decay **0**, offset **(0, +130, −50)** from topic pos, starts `visible=false` (see quirk §7.3) |
| Topic box | Box (unit, pre-translated), scale from `scaleList`, position y **−20** below topic y, `MeshStandardMaterial{color}`, cast/receive shadow flags true; `onBeforeRender` sets own `name="true"` |
| Post chain | EffectComposer → RenderPass → **SAO pass** `{saoIntensity 0.009, saoBias −0.122, saoScale 3.78, saoBlurRadius 8, saoKernelRadius 12.87, output Default}` (enabled at start) → output pass. Composer resized on window resize |
| Animated shader ("m") | Custom ShaderMaterial, uniform `u_time` += 0.01/frame; red rect blob + green rect blob orbiting `center=(cos t·0.5, sin t·0.5)` via `step()` SDF; polygonOffset applied; replaces box+text material of a topic |
| Default topic creation | position `[0,70,0]` (x,z replaced by axis-helper x,z when 0), scale `[50,100,50]` |
| Camera home | position **(0,200,−400)**, target **(0,0,0)**; 1000 ms Exponential.InOut tween |
| Fly-to offset | camera goes to `center + (0, +100, −200)`, 1000–1500 ms Exponential.InOut (tween on both camera position and orbit target) |

---

## 3. UI surface

### 3.1 Header toolbar (title: "MindMap Example")
| Button | Action |
|---|---|
| SHADOW TOGGLE | Toggle `composer.passes[1].enabled` — i.e. **the SAO ambient-occlusion pass** (not shadow maps; shadow maps are never actually enabled in three's renderer) |
| ADD TOPIC | Open input modal (§3.3) → `uiAddTopic(pos[0,70,0], scale[50,100,50], colorRGB, addLight, title)` |
| SAVE | `saveScene()` → serialize + download `scene.json` (§5) |
| LOAD | `loadScene()` → `<input type=file accept=json>` → full rebuild (§5.2) |

### 3.2 Right-side FAB rail (top→bottom)
| Icon | Action | State coloring |
|---|---|---|
| 🏠 home (ionicon) | `camToHome()` tween | — |
| 🧊 `fas cube` | `showLinkHelpersToggle()` — show/hide all link arrow cones (start: visible) | — |
| ➤ `fas arrow-pointer` | `selectModeToggle()` — enable/disable gizmo + floating widget | grey when edit mode OFF |
| ⬇ `fas person-arrow-down-to-line` | `screenPanToggle()` — `controls.screenSpacePanning` | grey when screen-space ON |

### 3.3 Add-Topic modal (`app-input-modal`, title "Add Topic", accept "Ok")
Fields: `textArea "Title:"` (default "Enter a title for your topic"), `color` (default #000000), `checkbox "Add Light?"` (default true), `range "Light Intensity" 1–10` (default 1).
**Quirk:** the intensity range is collected but **never passed** to `uiAddTopic` — topic lights are always intensity 10. (Replicate literally or fix; decision recorded in §8.)

### 3.4 Text popup (`#textInputDiv`, slides in from left, x = −337 px ↔ 336 px)
Single `ion-textarea`. `keyup` handler: **Ctrl+Enter** commits:
- selection is a topic → `editText(value)` (rebuild text geometry, keep box transform, update message in save data);
- selection is NOT a topic (e.g. fresh start / ground) → `addTopicByKeyboard()`: delete current selected cube, create new topic at `selectedPos + (0,20,0)` with selected scale, random color `(r,g,b ∈ [0,1])`, `addLight=true`, message = typed text, attach gizmo.

### 3.5 Color popup (`#colorInputDiv`, slides in, 3 rows + Apply/Cancel)
Rows: **Light / Text / Box** — each an ion-button whose background is the current color, click opens a popover color picker (hue slider + saturation/lightness square + presets, hex output). Live `handleColor(hex, which)` sets light/text/box material color. **Apply** stores `textHexColorOverride/boxHexColorOverride/lightHexColorOverride` into the topic's save data and closes; **Cancel** restores colors from the overrides. Opening color panel also flips select mode (toggle) to detach gizmo focus.

### 3.6 3D floating radial widget (billboarded, follows selection)
- Half-disc splash: `CircleGeometry(50, 25, 0, π)`, black 0.95 opacity, name `HELPER_splash`, positioned above-behind selection bbox, `lookAt(camera)` every update; opens with scale tween (x 0.8) + opacity fade.
- 6 icon buttons fanned on an arc (center (0,9,0), radius 30, 45° steps, `depthTest=false`):
  | Button | Name | functionToRun |
  |---|---|---|
  | ⚙ settings (`settingsIcon_diff.png`) | `BTN_Settings` | `showButtons()` — fan out the radial menu (tween) |
  | 💡 light (`lightIcon.png`) | `BTN_Light` | `toggleLightForTopic()`; icon turns dark-grey when off. Only visible when selection is a topic |
  | 🎨 color (`colorPallette.png`) | `BTN_Color` | `showColorPopup()` |
  | 🔤 typography (`typographyIcon.png`) | `BTN_Typography` | **STUB** — `console.log` only in original |
  | 📐 dimensions (`dimensions.png`) | `BTN_Dimension` | **STUB** — console.log only |
  | ↩ back (`backButton.png`) | `BTN_Back` | **STUB** — console.log only |
- Menu collapse tweens settings button back to bbox corner and fades menu out.

---

## 4. Keyboard shortcuts (global `document.keydown`; suppressed while a popup is open, `showText=true`)

| Key | Condition | Action |
|---|---|---|
| `w` | any | Enable gizmo + make visible + mode **translate** |
| `e` | any | Enable gizmo + mode **rotate** |
| `r` | any | Enable gizmo + mode **scale** |
| `q` | any | Enable gizmo + toggle transform space **local⇄world** |
| `d` | gizmo enabled; selection is NOT a text mesh | **Duplicate** selected cube (copy position/rotation/scale in its filler set), detach gizmo, attach to the copy |
| `Delete` | any | **Delete** selected cube (removes from scene + filler list) |
| `s` | any | Toggle **select/edit mode** (gizmo + floating widget visibility) |
| `f` | a selection exists | **Focus**: fly camera to selection bbox center (records pose) |
| `l` | 1 node in `nodesSelected` | Toggle that topic's light; update widget |
| `l` | 2 nodes in `nodesSelected` | **Create link** between those two topics (both `getTopicFromObject` must succeed) |
| `c` | gizmo enabled | Open **color popup** |
| `t` | gizmo enabled | Open **text popup** (focus + clear textarea) |
| `m` | selection is a topic | Apply **animated shader** (u_time) to topic's text + box materials |
| `PageDown` | selected topic has links | `childViewIndex −= 1` (wrap), fly to `links[idx].end.topicBox.position`, 1 s, no pose record; remembers last key was PageDown |
| `PageUp` | selected topic has links | If previous key was PageDown: `childViewIndex += 1` (wrap), fly, **then index += 1 extra** (original off-by-one — see quirks §7.2) |
| `[` | any | Step **camera pose history backwards** (wraps); fly 1 s. ⚠ crashes if pressed before any pose recorded (§7.1) |
| `]` | any | Step **camera pose history forwards** (wraps) |
| `Ctrl+Enter` | text popup open | Commit text edit / create topic via keyboard path |
| (arrows) | — | **Not bound** in the mind map app (OrbitControls key pan exists in three but `listenToKeyEvents` is never called) |

## 4.1 Mouse / touch / pointer

| Input | Action |
|---|---|
| Left-click on canvas (edit mode on) | mousedown: first raycast hit becomes tentative `selected` (only if none). mouseup: re-raycast → if `BTN_*` → run its `functionToRun`; if `HELPER_*` → run child's `functionToRun` if any (link arrows have none → no-op); if `Ground` → stop; else select object, gizmo `attach`, widget update. Re-click same object re-attaches (no-op) |
| Shift + left-click | Push hit object onto `nodesSelected` **multi-select** (used by `l` to link two topics) |
| Double-click on object | Compute bbox center → move axis-helper to center → `zoomCameraToCenter(center, 1500 ms, record pose)` |
| Double-click on Ground | Helper to `hit + (0,0.5,0)`; fly target = `hit + (0,100,0)`-ish (c.x/c.z = hit, c.y = hit.y+100), 1500 ms, records pose |
| Left-drag (camera) | **PAN** (screen-space panning OFF by default → pans along world horizontal plane) |
| Right-drag | **ORBIT / ROTATE** |
| Middle-drag | **DOLLY** |
| Wheel | **ZOOM/DOLLY** (`passive:false`) |
| Touch 1-finger | **PAN** |
| Touch 2-finger | **DOLLY + ROTATE** |
| Gizmo drag | Orbit auto-disabled while dragging (`dragging-changed`); on drag START: linked end topic boxes + link arrow helpers get **re-parented (attached) under the dragged box** so they follow transforms; on drag END: children detached, world matrices decomposed back to position/quaternion/scale, arrow scale reset (5,5,5), link curves updated |

### 4.2 Camera controller config (custom OrbitControls subclass)
```
enableDamping      = true   dampingFactor = 0.05
screenSpacePanning = false  (FAB toggles)
minDistance = 100   maxDistance = 800   maxPolarAngle = π/2 (never below floor)
mouseButtons: LEFT=PAN  MIDDLE=DOLLY  RIGHT=ROTATE
touches:      ONE=PAN   TWO=DOLLY+ROTATE
keys/zoomToCursor/autoRotate: three defaults (pan-on-arrows never activated)
```
Programmatic camera moves are tweens with **Exponential.InOut** easing on both `controls.target` and `camera.position` simultaneously; camera settles at `target + (0, 100, −200)`.

---

## 5. Persistence — `scene.json` (compatibility contract)

### 5.1 Save (download, `JSON.stringify(..., 4 spaces)`)
```jsonc
{
  "camera":  { "position": {"x":…,"y":…,"z":…}, "rotation": {"_x":…,"_y":…,"_z":…,"_order":"XYZ",…} },
  "target":  { "position": {"x":…,"y":…,"z":…} },              // orbit target
  "topics": [ {
      "uid": "<topicBox uuid>",
      "posList": [x,y,z], "colorList": [r,g,b], "scaleList": [sx,sy,sz],
      "message": "Topic 1\nEdited Stuff", "addLight": true,
      "topicBox": {
        "position": {"x":…,"y":…,"z":…}, "rotation": {"_x":…,"_y":…,"_z":…},
        "boxHexColorOverride": "#ff0000",
        "textHexColorOverride": "#ff0000",
        "lightHexColorOverride": "#ff0000"
      },
      "textMesh": { "position": {"x":…,"y":…,"z":…} },
      "light":    { "intensity": 10, "enabled": true },         // = !overrideTurnOff
      "links":    [ { "parent": "<uuid>", "child": "<uuid>",
                      "helperPosition": {"x":…,"y":…,"z":…} } ] // outgoing links only (start==topic)
  } ],
  "fillers": [ { "gridPoint": 0, "colors": [r,g,b],
                 "cubes": [ {"position":[x,y,z], "scale":[x,y,z], "rotation":[x,y,z]} ×500 ] } ]
}
```

### 5.2 Load (file picker → rebuild)
Detach gizmo → `scene.clear()` (wipes EVERYTHING) → re-add camera, gizmo, axis-helper, widget helper/settings/splash meshes → `setupWorld()` (resize handler re-bind) + `addFloor()` → restore `camera.position/rotation` + `controls.target` → recreate fillers (`loadCubes`) → recreate topics (`new Topic(scene, mindMap, loadingSettings)` + `addTopic()`) → recreate links from saved `parent/child` uuids, restore helper position, `updateLine(true)`. Color/rotation/light-enabled restored via `updateFromJSON()`.

---

## 6. Default example content (boot scene)

- 3 filler clusters (§2).
- 4 topics:
  | Name | Color (r,g,b) | Position | Scale | Light? |
  |---|---|---|---|---|
  | "Topic 1\nEdited Stuff" (created as "Topic 1\nGreat Stuff" then edited) | (1,0,0) red | (−100, 70, −190) | (50,100,50) | yes |
  | "SubTopic 1" | (0.5,0,0) dark red | (−100, 30, −200) | (45,50,50) | no |
  | "Topic 2\nComponents" | (0,1,0) green | (200, 70, −190) | (50,100,50) | yes |
  | "Topic 3\nSecurity" | (0.5,0.9,1) light blue | (150, 70, 190) | (50,100,50) | yes |
- 2 links: Topic1↔Topic3, Topic1↔Topic2. Multi-line message → two stacked text meshes behavior (label wraps as drawn by TextGeometry line splits).
- Also present: `addSpecialCube()` loads `cube.gltf` recolored pure green (referenced but not called on this page).

---

## 7. Quirks & details to replicate deliberately (or consciously fix)

1. **`[` / `]` with empty pose list** → `cameraPoses[-1]` → TypeError in original. Guard or mimic.
2. **PageUp tour** increments `childViewIndex` twice in the PageDown→PageUp sequence (off-by-one in original).
3. **Per-topic light render trick:** every frame: mark all topic boxes `name="false"` → render composer → topic light `visible = (box rendered last frame) && !overrideTurnOff` (each box's `onBeforeRender` sets its name "true"). Net behavior: topic light follows the user toggle and is off when its box isn't drawn. Simplest faithful port = light visible unless user-toggled off.
4. **`d`-duplicate and `Delete`** search the *filler* cube lists for the selected object — so duplicates land in the cluster that contained the original.
5. `uiAddTopic` replaces a `0` in x/z with the axis-helper position — placing at world x=0 or z=0 is indistinguishable from "auto-place" (original limitation).
6. ADD TOPIC modal: intensity slider unused (§3.3).
7. Popup state also gates keys (`showText`); color popup opening toggles select mode off (gizmo hides while picking colors).
8. New-topic keyboard path (`t` → Ctrl+Enter w/o topic) **deletes** whatever was selected first.
9. Text meshes: box is at topic y **−20**; light at y **+130**, z **−50**; text child scaled 0.1 rotated π.
10. Original logs "Edited Text", "Back Button", etc. to console — parity irrelevant, but stubs are documented as stubs.
11. Renderer shadow maps: `castShadow/receiveShadow` flags set everywhere but `renderer.shadowMap.enabled` never turned on → **no true cast shadows render**; "SHADOW TOGGLE" is purely the SAO effect. The Python port should replicate the same look (AO, not shadow maps) unless upgraded consciously.

## 8. Open decisions (deferred — stack choice pending)
- Parity path: (A) PySide6 + embedded three.js view — guaranteed visual parity; (B) pure-native PyOpenGL/moderngl engine — no web runtime; (C) PyVista/VTK — fast, approximate.
- Whether to fix or faithfully reproduce quirks §7.1/7.2/7.5/3.3.
- Whether to expose latent USDZ export (§1) in the Python UI.

## 9. Verification checklist for the implementation
- [ ] Boot scene screenshots match original at same camera pose (all 4 topics, links, fillers, fog, AO look)
- [ ] Every key in §4 performs the §4 action from a fresh start (with a selected topic)
- [ ] Mouse map §4.1/§4.2 incl. left=pan/right=orbit, damping feel, 100/800 clamps, polar clamp
- [ ] Fly-to durations & easing (Exponential.InOut 1000/1500 ms) perceptually identical
- [ ] Save file loads back identically; original web app can load the Python app's `scene.json` AND Python app can load files saved by the web app (byte-compatible schema)
- [ ] Shadow (SAO) toggle matches on/off appearance at §2 params
- [ ] Multi-select link creation (`Shift+click` ×2 → `l`)
- [ ] Gizmo drag moves child topics and curves live (§4.1 last row)

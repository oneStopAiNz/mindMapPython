# Scene trigger action examples (§6.20)

Copy-paste recipes for the **Actions (JSON)** box of *Edit ▸ Scene Triggers…*
(or straight into the scene file's `"triggers"` list). All `file`/`path`
values resolve **relative to the scene file's folder**; absolute paths work
too. A rule may carry any number of actions — they run in order.

Every action: `{"action": "<name>", …}` with names
`set_attr` · `load_snapshot` · `ambient` · `sfx`.

## set_attr — restyle a node (undoable, `Ctrl+Z` brings the old look back)

`target` is a node's **uid or its exact label text** (asset name for GLB/splat
nodes). The node you click in the scene shows its label in the text popup —
just type that same text.

```json
[{"action": "set_attr", "target": "Dragon", "attr": "color", "value": "#ff2200"}]
```

Flavour variants and the full attribute list:

```json
[
 {"action": "set_attr", "target": "drgn", "attr": "text_color",  "value": "#ffe066"},
 {"action": "set_attr", "target": "drgn", "attr": "light_color", "value": [1.0, 0.25, 0.1]},
 {"action": "set_attr", "target": "drgn", "attr": "glitch",      "value": true},
 {"action": "set_attr", "target": "drgn", "attr": "message",     "value": "THE DRAGON WAKES"},
 {"action": "set_attr", "target": "drgn", "attr": "pos",         "value": [0, 40, 220]},
 {"action": "set_attr", "target": "drgn", "attr": "scale",       "value": [80, 160, 80]},
 {"action": "set_attr", "target": "drgn", "attr": "light_off",   "value": false},
 {"action": "set_attr", "target": "drgn", "attr": "text_size",   "value": 1.6}
]
```

Attributes also available on **assets/splats** (by name):
`visible`, `brightness`, `gamma`, `contrast`, `saturation`, `has_light`,
`light_off`, `message`, `color`.

## load_snapshot — play the next clip (chains like an in-game cutscene)

The PNG is the camera selector (its `MindMapCamera` chunk), the **sibling
video with the same stem** plays automatically — exactly what F8 does, minus
the dialog.

```json
[{"action": "load_snapshot", "path": "shots/beast.png"}]
```

Chain pattern: rule A on `overlay.closed` of `intro.mp4` loads
`beast.png`; its own clip ending triggers rule B… guard loops with
`"once": true` or a `cooldown_ms`.

## ambient — looping background track (one channel, crossfaded)

```json
[{"action": "ambient", "file": "audio/forest.ogg", "volume": 0.6, "fade_ms": 1500}]
```

`volume` 0..1, `fade_ms` = how long the swap takes. Empty file = stop it:

```json
[{"action": "ambient", "file": "", "fade_ms": 800}]
```

## sfx — one-shot sound effect

```json
[{"action": "sfx", "file": "audio/roar.ogg", "volume": 1.0}]
```

Pool of 4 simultaneous voices (the oldest recycles if you spam it).

## Worked examples (whole rules)

**After the intro video finishes: wake the dragon, roar, start the cave drone**

```json
{"uid": "intro", "name": "wake the dragon", "enabled": true,
 "on": {"event": "overlay.closed", "video": "intro.mp4"},
 "do": [
   {"action": "set_attr", "target": "Dragon", "attr": "color", "value": "#ff2200"},
   {"action": "set_attr", "target": "Dragon", "attr": "glitch", "value": true},
   {"action": "sfx", "file": "audio/roar.ogg", "volume": 1.0},
   {"action": "ambient", "file": "audio/cave-drone.ogg", "volume": 0.5, "fade_ms": 2500}
 ],
 "once": true, "cooldown_ms": 0}
```

**Forest ambience when you walk into the glade** — add the zone in the dialog
(*Add zone* → *From camera* → *From view*), or by hand:

```json
{"uid": "glade-in", "name": "forest in", "enabled": true,
 "on": {"event": "zone",
        "bbox": {"min": [-120, -20, 40], "max": [120, 140, 280]},
        "facing": {"azimuth_deg": 90, "tolerance_deg": 45},
        "dwell_ms": 400, "exit": false},
 "do": [{"action": "ambient", "file": "audio/forest.ogg", "volume": 0.6}],
 "cooldown_ms": 5000}
```

…and its counterpart **silence on exit** (`"exit": true`, same bbox, stops the
loop):

```json
{"uid": "glade-out", "name": "forest out", "enabled": true,
 "on": {"event": "zone",
        "bbox": {"min": [-120, -20, 40], "max": [120, 140, 280]},
        "dwell_ms": 0, "exit": true},
 "do": [{"action": "ambient", "file": "", "fade_ms": 800}]}
```

**Next snapshot starts when you approach the statue and look at it**
(azimuth: 0 = toward −Z, CCW-positive; use *From view* to capture it):

```json
{"uid": "statue", "on": {"event": "zone",
  "bbox": {"min": [40, -40, -60], "max": [160, 120, 60]},
  "facing": {"azimuth_deg": 270, "tolerance_deg": 25},
  "dwell_ms": 600},
 "do": [{"action": "load_snapshot", "path": "shots/statue-gate.png"}],
 "once": true}
```

## Click events + `when` gates (§6.20b, 2026-12-25)

Two new events — **`click.object`** (a GAME-MODE left-click landed on a topic
or asset) and **`click.zone`** (a click hit a zone **box face while the camera
is outside the box** — an invisible button). Both accept an optional
`"target"` subject filter (uid / label / zone uid, substring-lenient,
`"*"`/absent = any). A click.zone rule may instead carry its **own `bbox`** —
then its box IS the button (the dialog's *Add button* parks one at the camera).

Rules may also list `"when"` gates: every entry must hold at the fire moment,
or the fire is skipped **without consuming** `once`/cooldown (an enter-zone
rule stays armed and fires later in the visit when the gate opens — its box
previews **violet** meanwhile). Kinds: `{"cond": "rule_fired", "rule": uid,
"want": true|false}` (sequencing) and `{"cond": "attr", "target": uid|label,
"attr": …, "op": "==|!=|<|<=|>|>=", "value": …}` (live node state; colours
compare in any spelling, `#f00` ≡ `[1,0,0]`).

> Everything here plays in **GAME MODE only** (File ▸ Game Mode / `F6`,
> §6.22): entering the mode arms the rules and feeds `scene.loaded`, so the
> flip itself is press-start.

**An actual button — click the plinth to light the brazier:**

```json
{"uid": "plinth", "name": "plinth button", "enabled": true,
 "on": {"event": "click.zone",
        "bbox": {"min": [180, -20, 30], "max": [220, 40, 70]}},
 "do": [
   {"action": "set_attr", "target": "Brazier", "attr": "light_off", "value": false},
   {"action": "sfx", "file": "audio/whoosh.ogg", "volume": 0.9}],
 "once": true}
```

**A listener on someone else's box** — clicking the plinth ALSO starts the
cave drone (no own bbox; the `glow-gate` rule below never fires before it):

```json
{"uid": "plinth-ambience", "on": {"event": "click.zone", "target": "plinth"},
 "do": [{"action": "ambient", "file": "audio/cave-drone.ogg", "volume": 0.45}]}
```

**Click an object as a puzzle piece** — find the dragon's eye:

```json
{"uid": "eye", "on": {"event": "click.object", "target": "Dragon"},
 "when": [{"cond": "rule_fired", "rule": "plinth"}],
 "do": [{"action": "load_snapshot", "path": "shots/eye-revealed.png"}],
 "once": true}
```

**A door only opens while the lantern is visible** (attribute gate):

```json
{"uid": "glow-gate", "on": {"event": "zone",
  "bbox": {"min": [-40, -10, -200], "max": [40, 90, -120]}, "dwell_ms": 200},
 "when": [{"cond": "attr", "target": "Lantern", "attr": "visible",
           "op": "==", "value": true}],
 "do": [{"action": "set_attr", "target": "Gate", "attr": "visible",
         "value": false}]}
```

**Sequence: NOT lit yet = refuse** (a trap that only disarms after the
brazier rule ran):

```json
{"when": [{"cond": "rule_fired", "rule": "plinth", "want": false}],
 "do": [{"action": "sfx", "file": "audio/darts.ogg"}]}
```

## Notes

- Events: `overlay.closed` fires only on **natural end** of playback;
  `overlay.started` when the fade completes; `scene.loaded` once per load (and
  once per GAME MODE entry — the F6 flip feeds it, §6.22) — handy for intro
  ambience or default colours:
  `[{"action": "set_attr", "target": "Gate", "attr": "visible", "value": false}]`
  … plus `click.object` / `click.zone` (§6.20b above).
- Anything malformed is dropped at load (`norm_triggers`), the dialog
  rejects it at Apply — a scene can never crash on its own rules.
- Zone preview: `F7` (or just having the dialog open); watch cyan → amber →
  green → red while walking the box in `/` mode — and violet when a `when`
  gate is holding an otherwise-ready visit back.
- Audio: `MINDMAP_NO_SOUND=1` makes every scene fully silent without
  touching the rules.

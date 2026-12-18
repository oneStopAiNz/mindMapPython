# scene.json contract (what the generator must never break)

Source of truth: `src/mindmap/io/scene_json.py` (codec) and
`src/mindmap/app/subscene.py` (portal semantics). This page is the summary an
agent needs; if it ever disagrees with the code, the code wins — fix this page.

## Top level (frozen key ORDER)

```jsonc
{
  "fillers": [],            // [] is FINE: loader heals absent/empty fillers into
                            // the 3x500 skyline (D21/D22)
  "topics": [ /* per-topic, see below */ ],
  "camera": { "position": {"x":0,"y":200,"z":-400},
              "rotation": {"isEuler":true,"_x":0,"_y":0,"_z":0,"_order":"XYZ"} },
  "target": { "position": {"x":0,"y":0,"z":0} },
  "assets": [],             // additive-only, optional (omit when empty)
  "video": "path"           // additive-only, optional
}
```

File is `json.dumps(..., indent=4)`, UTF-8, no trailing newline required.
`assets` entries need `file`/`name`/`kind`/`uid` and must exist on disk —
the generator emits none.

## Topic (frozen key ORDER; `subscene`/`time` appended only when present)

```jsonc
{
  "posList": [x, y, z],               // spawn position, never updated on moves
  "colorList": [r, g, b],             // rgb 0..1 base colour
  "scaleList": [w, h, d],             // box size (boot topic: 50/100/50)
  "message": "label\ndetail",         // the 3D text; \n breaks lines
  "addLight": true,                   // topic point light on/off
  "textMesh": { "position": {"x","y","z"}, "size": 1.0,
                "offset": {...}, "rotation": {...} },
  "light": { "intensity": 10.0, "enabled": false },
                // QUIRK: 'enabled' == userData.overrideTurnOff == light OFF
                // (raw-inverted; encode_scene handles it — never author by hand)
  "topicBox": {
    "position": {"x","y","z"},        // TRUE transform = pos + (0,-20,0)
    "rotation": { "isEuler": true, "_x":0,"_y":0,"_z":0,"_order":"XYZ" },
    "lightHexColorOverride": "#rrggbb",   // all three overrides always present;
    "textHexColorOverride":  "#rrggbb",   // override WINS over colorList
    "boxHexColorOverride":   "#rrggbb"
  },
  "links": [ /* outgoing edges, ONLY on the START topic */
    { "parent": "<uid>", "child": "<uid>",
      "helperPosition": {"x","y","z"} }   // arrow anchor + curve control pt
  ],
  "uid": "unique-in-this-file",       // any string; app uses short slugs
  "subscene": "folder/Name.json"      // additive: 'o' portal, path RELATIVE to
                                      // THIS scene file's directory
}
```

`helperPosition` may be **absent** on load (decodes to auto-midpoint arrow) —
but `encode_scene` always writes a computed one, so generated files carry it.

## Sub-scene layout rule (must match `o`, or Back/Home history gets weird)

For a scene file `D/S.json`, a portal child named `N` goes to
`D/S/N.json` and the topic stores `"subscene": "S/N.json"`.
(Generalised: folder = scene file's stem, path stored posix-relative to the
scene's directory. `subscene_target()` in app/subscene.py.)

## Why the generator imports the codec instead of writing dicts

Byte-shape faithfulness is a 15-test round-trip contract
(`tests/compat/`); the web app loads files this app saves and vice versa.
Duplicating key order/inverted flags in a script invites silent drift, so
`build_thoughtmap.py` sys.path-inserts `src/` and calls the real
`encode_scene()` — stdlib-only imports, no Qt, works with any Python 3.10+.

## What the app does with a generated scene on load

- `--check` / CLI argument path: staged load + progress wheel.
- Empty `fillers` -> skyline regenerated; grid ground paints procedurally.
- Portal topics show as normal boxes; `o` (or double-click dive + `o` for
  already-linked = straight load) enters them; missing files are re-seeded
  with the basic setup ("(recreated)").
- Links render as yellow CatmullRom curves, arrows at midpoints, `Ctrl+L`
  toggles arrow visibility.
- Selection/undo/etc. behave identically to hand-made scenes — the format
  has no "generated" stigma.

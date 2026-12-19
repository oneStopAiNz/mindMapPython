# Thought spec — JSON format for `sessions/<slug>/spec.json`

The one file an agent writes. `build_thoughtmap.py` turns it into the full
scene set. It is also the durable record: next session, read it, extend it,
regenerate.

## Top level

```jsonc
{
  "session": "fix-splat-lod-crash",   // -> sessions/fix-splat-lod-crash/
  "lights": "all",                    // "all" (default) | "branches" | "none"
  "root": { /* node, see below */ }   // the session goal topic
}
```

## Node

Every node is an object; unknown keys are ignored.

```jsonc
{
  "label": "Chose CPU sorter fallback",   // REQUIRED — auto word-wrapped to
                                          // ~24-char lines -> 3D text
  "kind": "decision",                     // see table, default "thought"
  "detail": "GL < 4.3 cannot run the GPU prefix sum; capture still loads.",
                                          // optional sentence, wrapped ~30/line
  "id": "d3",                             // optional handle — REQUIRED on BOTH
  "links": ["d1"],                        //   endpoints of any extra edge below
  "scene": true,                          // optional: children move to their own
                                          // nested scene file; topic becomes a portal
  "children": [ /* nodes */ ]             // temporal / logical order = drawing order
}
```

`"links": [...]` declares extra OUTGOING edges from this node to nodes with
those ids — both endpoints must carry `"id"` and be expanded in the SAME scene.

### Kinds (topic colours, chosen for the dark neon world)

| kind        | colour    | means                                             |
|---|---|---|
| `goal`      | cyan      | the session objective (use once, at root)         |
| `lane`      | purple    | a parallel track: phase, workstream, or subagent  |
| `thought`   | blue      | one step of internal reasoning (default)          |
| `decision`  | amber     | a choice made — pair with rejected alternatives   |
| `action`    | green     | a tool call, edit, run, fetch                     |
| `finding`   | magenta   | information learned from the environment          |
| `risk`      | red       | danger, dead end, regression, doubt               |
| `question`  | lime      | open question left for the user / next session    |
| `outcome`   | white     | deliverable / verification evidence               |

## Semantics the generator guarantees

- Edges are **directed parent → child** yellow links, arrow anchors
  auto-centred (no `helperPosition` authored — the app fills them on save).
- A `scene: true` node appears in BOTH scenes: as a portal topic in the parent
  (with `subscene` set) and as the root topic of its own file. File layout
  mirrors the app's `o` behaviour exactly:
  `sessions/<slug>/<slug>.json` + `sessions/<slug>/<slug>/<Node>.json` + ...
  (folder named after the current scene's stem, path stored relative).
- Cross-links (`links`) only resolve inside one scene file — that's the app's
  model: a scene is a graph, sub-scenes are separate worlds.
- Topics are laid out as a tidy radial fan (leaf-count-proportional sectors,
  rings widening with depth), lit per `lights` mode.
- **Text is wrapped and backed**: messages word-wrap to ~24 chars (label) /
  ~30 (detail) up to 7 lines; the box is then sized from the wrapped block
  (6.2 wu/char, 11.6 wu/line from `render/textgeom.py` metrics) and the
  `textMesh.position` is pinned to the box-face centre, so the cube always
  fully backs its label.
- The box keeps the kind colour; the text gets a `textHexColorOverride` of
  near-white (`#eef3ff`) — the world's dim lights render coloured boxes much
  darker than their hex, so light text is the readable pair; only pale boxes
  (outcome white) get an **orange** (`#ff9100`) override instead of a dark
  colour, since fog-darkened pale boxes made near-black text unreadable.
- Every box gets **2% extra scale padding** beyond the text-fit size
  (`SCALE_PAD`), plus a **further 5% vertical-only** allowance (`V_PAD`) so
  labels breathe inside the backdrop; and topic point lights default ON for
  all topics (`"lights": "all"`).
- The viewport paints a **hard pool of 24 point lights**
  (`app/viewport_paint.py:_paint_topic_lights` — fixed uniform array, granted
  to the first lit topics in file order; the HTML export mirrors the cap).
  The generator therefore budgets: shallowest topics (root → lanes → deeper)
  win slots, losers are written with their light off, topics are stored
  breadth-first so the winners are also first in line, and a warning tells
  you to split dense lanes with `scene: true`.

## Worked example (condensed)

```json
{
  "session": "add-export-undo",
  "root": {
    "label": "Session: export undo", "kind": "goal",
    "children": [
      { "label": "Investigation", "kind": "lane", "children": [
        { "label": "history.py snapshot scope?", "kind": "thought", "id": "q1",
          "children": [
            { "label": "snapshots include links list", "kind": "finding", "id": "f1" } ] } ] },
      { "label": "Decisions", "kind": "lane", "children": [
        { "label": "Export = undoable op", "kind": "decision", "id": "d1",
          "detail": "no new history kind needed", "links": ["f1"],
          "children": [
            { "label": "Rejected: snapshot-free redo", "kind": "risk" } ] } ] },
      { "label": "RCA of the off-by-one", "kind": "lane", "scene": true,
        "children": [
          { "label": "saw double advance", "kind": "finding" },
          { "label": "PageDown handler re-entrant", "kind": "thought",
            "children": [ { "label": "guard + test", "kind": "action",
              "children": [ { "label": "test_sceneops green", "kind": "outcome" } ] } ] } ] },
      { "label": "Open questions", "kind": "lane", "children": [
        { "label": "Export on touch devices?", "kind": "question" } ] }
    ]
  }
}
```

The `scene: true` lane becomes `sessions/add-export-undo/add-export-undo/RCA-of-the-off-by-one.json`
— dive it in the app by selecting the portal topic and pressing `o`.

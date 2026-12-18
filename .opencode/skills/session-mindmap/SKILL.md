---
name: Session Mind Map
description: "Translate an agent's inner chain of thought — reasoning steps, decisions, execution lanes, findings, risks — into a navigable MindMapApp scene set under sessions/<session-title>/ at the repo root. Use when the user asks to visualize/map the thinking of this or a past session, or as a closing step of any significant session so every session leaves a visual reasoning record."
---

# Session Mind Map

Every session gets a **visual thinking record**: a mind-map scene tree the
MindMapApp can fly through — root topic = the session goal, purple **lanes** =
parallel tracks of execution (investigation, implementation, verification,
each subagent…), nested **sub-scenes** = deep reasoning chains that would
clutter the main view. Navigation is the app's native one: click a portal
topic, press `o`, dive; `Alt+Left` / `Alt+Home` come back.

All paths below are relative to this skill's directory.

## Workflow

1. **Reflect** on the session and extract the reasoning graph (see *What to
   capture* below). Be honest: include dead ends, rejected alternatives and
   open questions — that is the point of the record.
2. **Write the spec** to `<repo>/sessions/<session-slug>/spec.json`.
   Schema + a full worked example: `references/thought-spec.md`.
   The spec is the source of truth — later sessions extend it and re-run,
   they never edit the generated scene JSON.
3. **Generate** the scene set:
   ```powershell
   python .opencode/skills/session-mindmap/scripts/build_thoughtmap.py --spec sessions/<slug>/spec.json
   ```
   Any Python 3.10+ works (stdlib only). Add `--open` to launch the app
   immediately. Output lands in `sessions/<slug>/`: the main scene plus one
   JSON per nested scene, wired with `subscene` portal links the app
   understands (same layout its own `o` key produces, so Back/Home/Forward
   history works). Re-running regenerates the `<slug>/<slug>/` tree from the
   spec — idempotent, spec.json and viewer.html survive.
4. **Audit** the bytes against the app's frozen codec contract (key order,
   dangling links, missing portals, full decode→encode round-trip):
   ```powershell
   python .opencode/skills/session-mindmap/scripts/audit_scenes.py sessions/<slug>
   ```
   Non-zero exit = fix the spec and regenerate; never ship an unaudited map.
5. **Open** the main scene (the map is useless unread):
   ```powershell
   MindMapApp.exe sessions\<slug>\<slug>.json
   ```
   Exe resolution order: `$env:MINDMAP_EXE` → this skill's `bin\MindMapApp.exe`
   → repo-root `MindMapApp.exe` → newest `dist\MindMapApp-*-win64\` →
   `.venv\Scripts\python.exe -m mindmap.app.main`. If none exist, run
   `powershell .opencode/skills/session-mindmap/scripts/sync_exe.ps1`
   (build first with `.\scripts\build_exe.ps1` if needed).
   Optional shareable snapshot: `MindMapApp.exe <scene> --export-html sessions/<slug>/viewer.html`.
6. **Report** the folder path and the main scene path to the user.

## Skill layout

```
session-mindmap/
├── SKILL.md
├── bin/MindMapApp.exe            one-file app (git-ignored; refresh via sync_exe.ps1)
├── scripts/
│   ├── build_thoughtmap.py       spec.json -> sessions/<slug>/ scene set
│   ├── audit_scenes.py           codec-contract audit of a generated session
│   └── sync_exe.ps1              copy the newest repo/dist exe into bin/
└── references/
    ├── thought-spec.md           spec schema + worked example
    └── scene-format.md           the frozen scene.json contract
```

## What to capture

One root (`kind: "goal"`), then **lanes** (`kind: "lane"`) as its children —
typically: *Intent*, *Investigation*, *Decisions*, *Implementation*,
*Verification*, *Subagents*, *Risks*, *Outcomes*. Under each lane, chain the
actual steps in the order they happened, colour-coded by `kind`
(`thought` / `decision` / `action` / `finding` / `risk` / `question` /
`outcome`). Rules of thumb:

- **Decisions** carry the *why*: put each rejected alternative as a `risk` or
  `thought` child, and cross-link the deciding `finding` with `id`/`links`.
- **Execution lanes** = anything that ran apart from the main line: each
  subagent gets its own `lane` node ("Subagent: explore") whose children are
  what it was asked → what it found → how you used it. Per-file/per-change
  tracks qualify too.
- **Split depth into scenes**: any subtree deeper than ~4 levels, bigger than
  ~10 nodes, or thematically sealed (one bug's full RCA, one algorithm's
  derivation) gets `"scene": true` — it becomes a portal topic and its own
  file with its own root topic of the same label.
- Labels and details are auto word-wrapped (~24/30 chars per line, max 7
  lines) and each box is sized to be a full **backdrop** for its text block,
  so long phrases stay readable — just write natural short phrases.
- Leaf `outcome` topics for every verifiable result (test passed, file
  changed, screenshot) — the map doubles as the session's audit trail.

## Hard rules

- Never hand-write or hand-edit `scene.json` files; always regenerate from
  `spec.json` (byte-shape contract lives in `references/scene-format.md`).
- Everything session-generated goes under `sessions/` — one folder per
  session title, kebab-cased, ≤ 60 chars. Reusing a title re-runs on the same
  folder: read the existing `spec.json`, extend it, regenerate.
- Re-running regenerates scenes wholesale; app-side manual edits saved over
  them are lost. If the user polished a map by hand, bump to a new spec
  section instead of overwriting — ask first.
- Keep each scene ≤ ~40 topics (the builder warns); that is the readability
  budget of the 3D view, not a technical limit.

# MindMapApp

A pure-native Python re-implementation of the **3D spatial mind-map** from
`https://1stopai.co.nz/sandbox2` ("MindMap Example"), plus a new GLB asset
capability (200 high-resolution `.glb` meshes per scene with per-frame
camera-frustum visibility culling).

- **Build plan:** [`PLAN.md`](PLAN.md) — stack decision (Option B: PySide6 + moderngl),
  architecture, subsystems, 15-week milestone schedule, budgets, risks, DoD checklist.
- **Behavior contract:** [`docs/parity-spec.md`](docs/parity-spec.md) — the full
  feature / keyboard-shortcut / camera-control specification reverse-engineered from
  the deployed web app. This document is the source of truth for parity work;
  do not edit it except to re-run the recovery.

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
├── tests/               # unit/ compat/ assets/ — 46 green
└── (packaging/ created during Phase 14 — see PLAN.md §4)
```

## Status

**§14 pre-Phase-0 checklist: COMPLETE.** **Phase 0 + UI shell: BUILDING & SMOKE-GREEN (2026-12-03).**

- Window boots natively: header (Shadow Toggle / Add Topic / Save / Load), FAB rail
  (home / link helpers / select mode / screen-space pan), sliding text & color popups,
  Add-Topic modal with the spec's exact fields (incl. the unused intensity slider).
- Viewport renders the boot scene via PySide6 QOpenGLWidget + moderngl: grid ground,
  fog, topic boxes with the spec light rig (Lambert preview), link curves + arrow cones,
  axis marker, selection wireframe. Web camera scheme: left-drag=pan, right-drag=orbit,
  middle=zoom, wheel=zoom, clamps 100–800 & polar ≤90°, Exponential.InOut tweens
  (home / dblclick fly-to).
- **scene.json LOAD works against the real web corpus** (camera pose + topics + links
  restored); SAVE writes a preview-format JSON (full byte-compatible io arrives Phase 11).
- Keymap wired to the 17-binding contract (`--check` + tests green: 61 passed).
- `scripts/diag_standalone.py` renders the scene without Qt — pure-engine test harness.
- `mindmapapp --screenshot out.png` = CI frame capture (renders to an explicit
  render-target FBO, blits to screen, reads the same buffer).

Known gaps vs plan (tracked): no 3D gizmo model yet (w/e/r status-message only), no SAO
(Phase 9), no 3D text (Phase 4), fillers not instanced yet, colors approximate (Phase 3/4).

Run it:
```powershell
cd MindMapApp; .venv\Scripts\python -m mindmap.app.main            # interactive
.venv\Scripts\python -m mindmap.app.main tmp\boot.png              # open a web-saved scene
```

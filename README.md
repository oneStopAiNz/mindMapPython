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

**§14 pre-Phase-0 checklist: COMPLETE (2026-12-03).**
Repo skeleton, `pyproject.toml`, `.venv` (Python 3.12) with deps installed and editable-installed;
15 web-owned assets bundled & verified; 14 golden captures + manifest in `docs/captures/`;
3 real `scene.json` exports in `tests/compat/corpus/`; contract test suite green
(46 passed — keyboard 17-binding contract, spec numerics, corpus schema, GLB corpus).
Sample GLBs under `assets/` (4× ComfyUI, ~150k tris each) are wired into `tests/assets/`.

Next up: **Phase 0** — Qt+moderngl context-bridge spike (spinning triangle, Win + Linux, headless
screenshot working). See PLAN.md §7.

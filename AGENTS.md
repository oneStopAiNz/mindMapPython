## Code conventions

- Hard size limit: 500 lines per Python module (enforced by `tests/test_architecture.py::test_every_module_under_500_lines`). When a file exceeds it, split by responsibility. Run `.\Scripts\python.exe -m pytest tests -q` after code changes to keep the rule green.

## Functions.md — mandatory feature documentation (STRICT)

`Functions.md` (repo root) is the complete, user-facing feature report for this application. It is a living contract, not a one-time document.

- **Any session that adds, removes, changes, retires, or wires up user-facing functionality MUST update `Functions.md` in that same change.** This covers new or changed keyboard/mouse bindings, menu items, header buttons, dialogs/panels, CLI flags and `MINDMAP_*` env hooks, scene.json schema changes, persistence behaviour, camera/gizmo/rendering features, GLB asset capabilities, and anything else the user can perceive or operate. A code change that ships user-facing features without touching `Functions.md` is incomplete work.
- Update the affected sections in place (key/mouse reference tables, feature sections, the "Where to look in the code" map) — keep them accurate against the actual code, not against `docs/parity-spec.md`, which is a historical record. Internal refactors with zero user-visible effect do not require an edit.
- Also mention deliberate quirks/fixes when they change what the user sees, and move retired features to §13 ("Deliberate quirks, retired features & known gaps") rather than silently deleting them.
- Before finishing, verify by asking: "Could a user do something differently after my change?" If yes, `Functions.md` must already reflect it.

## Session reasoning maps (closing step)

- Any session that changed code, fixed a bug, ran an investigation, or made
  decisions worth remembering MUST end by recording its chain of thought with
  the `session-mindmap` skill (`.opencode/skills/session-mindmap/SKILL.md`):
  write/extend `sessions/<slug>/spec.json`, run `build_thoughtmap.py`, then
  `audit_scenes.py` — before finishing. Sessions that are pure Q&A or trivial
  edits may skip it. Output lives in git-ignored `sessions/`.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Invoking the CLI: `graphify` is NOT on the system PATH in this repo — it lives in the project venv. Run it as `.\.venv\Scripts\graphify.exe <command>` (or `.\.venv\Scripts\python.exe -m graphify <command>`). Do not conclude graphify is unavailable just because a bare `graphify` call errors with "not recognized"; fall back to the venv path, not to grep.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. When the answer is under a Markdown heading, `graphify section "<heading>"` prints that section's text, so the .md need not be opened. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.

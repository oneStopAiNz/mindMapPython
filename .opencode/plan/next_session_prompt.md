Continue the splat LOD project in C:\Users\User\mindMapPython. Phase 4 (global GPU sort), step 2 onward. Work in small, verified steps. Do not start with research: everything you need is in the plan.

Read first, in this order:
1. AGENTS.md (repo root): 500-line module limit, Functions.md must be updated for user-visible changes, graphify update after code changes, query graphify before grepping code.
2. .opencode/plan/splatLODimplmentation.md, section 11b (the handoff: state, code map, step plan, pitfalls) and section 12 (status log, last entries). Section 10 has the measurements.

Context you must keep:
- Decision: option A, a global GPU depth sort over one splat atlas. Option B (weighted order-independent blending, a different look) is the fallback the user accepted if A is too slow.
- Done: step 1, src/mindmap/assets/splat_atlas.py (SlotAtlas, 7 tests green). Suite: 750 green.
- Next: step 2 (atlas textures in a new render module, separate from the per-record path, which must stay unchanged), then step 3 (one radix sort over all drawn slots and one instanced draw), then step 4 (gates: seam screenshot against a PLY reference on a small scene, and the heavy scene at the default config).
- Measured: GPU re-sort of 6 M splats = 15.35 ms (scripts/bench_splat_sort.py). Heavy view at the default config: 15.7 ms per frame against a 16.7 ms target.
- The user's config (config/mindmap.json) must not be changed without asking: sh_degree 1, gpu_cache_gb 4, lod_budget 6000000, lod_density 6, lod_bundles true.

Process:
- Propose the design of the step in 5-10 lines before writing code, and wait for my go-ahead only if the design changes a user decision (for example the fallback to B). Otherwise proceed.
- After each change: .\.venv\Scripts\python.exe -m pytest tests -q (must be green, architecture test included), then .\.venv\Scripts\graphify.exe update ., then a real run: .\.venv\Scripts\python.exe -m mindmap.app.main heavySplatsLOD.json --perf 1500 (and --screenshot "$env:TEMP\opencode\x.png" for visual checks, then read the PNG). Headless tests never exercise the paint path or GL.
- Keep viewport_splats.py under 500 lines (it is at 466). window.py is at its debt cap: do not add lines to it.
- Update Functions.md for user-visible changes and the plan log (section 12) at the end of each step.
- Pitfalls: write JSON with [IO.File]::WriteAllText (Set-Content adds a BOM); files under src/mindmap/assets/ need git add -f; the camera animates in the first seconds, so compare runs at equal frame counts.

Start by reading section 11b, then tell me in a few lines how you will do step 2 before editing.

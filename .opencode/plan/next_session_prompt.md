Continue the splat render/LOD redesign in C:\Users\User\mindMapPython. Phases P0, P1, P1.5, P1.5b, P1.5c are DONE, committed and live (atlas draw mode is the shipped default). Start at P2. Work in small, verified steps. Do not start with research or re-exploration: everything needed is written down — read it instead.

Read first, in this order (≈5 minutes, then code):
1. AGENTS.md (repo root): 500-line module limit (pytest tests/test_architecture.py enforces), Functions.md must be updated in the same change as any user-visible behaviour, .\.venv\Scripts\graphify.exe update . after code changes (graphify is NOT on PATH), run graphify query before grepping for code questions.
2. .opencode/plan/redesignSplatRender.md — THE CONTRACT. Read section 11 (session handoff: architecture map, measured floor, harness, seven paid-for pitfalls, next start lines), then section 5 phases P2 (the absorbed-vs-remaining note!), P3, P4, then section 8 (verification rules incl. 0 probe hygiene and 1a self-driven tests) and the last rows of section 10 (why each earlier phase nearly failed — do not regress them).
3. Functions.md section 7.1a — the shipped feature wording (atlas default, dense chain, intake throttle, move-freeze, keep-alive).

Current state you must keep:
- Default path (no env): splat.atlas=auto → draw for bundles; splat.lod_budget 8M, splat.lod_cpu_cache_gb 3, sh_degree 1 in config/mindmap.json (user decision, do not silently change). splat.atlas=off must keep working — several gates depend on it as the fallback.
- Measured floor to beat, never regress (RTX 2060, GPU idle <5 %, glFinish): converged still 21.2 ms, bench static 30.0 / orbit p50 101 p95 169, load→quiescent 7.5 s, walk probe 0 holes / 15 switches. BASE per-record (splat.atlas=off) was 38.7 / 41.9 / 186.8 / 218 s / 0 / 144.
- Three behaviours the user explicitly reported and that must NOT regress while optimizing: no blend flicker (deterministic compaction + move-freeze), refinement always loads AND unloads (paint keep-alive in _bundle_refine + age_out + intake gates), calm level mix during drag (SPLAT_FIT_*).

P2 scope (contract section 5 P2 header note is authoritative): P2a bound the dense prep/INIT dispatch to live-range bounds instead of 0..count (moving frames pay ~8M full-span prep+bake today; goal orbit ~60 ms); P2c pack attribute rows 64B → 32B (f16 conic/basis, 10+10+10+2 colour — upstream layout, files cited in the contract; halves bake bandwidth and the 4MB-page growth hiccups); P2d render/gputimer.py GL_TIME_ELAPSED query pairs via ctypes (same loader pattern as splatsort_gpu._probe_barrier) → splat_sort_gpu_ms / splat_draw_gpu_ms stats so every future timing claim is GPU-honest. P2b (porting single-file payloads to the dense chain) is optional — decide from P2a measurements, note the decision in the plan.

Process:
- Before each code step, state in 5-10 lines what you will change and which gate proves it. No user approval needed unless a user-visible default or the look changes.
- After every change: .\.venv\Scripts\python.exe -m pytest tests -q (must stay green — the only allowed red is tests/unit/test_outliner.py::test_monkeypaw_scene_outlines_by_assigned_text, a pre-existing failure from another workstream; do not "fix" it). Then update the graphify graph, then measure for real:
  .\.venv\Scripts\python.exe -X utf8 testing/LodDiagnostics/splat_self_drain.py draw   (must print DRAINED < 15 s; nonzero exit at teardown is benign)
  .\.venv\Scripts\python.exe -X utf8 testing/LodDiagnostics/splat_cmp_paths.py draw    (compare against the floor table)
  .\.venv\Scripts\python.exe -X utf8 scripts/bench_splat_fps.py heavySplatsLOD.json --frames 160 --warm 50 --converge 240 --csv %LOCALAPPDATA%\Temp\opencode\p0\<name>.csv
  Check GPU idle first: nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader (abort timing claims above 5 %; ask the user to close GPU apps, never kill them).
- Timing claims only with glFinish (the repo harnesses do this) — never quote --perf averages as GPU cost, they mislead (contract section 10 P1 rows tell the story). Never validate chain liveness with forced-grab loops (house rule 8.1a).
- Update redesignSplatRender.md section 10 (dated row + numbers) and tick P2 gates as they pass, and Functions.md 7.1a for anything user-visible — same change, same commit. Commit at each green step with the established message prefix: splat (redesignSplatRender P2x): ...
- Keep new GLSL in the existing pass modules (splatsort_passes.py ~230 lines of headroom, splatattr.py for bake chunks); keep every module under 500 lines; the hot files are listed in the contract 11 pitfalls.

Environment notes: Windows/PowerShell — inline python via -c with quotes breaks; write .py files instead (temp dir C:\Users\User\AppData\Local\Temp\opencode is approved). JSON: never Set-Content (BOM). Tests set QT_QPA_PLATFORM=offscreen themselves; GUI harnesses need the real session (they show a window briefly — fine). The supersplat-viewer reference repo files are cited by path in the contract section 3; shallow-clone https://github.com/playcanvas/supersplat-viewer (commit 1f3e986) into the temp dir if you need to read upstream shader sources.

Start by reading the three docs, then reply in a few lines with: your P2a design (which dispatch gets bounded, by what, and the expected orbit win) and the order you will run P2a/P2c/P2d. Then begin.

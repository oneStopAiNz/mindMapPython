"""AI subsystem — local-Ollama video distillation (2026-12-14 feature).

Qt-free by design (like mindmap.images): every module here is importable and
unit-testable without a QApplication or a GL context. The only Qt-aware part
of the feature is the thin orchestration mixin in ``app/videoimport.py``.

    ollama.py     stdlib-HTTP client for a local Ollama server (no new deps)
    audio.py      ffmpeg discovery + wav chunking math
    distill.py    transcript -> structured mind-map plan (map/reduce + salvage)
    tree2scene.py plan -> runtime scene state (topics/links/assets/layout)
    stubglb.py    placeholder GLB writers + text-to-3D prompt sidecars
    pipeline.py   the full video -> scene.json flow, progress-cancellable

Scene output keeps the web-compatible scene.json contract: only additive
"assets" entries and ordinary topics/links are produced here — no new
required keys anywhere in the document.
"""

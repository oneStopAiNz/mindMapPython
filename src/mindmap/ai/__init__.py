"""AI subsystem — local-Ollama video distillation (2026-12-14 feature).

Qt-free by design (like mindmap.images): every module here is importable and
unit-testable without a QApplication or a GL context. The only Qt-aware part
of the feature is the thin orchestration mixin in ``app/videoimport.py``.

    ollama.py     stdlib-HTTP client for a local Ollama server (no new deps)
    audio.py      ffmpeg discovery + wav chunking math
    asr.py        pluggable transcribers (faster-whisper / OpenAI-compat / ollama)
    subtitles.py  .vtt/.srt cue ingestion + beside-video discovery (skips ASR)
    prompts.py    the distiller's chat prompt templates (per-pass markers)
    salvage.py    JSON salvage + truncation repair for cut-off replies
    plan_schema.py plan validation/clamping, digest + pass-output validators
    distill.py    transcript -> structured mind-map plan (map -> digest ->
                  outline -> detail -> links -> notes, with fallbacks)
    tree2scene.py plan -> runtime scene state (topics/links/assets/layout)
    topicbox.py   session-mindmap skill's topic craft (wrap, backed boxes,
                  text contrast)
    timecode.py   transcript -> per-topic timestamps (double-click seek)
    stubglb.py    placeholder GLB writers + text-to-3D prompt sidecars
    videojump.py  external-player launch at a timestamp
    pipeline.py   the full video -> scene.json flow, progress-cancellable

Scene output keeps the web-compatible scene.json contract: only additive
"assets" entries and ordinary topics/links are produced here — no new
required keys anywhere in the document.
"""

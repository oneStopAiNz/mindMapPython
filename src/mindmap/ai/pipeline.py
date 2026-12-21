"""End-to-end video -> scene.json flow, progress- and cancel-aware.

The single headless entry the GUI worker, the CLI and the tests all share.
Every long/blocking unit (ffmpeg, one whisper slice, one chat call) reports a
(fraction, label, detail) stage through `progress` and checks `cancel()`
before starting, so a QThread wrapper can abort between steps without ever
touching the viewport. The output scene is written to a temp file and handed
back; nothing here is Qt-aware or mutates the live app.

Order of operations:
    (subtitle file beside the video, if any) -> extract wav ->
    whisper-transcribe slices -> cache transcript ->
    distill plan -> build scene state -> write stub GLBs + prompt sidecars ->
    encode scene.json (assets paths made relative to the scene file)

Re-running with the same video reuses the cached <name>.transcript.txt unless
`refresh=True`, so you can iterate on prompts/plan cheaply after the first pass.
When a matching .vtt/.srt sits next to the video its cues ARE the transcript
(mindmap.ai.subtitles) — ffmpeg and the ASR backend are skipped entirely.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from mindmap.ai import asr, audio, distill, stubglb, timecode, tree2scene
from mindmap.ai import subtitles as subtitle_files
from mindmap.ai.ollama import Client


def _rel_video(video: Path, out_dir: Path) -> str:
    """Path to store in the scene so double-click can find the video: relative
    when same-drive (portable folder), absolute otherwise."""
    try:
        return os.path.relpath(str(video), str(out_dir)).replace(os.sep, "/")
    except ValueError:                      # different drive on Windows
        return str(video).replace(os.sep, "/")


class PipelineCancel(Exception):
    pass


class PipelineError(RuntimeError):
    pass


def _default_workdir(video: Path) -> Path:
    import tempfile
    root = Path(tempfile.gettempdir()) / "mindmap-video"
    root.mkdir(parents=True, exist_ok=True)
    return root / video.stem


def transcribe(wav_bytes, client: Client, asr_model: str, *,
               progress=None, cancel=None, window=audio.CHUNK_SECONDS,
               overlap=audio.CHUNK_OVERLAP) -> list:
    """[(t_seconds, text)] whisper windows. Dedupes the overlap tail so the
    repeated ~2 s of speech at a cut doesn't leak duplicate words."""
    total = audio.wav_duration(wav_bytes)
    spans = audio.plan_chunks(total, window, overlap)
    segs = []
    for i, (t0, t1) in enumerate(spans):
        if cancel and cancel():
            raise PipelineCancel("transcription cancelled")
        text = client.transcribe(audio.slice_wav(wav_bytes, t0, t1), asr_model)
        text = (text or "").strip()
        if i and t0 < spans[i - 1][1]:       # overlap region: trim repeated head
            text = _de_overlap(text, segs[-1][1] if segs else "")
        if text:
            segs.append((t0, text))
        if progress:
            progress((i + 1) / max(len(spans), 1), "Transcribing",
                     f"{int(t1)}s of {int(total)}s")
    return segs


def _de_overlap(new, prev):
    """Drop the leading words of `new` that already ended `prev` (the overlap)."""
    if not prev:
        return new
    pw = prev.split()[-8:]
    nw = new.split()
    for k in range(min(len(pw), len(nw)), 0, -1):
        if pw[-k:] == nw[:k]:
            return " ".join(nw[k:])
    return new


def write_transcript_cache(path, segments, *, model, video) -> None:
    payload = {"version": 1, "model": model, "source": str(video),
               "segments": [[round(t, 2), txt] for t, txt in segments]}
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                          encoding="utf-8")


def read_transcript_cache(path) -> list | None:
    try:
        doc = json.loads(Path(path).read_text(encoding="utf-8"))
        if doc.get("version") == 1 and doc.get("segments"):
            return [(float(t), str(txt)) for t, txt in doc["segments"]]
    except (OSError, ValueError, TypeError):
        pass
    return None


def run(video, out_scene=None, *, out_dir=None, assets_dir=None, refresh=False,
        asr_model=None, chat_model=None, client: Client | None = None,
        asr_backend=None, asr_kind=None, asr_url=None, asr_key=None,
        subtitles=None, progress=None, cancel=None, log=None) -> dict:
    """Full import. Returns {scene, transcript, workdir, segments, plan,
    counts, stubs, asr_model, chat_model}. `progress(frac, label, detail)`,
    `cancel() -> bool`, `log(msg)` are optional callbacks.

    `subtitles`: a .vtt/.srt path to use as the transcript instead of
    transcribing (outranks a stale cache); None auto-detects a caption file
    beside the video; False forces transcription.

    Transcription is delegated to a pluggable ASR backend (mindmap.ai.asr):
    pass `asr_backend` directly, or `asr_kind` (auto|ollama|openai-compat|
    faster-whisper), or leave both None for env/auto selection. The chat model
    for distillation always comes from `client` (local Ollama)."""
    say = log or (lambda m: None)

    def stage(frac, label, detail=""):
        if progress:
            progress(max(0.0, min(1.0, frac)), label, detail)
        if detail:
            say(f"{label}: {detail}")
        else:
            say(label)

    def chk():
        if cancel and cancel():
            raise PipelineCancel("cancelled")

    video = Path(video)
    if not video.exists():
        raise PipelineError(f"video file not found: {video}")
    out_scene = Path(out_scene) if out_scene else None
    out_dir = Path(out_dir) if out_dir else (out_scene.parent if out_scene
                                             else video.parent / "analysis")
    out_dir.mkdir(parents=True, exist_ok=True)
    work = _default_workdir(video)
    work.mkdir(parents=True, exist_ok=True)
    assets_dir = Path(assets_dir) if assets_dir else (out_dir / "assets")

    client = client or Client()
    if chat_model is None:
        chat_model = client.select_chat()

    cache = out_dir / (video.stem + ".transcript.json")
    segments = None
    asr_name = "cached"

    # An explicit caption file IS the transcript: no ffmpeg, no ASR backend, and
    # it outranks any stale whisper cache from an earlier run.
    sub = Path(subtitles) if subtitles and subtitles is not False else None
    sub_used = sub
    if sub is not None:
        if not sub.exists():
            raise PipelineError(f"subtitle file not found: {sub}")
        segments = subtitle_files.load(sub)
        if not segments:
            raise PipelineError(f"no readable cues in subtitle file: {sub.name} "
                                "— is it a .vtt/.srt with speech timings?")
        asr_name = f"subtitles: {sub.name}"
        say(f"asr={asr_name} chat={chat_model}")
        stage(0.05, "Loading subtitles", f"{len(segments)} cues from {sub.name}")
        write_transcript_cache(cache, segments, model=asr_name, video=video)

    if segments is None and not refresh and cache.exists():
        segments = read_transcript_cache(cache)
        if segments:
            stage(0.05, "Reusing cached transcript", f"{len(segments)} segments")

    if segments is None and not refresh and subtitles is not False:
        # captions shipped with the video beat whispering it (find() refuses to
        # guess when several unrelated subtitle files sit in the folder)
        auto = subtitle_files.find(video)
        if auto is not None:
            cues = subtitle_files.load(auto)
            if cues:
                segments = cues
                sub_used = auto
                asr_name = f"subtitles: {auto.name}"
                say(f"asr={asr_name} chat={chat_model}")
                say(f"subtitles found — skipping transcription: {auto.name}")
                stage(0.05, "Loading subtitles",
                      f"{len(cues)} cues from {auto.name}")
                write_transcript_cache(cache, segments, model=asr_name, video=video)
            else:
                say(f"subtitle file {auto.name} has no readable cues — "
                    "falling back to transcription")

    if segments is None:
        # only now (we actually need audio→text) do we select + validate the ASR
        # backend — so a cached re-run never depends on the transcriber/server
        if asr_backend is None:
            stage(0.02, "Selecting transcriber")
            asr_backend = asr.make_backend(asr_kind, client=client,
                                           asr_model=asr_model, url=asr_url,
                                           key=asr_key)
        asr_name = asr.describe(asr_backend)
        say(f"asr={asr_name} chat={chat_model}")
        stage(0.05, "Extracting audio")
        chk()
        wav = str(work / (video.stem + ".16k.wav"))
        audio.extract_wav(str(video), wav)
        wav_bytes = Path(wav).read_bytes()
        stage(0.10, "Transcribing", f"{video.name} via {asr_name}")
        try:
            segments = asr_backend.transcribe_all(
                wav_bytes, progress=lambda f, l, d: stage(
                    0.10 + 0.45 * f, l, d), cancel=cancel)
        except asr.ASRCancel:
            raise PipelineCancel("transcription cancelled")
        if not segments:
            raise PipelineError("transcript was empty — is there speech in the video?")
        write_transcript_cache(cache, segments, model=asr_name, video=video)

    stage(0.58, "Distilling topics")
    chk()

    def _dprog(frac, label):
        stage(0.58 + 0.24 * frac, label)

    plan = distill.distill(segments, client, chat_model,
                           log=say, progress=_dprog)
    # recover accurate per-topic timestamps from the transcript (the model is
    # not trusted for these) and store the source video scene-relative so a
    # double-click on any stamped topic can seek the player to it (§6.14)
    stamped = timecode.attach_timestamps(plan, segments)
    say(f"timestamped {stamped} topics")
    stage(0.82, "Laying out the map")
    chk()
    # write stubs first so build_state can store scene-relative asset paths
    stubs = stubglb.ensure_plan_assets(assets_dir, plan, scene_dir=out_dir,
                                       source=video.name, log=say)
    rel_video = _rel_video(video, out_dir)
    # source files travel as root-topic documents (§6.16): the transcript cache
    # + the caption file when it was the transcript, scene-relative like video
    docs = [{"name": cache.name, "file": _rel_video(cache, out_dir)}]
    if sub_used is not None and sub_used.exists():
        docs.append({"name": sub_used.name,
                     "file": _rel_video(sub_used, out_dir)})
    state, counts = tree2scene.build_state(
        plan, subtitle=video.name,
        assets_dir=str(assets_dir), scene_dir=str(out_dir), video=rel_video,
        docs=docs)
    stage(0.92, "Writing scene.json")
    if out_scene is None:
        out_scene = out_dir / tree2scene.scene_filename(plan["subject"])
    from mindmap.io.scene_json import encode_scene
    out_scene.write_text(json.dumps(encode_scene(state), indent=4),
                         encoding="utf-8")
    stage(1.0, "Done", str(out_scene))
    return {"scene": str(out_scene), "transcript": str(cache),
            "workdir": str(work), "segments": segments, "plan": plan,
            "counts": counts, "stubs": stubs, "asr": asr_name,
            "asr_model": getattr(asr_backend, "model", asr_name),
            "chat_model": chat_model}

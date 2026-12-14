"""ffmpeg discovery + wav chunking for the Ollama whisper pipeline.

Ollama's whisper-family models accept ONE short audio clip per generate call,
so a long-form video is reduced to 16 kHz mono PCM wav and cut into ~25 s
windows with a 2 s overlap (windows re-cut from the extracted wav bytes stay
valid standalone RIFF files). All functions are Qt-free and take injectable
`runner` callables so the subprocess layer is unit-testable without ffmpeg.

Error contract: everything raises AudioError with a `.hint` aimed at the
status bar (e.g. "install ffmpeg or set MINDMAP_FFMPEG=<path>").
"""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import wave

# drop/CLI accepted media; plain audio skips straight to the wav stage
VIDEO_EXTS = (".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v", ".wmv",
              ".flv", ".mpg", ".mpeg", ".ts", ".m2ts", ".3gp")
AUDIO_EXTS = (".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus")
MEDIA_EXTS = VIDEO_EXTS + AUDIO_EXTS

WAV_RATE = 16000            # whisper's native input rate
CHUNK_SECONDS = 25.0        # per whisper call window (context-limited models)
CHUNK_OVERLAP = 2.0


class AudioError(RuntimeError):
    def __init__(self, message: str, hint: str = ""):
        super().__init__(message if not hint else f"{message} — {hint}")
        self.hint = hint


def find_ffmpeg() -> str:
    """MINDMAP_FFMPEG wins; else PATH. Raises AudioError (callers map it to a
    friendly status line — distill also runs on pre-extracted wavs without it)."""
    env = os.environ.get("MINDMAP_FFMPEG")
    if env:
        if os.path.isfile(env):
            return env
        raise AudioError(f"MINDMAP_FFMPEG points at nothing: {env!r}")
    got = shutil.which("ffmpeg")
    if got:
        return got
    raise AudioError("ffmpeg not found", "install ffmpeg or set MINDMAP_FFMPEG=<path>")


def is_media(path) -> bool:
    return str(path).lower().endswith(MEDIA_EXTS)


def extract_wav(video, out_wav, runner=None, timeout: float = 900.0) -> str:
    """Transcode any media file to 16 kHz mono PCM16 wav. A wav that is
    already in that shape passes through untouched (no ffmpeg needed)."""
    src, dst = str(video), str(out_wav)
    if src.lower().endswith(".wav") and _wav_is_target(src):
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copyfile(src, dst)
        return dst
    ffmpeg = find_ffmpeg()
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", src,
           "-vn", "-ac", "1", "-ar", str(WAV_RATE), "-c:a", "pcm_s16le", dst]
    run = runner or (lambda c: subprocess.run(c, capture_output=True,
                                              timeout=timeout))
    try:
        proc = run(cmd)
    except FileNotFoundError as e:
        raise AudioError(f"cannot run ffmpeg: {e}",
                         "check MINDMAP_FFMPEG") from e
    except subprocess.TimeoutExpired as e:
        raise AudioError(f"ffmpeg timed out after {timeout:.0f}s",
                         "shorten the clip or raise the timeout") from e
    if getattr(proc, "returncode", 1) != 0:
        err = (proc.stderr or b"").decode("utf-8", "replace")[-300:] \
            if isinstance(getattr(proc, "stderr", None), bytes) \
            else str(getattr(proc, "stderr", ""))[-300:]
        raise AudioError(f"ffmpeg failed to extract audio: {err}",
                         "is the source file a valid video/audio?")
    return dst


def _wav_is_target(path) -> bool:
    try:
        with wave.open(str(path), "rb") as w:
            return (w.getnchannels() == 1 and w.getsampwidth() == 2
                    and w.getframerate() == WAV_RATE)
    except Exception:
        return False


def wav_duration(wav_bytes: bytes) -> float:
    with wave.open(io.BytesIO(wav_bytes), "rb") as w:
        return w.getnframes() / float(w.getframerate() or WAV_RATE)


def plan_chunks(duration_s: float, window: float = CHUNK_SECONDS,
                overlap: float = CHUNK_OVERLAP) -> list:
    """[(t0, t1)] coverage of [0, duration] — advance = window - overlap so
    words never straddle a cut point. Tails shorter than one step merge into
    the previous window instead of producing a useless whisper call."""
    if duration_s <= 0:
        return []
    step = max(1.0, window - overlap)
    out, t = [], 0.0
    while t < duration_s:
        t1 = min(t + window, duration_s)
        if out and duration_s - t1 <= 0:
            out[-1] = (out[-1][0], t1)
            break
        out.append((t, t1))
        if t1 >= duration_s:
            break
        t += step
    # swallow a tail window that is mostly overlap
    if len(out) >= 2 and out[-1][1] - out[-1][0] < overlap * 2:
        out[-1] = (out[-2][0], out[-1][1])
        out.pop(-2)
    return out


def slice_wav(wav_bytes: bytes, t0: float, t1: float) -> bytes:
    """Sub-range of a 16 kHz mono PCM16 wav as a standalone RIFF document
    (pure byte math on the parsed frames — re-wrapped with the same header)."""
    with wave.open(io.BytesIO(wav_bytes), "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise AudioError("wav chunking needs 16-bit mono audio",
                             "re-run extraction (ffmpeg should output 16k mono)")
        rate = w.getframerate()
        n0 = max(0, int(round(t0 * rate)))
        n1 = min(w.getnframes(), int(round(t1 * rate)))
        if n1 <= n0:
            raise AudioError(f"empty audio slice {t0:.1f}..{t1:.1f}s")
        w.setpos(n0)
        frames = w.readframes(n1 - n0)
        params = w.getparams()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(frames)
    assert params  # getparams kept for clarity; slice uses the same rate
    return buf.getvalue()

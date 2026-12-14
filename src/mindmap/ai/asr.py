"""Pluggable ASR backends for the video distiller (2026-12-14 rework).

Ollama proved the wrong delivery vehicle for speech-to-text in 2026: the
official whisper library is retired and stock Ollama cannot RUN the community
weights. Meanwhile the whole modern ASR ecosystem — OpenAI, Groq, Deepgram,
AssemblyAI, and local servers such as speaches / LocalAI / xOllama /
faster-whisper-api — converged on the OpenAI-compatible
`POST /v1/audio/transcriptions` endpoint, and the fully-local `faster-whisper`
library runs Whisper large-v3 / turbo / distil on a GPU ~4× faster than the
original. This module fronts all of them behind one tiny interface so the
pipeline never cares which engine produced the transcript.

Every backend returns the SAME shape the distiller consumes:

    transcribe_all(wav_bytes, language=, progress=, cancel=) -> [(t0, text), ...]

`t0` is the segment start in seconds (coarse for engines without timestamps).
No hard third-party dependency is introduced (PLAN G6): faster-whisper is
imported lazily and is optional; the OpenAI-compat path is pure stdlib urllib.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request


class ASRError(RuntimeError):
    def __init__(self, message: str, hint: str = ""):
        super().__init__(message if not hint else f"{message} — {hint}")
        self.hint = hint


class ASRCancel(Exception):
    pass


# --------------------------------------------------------------- ollama (default)
class OllamaBackend:
    """Wraps the existing chunked whisper path (mindmap.ai.pipeline.transcribe).
    Kept as the zero-config default so a machine that *can* run an Ollama audio
    model keeps working untouched."""
    name = "ollama"

    def __init__(self, client, model: str):
        self.client = client
        self.model = model

    def transcribe_all(self, wav_bytes, *, language="en", progress=None,
                       cancel=None):
        from mindmap.ai import pipeline
        return pipeline.transcribe(wav_bytes, self.client, self.model,
                                   progress=progress, cancel=cancel)

    @staticmethod
    def resolve(client, preferred=None):
        model = client.select_asr(preferred)
        return OllamaBackend(client, model)


# ------------------------------------------------- OpenAI-compatible HTTP server
class OpenAICompatBackend:
    """One request per file to any server that speaks OpenAI's audio endpoint:
    OpenAI, Groq, Deepgram-compat, AssemblyAI-compat, or a LOCAL server
    (speaches / LocalAI / faster-whisper-api / xOllama). Pure stdlib.

    base_url  e.g. https://api.groq.com/openai  or  http://localhost:8000/v1
    (the /v1 suffix is optional; we append /audio/transcriptions).
    """
    name = "openai-compat"

    def __init__(self, base_url: str, model: str, api_key: str = "",
                 timeout: float = 600.0):
        self.base = base_url.rstrip("/")
        if self.base.endswith("/v1"):
            self.base = self.base[:-3].rstrip("/")
        self.model = model
        self.api_key = api_key or os.environ.get("MINDMAP_ASR_KEY", "")
        self.timeout = float(timeout)

    @staticmethod
    def resolve(preferred_model=None):
        url = os.environ.get("MINDMAP_ASR_URL", "").strip()
        if not url:
            return None
        return OpenAICompatBackend(url, preferred_model
                                   or os.environ.get("MINDMAP_ASR_MODEL",
                                                     "whisper-1"),
                                   os.environ.get("MINDMAP_ASR_KEY", ""))

    def transcribe_all(self, wav_bytes, *, language="en", progress=None,
                       cancel=None):
        if cancel and cancel():
            raise ASRCancel()
        if progress:
            progress(0.15, "Transcribing", self.model)
        fields = {"model": self.model, "response_format": "verbose_json"}
        if language:
            fields["language"] = language
        doc = self._post(fields, wav_bytes)
        segments = doc.get("segments")
        if isinstance(segments, list) and segments:
            out = [(float(s.get("start", 0.0)),
                    str(s.get("text", "")).strip()) for s in segments]
            return [(t, x) for t, x in out if x]
        text = str(doc.get("text", "")).strip()          # single blob fallback
        if progress:
            progress(1.0, "Transcribed", "")
        return [(0.0, text)] if text else []

    def _post(self, fields, wav_bytes):
        boundary = "----mindmapasr"
        head = b""
        for k, v in fields.items():
            head += (f"--{boundary}\r\nContent-Disposition: form-data; "
                     f"name=\"{k}\"\r\n\r\n{v}\r\n").encode()
        head += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
                 f"filename=\"audio.wav\"\r\nContent-Type: audio/wav\r\n\r\n").encode()
        body = head + wav_bytes + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(self.base + "/v1/audio/transcriptions",
                                     data=body, method="POST")
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
        if self.api_key:
            req.add_header("Authorization", "Bearer " + self.api_key)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            raise ASRError(f"ASR server HTTP {e.code}: {detail}",
                           "check MINDMAP_ASR_URL / MINDMAP_ASR_KEY / model name")
        except (urllib.error.URLError, ValueError) as e:
            raise ASRError(f"ASR request failed: {e}",
                           "is the transcription server running?")


# ---------------------------------------------------- faster-whisper (fully local)
class FasterWhisperBackend:
    """Runs on the local GPU/CPU via the optional `faster-whisper` package
    (CTranslate2). Handles the whole file in one call and returns real segment
    timestamps + VAD. Imported lazily so the app keeps working when absent."""
    name = "faster-whisper"

    def __init__(self, model_size: str = "large-v3", device: str = "auto",
                 compute_type: str = "auto"):
        self.model_size = model_size or "large-v3"
        self.device = device
        self.compute_type = compute_type
        self._model = None

    @staticmethod
    def installed() -> bool:
        import importlib.util
        return importlib.util.find_spec("faster_whisper") is not None

    @staticmethod
    def resolve(preferred_model=None):
        if not FasterWhisperBackend.installed():
            return None
        return FasterWhisperBackend(
            preferred_model or os.environ.get("MINDMAP_FW_MODEL", "large-v3"),
            os.environ.get("MINDMAP_FW_DEVICE", "auto"),
            os.environ.get("MINDMAP_FW_COMPUTE", "auto"))

    @staticmethod
    def _wav_to_f32(wav_bytes):
        """16-bit PCM mono wav -> float32 [-1, 1] samples at the file's rate
        (the extractor already guarantees 16 kHz)."""
        import io as _io
        import wave
        import numpy as np
        with wave.open(_io.BytesIO(wav_bytes), "rb") as w:
            if w.getsampwidth() != 2:
                raise ASRError("faster-whisper input must be 16-bit PCM wav")
            data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        return data.astype("float32") / 32768.0

    def _ensure_model(self):
        if self._model is not None:
            return self._model
        try:
            from faster_whisper import WhisperModel
        except ImportError as e:
            raise ASRError("faster-whisper is not installed",
                           "pip install faster-whisper") from e
        dev, ct = self.device, self.compute_type
        if dev == "auto":
            dev = "cuda" if _cuda_ok() else "cpu"
        if ct == "auto":
            ct = "int8_float16" if dev == "cuda" else "int8"
        try:
            self._model = WhisperModel(self.model_size, device=dev,
                                       compute_type=ct)
        except Exception as e:                              # noqa: BLE001
            raise ASRError(f"could not load faster-whisper {self.model_size!r} "
                           f"on {dev}: {e}", "try MINDMAP_FW_DEVICE=cpu") from e
        return self._model

    def transcribe_all(self, wav_bytes, *, language="en", progress=None,
                       cancel=None):
        model = self._ensure_model()
        # Feed decoded float32 samples directly — this avoids faster-whisper's
        # PyAV audio decode (which breaks across PyAV versions) and reuses the
        # 16 kHz mono PCM wav the extraction step already produced.
        import numpy as np
        samples = self._wav_to_f32(wav_bytes)
        kwargs = {"vad_filter": True, "beam_size": 5}
        if language:
            kwargs["language"] = language
        try:
            segments, info = model.transcribe(samples, **kwargs)
        except Exception as e:                              # noqa: BLE001
            raise ASRError(f"faster-whisper failed: {e}",
                           "reinstall faster-whisper or use the OpenAI-compat backend")
        dur = float(getattr(info, "duration", 0.0) or 0.0)
        out = []
        for s in segments:
            if cancel and cancel():
                raise ASRCancel()
            txt = str(s.text).strip()
            if txt:
                out.append((float(s.start), txt))
            if progress and dur:
                progress(min(1.0, float(s.end) / dur), "Transcribing",
                         f"{int(s.end)}s / {int(dur)}s")
        if progress:
            progress(1.0, "Transcribed", "")
        return out


def _cuda_ok() -> bool:
    try:
        import ctranslate2
        return bool(ctranslate2.get_cuda_device_count())
    except Exception:
        return False


# --------------------------------------------------------------------- resolver
BACKEND_NAMES = ("auto", "ollama", "openai-compat", "faster-whisper")


def make_backend(kind: str = "", *, client=None, asr_model=None,
                 url=None, key=None):
    """Pick a backend by name; 'auto'/'': env/explicit OpenAI-compat URL →
    installed faster-whisper → Ollama. `client` is an ollama.Client (for the
    ollama backend). `url`/`key`/`asr_model` override the MINDMAP_ASR_* env for
    the openai-compat backend (the GUI passes dialog values, the worker thread
    resolves so no network happens on the GUI thread). Raises ASRError with an
    install hint when the chosen backend is unavailable."""
    kind = (kind or os.environ.get("MINDMAP_ASR_BACKEND") or "auto").strip().lower()
    url = url or os.environ.get("MINDMAP_ASR_URL", "").strip()
    key = key or os.environ.get("MINDMAP_ASR_KEY", "")

    def _openai():
        if not url:
            return None
        return OpenAICompatBackend(url, asr_model
                                   or os.environ.get("MINDMAP_ASR_MODEL",
                                                     "whisper-1"), key)

    def _fw():
        if not FasterWhisperBackend.installed():
            return None
        return FasterWhisperBackend(
            asr_model or os.environ.get("MINDMAP_FW_MODEL", "large-v3"),
            os.environ.get("MINDMAP_FW_DEVICE", "auto"),
            os.environ.get("MINDMAP_FW_COMPUTE", "auto"))

    def _ollama():
        c = client
        if c is None:
            from mindmap.ai.ollama import Client
            c = Client()
        return OllamaBackend.resolve(c, asr_model)

    if kind == "openai-compat":
        b = _openai()
        if b is None:
            raise ASRError("openai-compat backend needs a server URL",
                           "set the URL (+ key + model) or pick another transcriber")
        return b
    if kind == "faster-whisper":
        b = _fw()
        if b is None:
            raise ASRError("faster-whisper is not installed",
                           "pip install faster-whisper")
        return b
    if kind == "ollama":
        return _ollama()
    # auto: strongest available
    return _openai() or _fw() or _ollama()


def describe(backend) -> str:
    return getattr(backend, "name", "unknown")

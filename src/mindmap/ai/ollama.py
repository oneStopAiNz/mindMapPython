"""Ollama HTTP client — stdlib only (no new pip deps; PLAN G6 honoured).

Talks to a local Ollama server (default http://127.0.0.1:11434, overridable
with MINDMAP_OLLAMA_URL). Three operations matter for the video distiller:

  * tags()          list the models actually installed on this machine —
                    ASR/chat model selection is DETECTION-driven, never a
                    hard pull from the registry (the official `whisper`
                    library name disappeared in 2026; community mirrors such
                    as mannix/whisper:large-v3-turbo fill the role).
  * transcribe()    whisper-family model, base64 wav in, text out.
                    Tries the `input` payload first, then the `images`
                    variant — both shapes appear across Ollama versions.
  * chat()          chat completion; chat_json() requests format=json.

A `transport` callable is injectable for tests: fn(method, path, payload)
-> decoded-json dict. Every public method checks the `cancel` callback
between request units and raises Cancelled, which the pipeline surfaces as
"import cancelled" instead of an error.
"""

from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request

DEFAULT_BASE_URL = "http://127.0.0.1:11434"
PULL_HINT = "ollama pull mannix/whisper:large-v3-turbo"


class OllamaError(RuntimeError):
    """Any failure talking to (or asking) the Ollama server. `.hint` carries
    the exact follow-up command users should run, for the status bar."""

    def __init__(self, message: str, hint: str = ""):
        super().__init__(message if not hint else f"{message} — {hint}")
        self.hint = hint


class ServerDown(OllamaError):
    def __init__(self, url: str, detail: str = ""):
        super().__init__(f"Ollama server not reachable at {url}"
                         + (f" ({detail})" if detail else ""),
                         "start it with `ollama serve` (desktop app counts)")


class ModelMissing(OllamaError):
    pass


class Cancelled(OllamaError):
    def __init__(self, where: str = ""):
        super().__init__("ollama request cancelled"
                         + (f" ({where})" if where else ""))


def base_url() -> str:
    return (os.environ.get("MINDMAP_OLLAMA_URL") or DEFAULT_BASE_URL).rstrip("/")


# ----------------------------------------------------------- model detection
def is_asr_model(name: str) -> bool:
    return "whisper" in str(name).lower()


def _rank_asr(names) -> list:
    """Better-quality first: large/turbo beat base/small/tiny mirrors."""
    def key(n):
        low = n.lower()
        score = 0
        for token, pts in (("large", 6), ("turbo", 4), ("medium", 3),
                           ("base", 2), ("small", 1), ("tiny", 0)):
            if token in low:
                score += pts
        return (-score, low)
    return sorted([n for n in names if is_asr_model(n)], key=key)


# Preference order for the distiller; first name CONTAINING a token wins.
CHAT_PREFERENCES = (
    "qwen3", "llama3.3", "llama3.2", "llama3.1", "qwen2.5", "gemma3",
    "mistral", "phi4", "phi-4", "phi", "llama", "gemma",
)
_CHAT_SKIP = ("whisper", "embed", "clip", "rerank", "rnn", "guard", "bge")


def _size_of(name: str) -> float:
    """Rough parameter count in billions from a model name (qwen2.5:3b…, 7b…)."""
    import re as _re
    m = _re.search(r"(\d+(?:\.\d+)?)\s*b", name.lower())
    return float(m.group(1)) if m else 0.0


def pick_chat(names) -> str | None:
    """Best chat model by family preference, largest parameter size first."""
    pool = [str(n) for n in names
            if not any(s in str(n).lower() for s in _CHAT_SKIP)]
    for pref in CHAT_PREFERENCES:
        hits = [n for n in pool if pref in n.lower()]
        if hits:
            return max(hits, key=_size_of)
    return pool[0] if pool else None


# -------------------------------------------------------------------- client
class Client:
    def __init__(self, url: str | None = None, timeout: float = 600.0,
                 transport=None, cancel=None):
        self.url = (url or base_url()).rstrip("/")
        self.timeout = float(os.environ.get("MINDMAP_OLLAMA_TIMEOUT") or timeout)
        self._transport = transport                      # test seam
        self._cancel = cancel or (lambda: False)

    # ------------------------------------------------------------ plumbing
    def _check_cancel(self, where=""):
        try:
            if self._cancel():
                raise Cancelled(where)
        except TypeError:
            raise

    def _http(self, method: str, path: str, payload: dict | None = None) -> dict:
        self._check_cancel(path)
        if self._transport is not None:
            return self._transport(method, path, payload) or {}
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(self.url + path, data=body, method=method)
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                raw = r.read()
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            raise OllamaError(f"ollama {method} {path} -> HTTP {e.code}: {detail}",
                              _http_hint(path, detail)) from e
        except urllib.error.URLError as e:
            raise ServerDown(self.url, str(getattr(e, "reason", e))[:120]) from e
        try:
            return json.loads(raw.decode("utf-8"))
        except ValueError as e:
            raise OllamaError(f"ollama returned non-JSON for {path}", str(e)[:120])

    # ------------------------------------------------------------ public api
    def tags(self) -> list:
        """Model names installed on the server (short form, e.g. 'qwen2.5:1.5b')."""
        doc = self._http("GET", "/api/tags")
        return [m.get("name") or m.get("model") or "" for m in doc.get("models", [])
                if (m.get("name") or m.get("model"))]

    def ping(self, timeout: float = 4.0) -> bool:
        try:
            old = self.timeout
            self.timeout = min(old, timeout)
            try:
                self.tags()
            finally:
                self.timeout = old
            return True
        except OllamaError:
            return False

    def select_asr(self, preferred: str | None = None) -> str:
        names = self.tags()
        if preferred:
            hit = next((n for n in names if n.lower() == preferred.lower()
                        or preferred.lower() in n.lower()), None)
            if hit:
                return hit
            raise ModelMissing(f"whisper model {preferred!r} is not installed",
                               f"ollama pull {preferred}")
        ranked = _rank_asr(names)
        if ranked:
            return ranked[0]
        raise ModelMissing("no Whisper (audio) model found in Ollama", PULL_HINT)

    def select_chat(self, preferred: str | None = None) -> str:
        names = self.tags()
        if preferred:
            hit = next((n for n in names if n.lower() == preferred.lower()
                        or preferred.lower() in n.lower()), None)
            if hit:
                return hit
            raise ModelMissing(f"chat model {preferred!r} is not installed",
                               f"ollama pull {preferred}")
        got = pick_chat(names)
        if got:
            return got
        raise ModelMissing("no chat model found in Ollama",
                           "ollama pull qwen2.5:3b (or any instruct model)")

    def transcribe(self, wav_bytes: bytes, model: str, language: str = "en") -> str:
        """One whisper pass over a small wav (keep under ~30 s). Different
        Ollama-family servers accept audio through different endpoints, so try
        every real shape and return the first that yields text:

          1. /api/generate  {input: b64}          — stock Ollama whisper
          2. /api/generate  {images: [b64]}        — earlier audio builds
          3. /v1/audio/transcriptions (multipart)  — xOllama / OpenAI-compat
             (llama.cpp, whisper.cpp) local servers

        A model that 'does not support audio' on all three means the weights
        are present but the server engine cannot run them — surfaced verbatim
        so the user knows to install xOllama or pull a runnable whisper."""
        b64 = base64.b64encode(wav_bytes).decode("ascii")
        errs: list[str] = []
        for payload in (
            {"model": model, "input": b64, "stream": False},
            {"model": model, "images": [b64], "prompt": "", "stream": False},
        ):
            try:
                doc = self._http("POST", "/api/generate", payload)
                text = str(doc.get("response") or "").strip()
                if text:
                    return text
                errs.append("/api/generate returned no text")
            except Cancelled:
                raise
            except OllamaError as e:
                errs.append(str(e).split(" — ")[0][:160])
        try:
            text = self._transcribe_openai(wav_bytes, model, language)
            if text:
                return text
            errs.append("/v1/audio/transcriptions returned no text")
        except Cancelled:
            raise
        except OllamaError as e:
            errs.append(str(e).split(" — ")[0][:160])
        raise OllamaError(
            f"whisper model {model!r} could not transcribe via any endpoint "
            f"({' | '.join(errs)})",
            "stock Ollama has no runnable ASR in 2026 — serve the model with "
            "xOllama (OpenAI-compat audio) or pull a whisper model that "
            "supports audio input, and set MINDMAP_OLLAMA_URL accordingly")

    def _transcribe_openai(self, wav_bytes: bytes, model: str,
                           language: str = "en") -> str:
        """POST the OpenAI-compatible multipart audio endpoint. Returns the
        {"text": …} body, or raises OllamaError on transport/HTTP failure."""
        self._check_cancel("/v1/audio/transcriptions")
        if self._transport is not None:      # test seam: hand it a pseudo payload
            doc = self._transport("POST", "/v1/audio/transcriptions",
                                  {"model": model, "bytes": len(wav_bytes)})
            return str(doc.get("text") or "").strip()
        boundary = "----mindmapwav"
        head = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"model\""
                f"\r\n\r\n{model}\r\n"
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
                f"filename=\"chunk.wav\"\r\nContent-Type: audio/wav\r\n\r\n").encode()
        if language:
            head += (f"--{boundary}\r\nContent-Disposition: form-data; "
                     f"name=\"language\"\r\n\r\n{language}\r\n").encode()
        body = head + wav_bytes + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(self.url + "/v1/audio/transcriptions",
                                     data=body, method="POST")
        req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                doc = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            detail = ""
            try:
                detail = e.read().decode("utf-8", "replace")[:200]
            except Exception:
                pass
            raise OllamaError(f"/v1/audio/transcriptions -> HTTP {e.code}: {detail}")
        except (urllib.error.URLError, ValueError) as e:
            raise OllamaError(f"/v1/audio/transcriptions failed: {e}")
        return str(doc.get("text") or "").strip()

    def chat_json(self, model: str, system: str, user: str,
                  max_tokens: int = 2048, temperature: float = 0.1,
                  think: bool = False) -> str:
        payload = {
            "model": model, "stream": False, "format": "json",
            "options": {"temperature": temperature, "num_predict": max_tokens},
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
        }
        # MINDMAP_NUM_CTX pins the context budget PER REQUEST (Ollama's server
        # default used to be a silent 4096, truncating distill prompts). Sent
        # ONLY when set, so a server already configured with OLLAMA_CONTEXT_*
        # is never overridden downward — and never raised beyond the model's
        # own window.
        ctx = os.environ.get("MINDMAP_NUM_CTX", "").strip()
        if ctx.isdigit() and int(ctx) > 0:
            payload["options"]["num_ctx"] = int(ctx)
        # Hybrid-thinking models (qwen3/qwen3.5, deepseek-r1) would spend the
        # num_predict budget on reasoning tokens and truncate the JSON, so
        # opt out explicitly. Servers that predate the field ignore it; if
        # one rejects it, retry plain (same tolerance as transcribe()).
        payload["think"] = bool(think)
        try:
            doc = self._http("POST", "/api/chat", payload)
        except OllamaError as e:
            if "think" not in str(e).lower():
                raise
            payload.pop("think")
            doc = self._http("POST", "/api/chat", payload)
        msg = doc.get("message") or {}
        text = str(msg.get("content") or doc.get("response") or "").strip()
        if not text:
            raise OllamaError(f"chat model {model!r} returned an empty completion",
                              "pick a larger instruct model in the import dialog")
        return text


def _http_hint(path: str, detail: str) -> str:
    low = detail.lower()
    if "model" in low and ("not found" in low or "does not exist" in low):
        return "ollama pull " + (path.split("model=")[-1] or "<model>")
    return ""

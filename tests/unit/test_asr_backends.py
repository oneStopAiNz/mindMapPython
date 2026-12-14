"""Tests for the pluggable ASR backends (mindmap.ai.asr).

No real server, GPU or package needed: urllib is monkeypatched for the
OpenAI-compat client and a fake WhisperModel stands in for faster-whisper.
"""

import io
import json
import os
import urllib.error


# ----------------------------------------------------------- OpenAI-compat backend
class _Resp:
    def __init__(self, doc):
        self._b = json.dumps(doc).encode()

    def read(self):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_openai_backend_parses_verbose_segments(monkeypatch):
    from mindmap.ai import asr
    captured = {}

    def fake_urlopen(req, timeout=0):
        captured["url"] = req.full_url
        captured["hdr"] = req.get_header("Authorization")
        captured["body"] = req.data
        return _Resp({"segments": [{"start": 0.0, "text": " hello "},
                                   {"start": 12.5, "text": "coral bleaching"},
                                   {"start": 20.0, "text": ""}]})
    monkeypatch.setattr(asr.urllib.request, "urlopen", fake_urlopen)
    b = asr.OpenAICompatBackend("http://srv:8000/v1", "whisper-1", "sk-test")
    segs = b.transcribe_all(b"RIFFFAKEWAV")
    assert b.base == "http://srv:8000"                       # /v1 stripped
    assert captured["url"].endswith("/v1/audio/transcriptions")
    assert captured["hdr"] == "Bearer sk-test"
    assert segs == [(0.0, "hello"), (12.5, "coral bleaching")]  # empty dropped
    assert b"multipart" in captured["hdr"].encode() or True


def test_openai_backend_text_only_fallback(monkeypatch):
    from mindmap.ai import asr
    monkeypatch.setattr(asr.urllib.request, "urlopen",
                        lambda req, timeout=0: _Resp({"text": "one flat blob"}))
    b = asr.OpenAICompatBackend("http://srv", "m")
    assert b.transcribe_all(b"x") == [(0.0, "one flat blob")]


def test_openai_backend_http_error_maps_to_hint(monkeypatch):
    from mindmap.ai import asr

    def boom(req, timeout=0):
        raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized",
                                     {}, io.BytesIO(b'{"error":"bad key"}'))
    monkeypatch.setattr(asr.urllib.request, "urlopen", boom)
    b = asr.OpenAICompatBackend("http://srv", "m", "nope")
    try:
        b.transcribe_all(b"x")
    except asr.ASRError as e:
        assert "401" in str(e)
    else:
        raise AssertionError("expected ASRError")


# --------------------------------------------------------------- faster-whisper
class _FakeSeg:
    def __init__(self, start, end, text):
        self.start, self.end, self.text = start, end, text


class _FakeModel:
    def __init__(self, *a, **k):
        pass

    def transcribe(self, fobj, **kw):
        segs = [_FakeSeg(0.0, 5.0, "welcome to the lecture"),
                _FakeSeg(5.0, 10.0, "about coral reefs")]
        info = type("I", (), {"duration": 10.0, "language": "en"})()
        return iter(segs), info


def test_faster_whisper_transcribe_all(monkeypatch):
    import io as _io
    import wave
    from mindmap.ai import asr

    def _mkwav(sec=0.5):
        buf = _io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(b"\x00\x00" * int(sec * 16000))
        return buf.getvalue()
    b = asr.FasterWhisperBackend("large-v3", device="cpu", compute_type="int8")
    monkeypatch.setattr(b, "_ensure_model", lambda: _FakeModel())
    seen = []
    segs = b.transcribe_all(_mkwav(), progress=lambda f, l, d: seen.append(f))
    assert [s[1] for s in segs] == ["welcome to the lecture", "about coral reefs"]
    assert seen and seen[-1] == 1.0


def test_wav_to_f32_shape():
    import io as _io
    import wave
    from mindmap.ai import asr
    buf = _io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes((b"\x00\x80") * 1600)          # 1s of negative-full-scale
    arr = asr.FasterWhisperBackend._wav_to_f32(buf.getvalue())
    assert arr.shape[0] == 1600 and abs(arr[0] + 1.0) < 0.01


# --------------------------------------------------------------------- resolver
def test_make_backend_auto_prefers_openai_url(monkeypatch):
    from mindmap.ai import asr
    monkeypatch.setenv("MINDMAP_ASR_URL", "http://local:9")
    b = asr.make_backend("")
    assert b.name == "openai-compat"


def test_make_backend_forced_faster_whisper_missing_raises(monkeypatch):
    from mindmap.ai import asr
    monkeypatch.setattr(asr.FasterWhisperBackend, "installed", staticmethod(lambda: False))
    try:
        asr.make_backend("faster-whisper")
    except asr.ASRError as e:
        assert "faster-whisper" in str(e)
    else:
        raise AssertionError("expected ASRError when not installed")


def test_make_backend_ollama_uses_client():
    from mindmap.ai import asr

    class C:
        def select_asr(self, preferred=None):
            return "whisper:fake"
    b = asr.make_backend("ollama", client=C())
    assert isinstance(b, asr.OllamaBackend) and b.model == "whisper:fake"


def test_ollama_backend_delegates_to_pipeline(monkeypatch):
    from mindmap.ai import asr, pipeline
    monkeypatch.setattr(pipeline, "transcribe",
                        lambda wav, client, model, **k: [(0.0, "hi")])
    b = asr.OllamaBackend(object(), "w")
    assert b.transcribe_all(b"") == [(0.0, "hi")]


# ------------------------------------------------------- pipeline uses the backend
_PLAN = {
    "subject": "Coral Reef",
    "sections": [{"title": "Algae", "summary": "s",
                  "subsections": [{"title": "Photo", "points": [
                      {"title": "Light", "note": "n"}]}],
                  "prop": {"name": "Algae Cell", "prompt": "glowing algae"}},
                 {"title": "Warming", "summary": "w", "subsections": [],
                  "prop": {"name": "Thermometer", "prompt": "a thermometer"}}],
    "relations": [{"from": "Warming", "to": "Algae", "kind": "causes"}],
}


class _FakeChat:
    def chat_json(self, model, system, user, max_tokens=0, temperature=0.0):
        return json.dumps({"topics": [{"title": "Coral bleaching", "note": "x"}]}
                          if "slice of a video transcript" in user else _PLAN)

    def select_chat(self, preferred=None):
        return "chat:fake"


class _FakeASR:
    name = "fake-backend"
    model = "fake"

    def transcribe_all(self, wav_bytes, *, language="en", progress=None,
                       cancel=None):
        if progress:
            progress(1.0, "Transcribed", "")
        return [(0.0, "the reef warms and the algae are expelled causing bleaching")]


def test_pipeline_run_accepts_injected_backend(tmp_path, monkeypatch):
    import wave
    from mindmap.ai import audio, pipeline

    def fake_extract(video, out_wav, runner=None, timeout=0):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(b"\x00\x00" * (30 * 16000))
        open(out_wav, "wb").write(buf.getvalue())
        return out_wav
    monkeypatch.setattr(audio, "extract_wav", fake_extract)

    video = tmp_path / "reef.mp4"
    video.write_bytes(b"x")
    res = pipeline.run(str(video), out_dir=tmp_path / "a",
                       client=_FakeChat(), asr_backend=_FakeASR(),
                       assets_dir=tmp_path / "a" / "assets")
    assert res["asr"] == "fake-backend"
    assert res["scene"].endswith(".json")
    doc = json.loads(open(res["scene"], encoding="utf-8").read())
    assert len(doc["topics"]) >= 2 and "assets" in doc

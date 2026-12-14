"""Tests for the Qt-free mindmap.ai.* core of the video→mind-map feature.

The Ollama server and ffmpeg are never required: Client takes an injected
transport, and audio exposes pure chunk math. These cover the logic the whole
distill pipeline is built on.
"""

import io
import json
import wave


# ---------------------------------------------------------------- audio math
def _make_wav(seconds, rate=16000):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(seconds * rate))
    return buf.getvalue()


def test_plan_chunks_coverage_and_overlap():
    from mindmap.ai.audio import plan_chunks
    spans = plan_chunks(60.0, window=25.0, overlap=5.0)
    assert spans[0] == (0.0, 25.0)
    assert spans[1][0] == 20.0                      # advance = window - overlap
    assert all(spans[i][1] >= spans[i + 1][0] for i in range(len(spans) - 1))
    assert abs(spans[-1][1] - 60.0) < 1e-6
    assert plan_chunks(0) == []


def test_plan_chunks_short_input_is_single_window():
    from mindmap.ai.audio import plan_chunks
    assert plan_chunks(10.0, window=25.0, overlap=2.0) == [(0.0, 10.0)]


def test_slice_wav_duration_matches_window():
    from mindmap.ai.audio import slice_wav, wav_duration
    data = _make_wav(30.0)
    assert abs(wav_duration(data) - 30.0) < 0.01
    seg = slice_wav(data, 3.0, 8.0)
    assert abs(wav_duration(seg) - 5.0) < 0.01


def test_slice_wav_rejects_bad_shape():
    from mindmap.ai.audio import AudioError, slice_wav
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00\x00\x00" * 100)
    try:
        slice_wav(buf.getvalue(), 0.0, 1.0)
    except AudioError:
        pass
    else:
        raise AssertionError("stereo wav must not slice")


def test_find_ffmpeg_env_points_at_nothing():
    import os
    from mindmap.ai.audio import AudioError, find_ffmpeg
    old = os.environ.get("MINDMAP_FFMPEG")
    os.environ["MINDMAP_FFMPEG"] = "Z:/definitely/not/here.exe"
    try:
        find_ffmpeg()
    except AudioError:
        pass
    else:
        raise AssertionError("bad MINDMAP_FFMPEG must raise")
    finally:
        if old is None:
            del os.environ["MINDMAP_FFMPEG"]
        else:
            os.environ["MINDMAP_FFMPEG"] = old


# ---------------------------------------------------------------- ollama client
def test_rank_asr_prefers_large():
    from mindmap.ai.ollama import _rank_asr
    ranked = _rank_asr(["whisper:tiny", "mannix/whisper:large-v3-turbo",
                        "whisper-base", "qwen3:4b"])
    assert ranked[0] == "mannix/whisper:large-v3-turbo"
    assert "qwen3:4b" not in ranked


def test_pick_chat_skips_asr_and_embeddings():
    from mindmap.ai.ollama import pick_chat
    got = pick_chat(["whisper-large-v3-turbo", "nomic-embed-text", "qwen3:4b"])
    assert got == "qwen3:4b"
    assert pick_chat(["whisper:tiny"]) is None


def _client_with(handler):
    from mindmap.ai.ollama import Client

    def transport(method, path, payload):
        return handler(method, path, payload)
    return Client(url="http://test", transport=transport)


def test_client_tags_and_chat_json():
    seen = {}

    def h(method, path, payload):
        if path == "/api/tags":
            return {"models": [{"name": "qwen3:4b"}, {"name": "whisper:tiny"}]}
        if path == "/api/chat":
            seen.update(payload or {})
            return {"message": {"content": '{"ok":true}'}}
        raise AssertionError(path)
    c = _client_with(h)
    assert c.tags() == ["qwen3:4b", "whisper:tiny"]
    out = c.chat_json("qwen3:4b", "sys", "user")
    assert json.loads(out) == {"ok": True}
    assert seen["format"] == "json" and seen["stream"] is False
    assert seen["think"] is False          # hybrid-thinking models must not
                                           # spend num_predict on reasoning
    assert seen["messages"][0]["role"] == "system"


def test_chat_json_retries_when_server_rejects_think():
    from mindmap.ai.ollama import Client, OllamaError
    seen = []

    def transport(m, p, payload):
        if p != "/api/chat":
            raise AssertionError(p)
        seen.append("think" in payload)     # by value: retry mutates the dict
        if "think" in payload:
            raise OllamaError("unknown field: think")
        return {"message": {"content": '{"ok":true}'}}
    c = Client(url="http://test", transport=transport)
    out = c.chat_json("qwen3:4b", "sys", "user")
    assert json.loads(out) == {"ok": True}
    assert seen == [True, False]


def test_client_transcribe_sends_base64_and_returns_text():
    import base64
    cap = {}

    def h(method, path, payload):
        cap["payload"] = payload
        return {"response": "  hello world  "}
    c = _client_with(h)
    got = c.transcribe(b"RIFFfakewav", "whisper:tiny")
    assert got == "hello world"
    assert base64.b64decode(cap["payload"]["input"]) == b"RIFFfakewav"


def test_client_transcribe_falls_back_to_images_shape():
    # some Ollama builds reject the `input` audio field; the client must retry
    # with the `images` shape before declaring failure
    from mindmap.ai.ollama import Client, OllamaError
    seen = []

    def transport(m, p, payload):
        if "input" in payload:
            raise OllamaError("input not accepted here")
        seen.append(payload)
        return {"response": "via images"}
    c = Client(url="http://test", transport=transport)
    assert c.transcribe(b"x", "whisper") == "via images"
    assert "images" in seen[0]


def test_server_down_maps_to_friendly_error():
    from mindmap.ai.ollama import Client, ServerDown

    def transport(m, p, payload):
        raise ServerDown("http://127.0.0.1:11434", "ConnectionRefusedError")
    c = Client(url="http://127.0.0.1:11434", transport=transport)
    try:
        c.tags()
    except ServerDown as e:
        assert "ollama serve" in str(e)
    else:
        raise AssertionError("expected ServerDown")


def test_cancel_between_units():
    from mindmap.ai.ollama import Cancelled, Client

    def transport(m, p, payload):
        return {}
    c = Client(url="http://test", transport=transport, cancel=lambda: True)
    try:
        c.tags()
    except Cancelled:
        pass
    else:
        raise AssertionError("expected Cancelled")


def test_select_asr_requires_pull_hint():
    from mindmap.ai.ollama import Client, ModelMissing

    def transport(m, p, payload):
        return {"models": [{"name": "llama3.2:3b"}]}
    c = Client(url="http://test", transport=transport)
    try:
        c.select_asr()
    except ModelMissing as e:
        assert "ollama pull" in str(e)
    else:
        raise AssertionError("expected ModelMissing")


# ---------------------------------------------------------------- distill core
def test_salvage_json_plain():
    from mindmap.ai.distill import salvage_json
    assert salvage_json('{"a": 1}') == {"a": 1}


def test_salvage_json_fenced_and_prose():
    from mindmap.ai.distill import salvage_json
    doc = salvage_json('Sure!\n```json\n{"a": {"b": [1,2]}}\n```\nHope that helps')
    assert doc == {"a": {"b": [1, 2]}}


def test_salvage_json_repairs_trailing_comma():
    from mindmap.ai.distill import salvage_json
    assert salvage_json('{"a": 1, "b": [2, 3,],}') == {"a": 1, "b": [2, 3]}


def test_salvage_json_prefers_balanced_object():
    from mindmap.ai.distill import salvage_json
    doc = salvage_json('noise { "a": {"nested": "x}"} } trailing')
    assert doc == {"a": {"nested": "x}"}}


def test_salvage_json_raises_on_garbage():
    from mindmap.ai.distill import DistillError, salvage_json
    try:
        salvage_json("no json at all here")
    except DistillError:
        pass
    else:
        raise AssertionError("expected DistillError")


def test_normalize_relation_kind():
    from mindmap.ai.distill import normalize_relation_kind as n
    assert n("Causes") == "causes"
    assert n("results in") == "leads_to"
    assert n("vs") == "contrasts_with"
    assert n("made of") == "relates_to"          # unknown -> relates_to


def test_clamp_words():
    from mindmap.ai.distill import clamp_words
    assert clamp_words("one two three four five six", max_words=4) == "one two three four"
    assert len(clamp_words("x" * 100, max_chars=20)) <= 20


# ---------------------------------------------------------------- stub authoring
def test_slugify():
    from mindmap.ai.stubglb import slugify
    assert slugify("  The Big Wave! ") == "the-big-wave"
    assert slugify("a/b\\c:d") == "abcd"          # Windows-illegal chars removed
    assert slugify("   ") == "asset"


def test_stub_writes_glb_and_sidecar(tmp_path):
    from mindmap.ai.stubglb import write_stub
    rec = write_stub(tmp_path, "Ocean Current", "a swirling blue current",
                     section="Physics", source="lecture.mp4")
    assert (tmp_path / "ocean-current.glb").exists()
    assert (tmp_path / "ocean-current.prompt.txt").exists()
    assert rec["created_glb"] is True
    sidecar = (tmp_path / "ocean-current.prompt.txt").read_text(encoding="utf-8")
    assert "swirling blue current" in sidecar and "Ocean Current" in sidecar


def test_stub_never_clobbers_existing_glb(tmp_path):
    from mindmap.ai.stubglb import write_stub
    (tmp_path).mkdir(parents=True, exist_ok=True)
    glb = tmp_path / "ocean-current.glb"
    glb.write_bytes(b"CUSTOMUSERBYTES")
    rec = write_stub(tmp_path, "Ocean Current", "p")
    assert rec["created_glb"] is False
    assert glb.read_bytes() == b"CUSTOMUSERBYTES"
    assert (tmp_path / "ocean-current.prompt.txt").exists()   # sidecar still refreshes


def test_stub_glb_is_quarantined_as_stub(tmp_path):
    """Stubs must NOT render: their pedestal slab sits flush on y=0 and clips
    the ground, so the pipeline quarantines them (outliner shows "failed")
    until a real model replaces the file."""
    from mindmap.ai.stubglb import write_stub
    from mindmap.assets.glb import AssetError, STUB_SHA1, file_sha1, load_payload
    rec = write_stub(tmp_path, "Coral Polyp", "a pink polyp")
    # pin: the bytes the CURRENT stubglb+trimesh write are a registered stub
    assert file_sha1(rec["glb"]) in STUB_SHA1
    try:
        load_payload(rec["glb"])
        raise AssertionError("stub must not load")
    except AssetError as e:
        assert e.kind == "stub"

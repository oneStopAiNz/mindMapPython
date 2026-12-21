"""Subtitle ingestion for the video import (2026-12-21).

VTT/SRT parsing (what real downloads contain), discovery next to the video,
and pipeline.run distilling from cues with ffmpeg/whisper never touched.
Qt-free; FakeClient + the mini plan are reused from test_video_pipeline.py.
"""

import json

from test_video_pipeline import FakeClient

# a manual-captions VTT in exactly the shape yt-dlp leaves on disk: header
# fields, settings after the arrow, speaker dashes, a multi-line cue, a NOTE
# block and inline timing/voice tags
VTT = """WEBVTT
Kind: captions
Language: en

00:00:00.000 --> 00:00:01.290 align:start position:0%
- Welcome everyone.

00:00:01.290 --> 00:00:05.580
Can you hear me? I'm Mike Friedman,

00:00:05.580 --> 00:00:08.760
representing the Center
for Mathematics

NOTE a production note that must not leak into the transcript

00:10:05.580 --> 00:10:08.760
<c.bgWhite><00:10:06.000><v Speaker>Tagged words</v></c>
"""


# ------------------------------------------------------------------- parsing
def test_parse_vtt_cues_times_and_junk_stripping():
    from mindmap.ai.subtitles import parse_text
    segs = parse_text(VTT)
    assert [round(t, 2) for t, _ in segs] == [0.0, 1.29, 5.58, 605.58]
    assert segs[0][1] == "Welcome everyone."            # speaker dash dropped
    assert segs[2][1] == "representing the Center for Mathematics"
    assert segs[3][1] == "Tagged words"                 # inline tags dropped
    assert all("production note" not in txt for _, txt in segs)


def test_parse_srt_numbering_comma_millis_and_dashes():
    from mindmap.ai.subtitles import parse_text
    srt = ("1\n00:00:01,500 --> 00:00:04,000\nHello there\n\n"
           "2\n00:00:05,000 --> 00:00:07,000\n- Second line\n- continued here\n")
    assert parse_text(srt) == [(1.5, "Hello there"),
                               (5.0, "Second line continued here")]


def test_parse_dedupes_consecutive_identical_cues():
    from mindmap.ai.subtitles import parse_text
    txt = ("WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nsame words\n\n"
           "00:00:02.000 --> 00:00:03.000\nSAME WORDS\n\n"
           "00:00:03.000 --> 00:00:04.000\nnext words\n")
    assert [txt for _, txt in parse_text(txt)] == ["same words", "next words"]


def test_parse_empty_on_garbage():
    from mindmap.ai.subtitles import parse_text
    assert parse_text("just prose, no cues at all") == []
    assert parse_text("WEBVTT\nKind: captions\n") == []


def test_load_handles_bom_and_crlf(tmp_path):
    from mindmap.ai.subtitles import load
    f = tmp_path / "caps.vtt"
    f.write_bytes(VTT.replace("\n", "\r\n").encode("utf-8-sig"))
    segs = load(f)
    assert segs and segs[0][1] == "Welcome everyone."
    assert load(tmp_path / "missing.vtt") == []


# ------------------------------------------------------------------ discovery
def _mk(tmp_path, video, *subtitle_names):
    (tmp_path / video).write_bytes(b"x")
    for n in subtitle_names:
        (tmp_path / n).write_text("WEBVTT\n", encoding="utf-8")
    return tmp_path / video


def test_find_single_foreign_name_is_taken(tmp_path):
    from mindmap.ai.subtitles import find
    # the real-world case: lectureJepa.mp4 + 'Yann LeCun … [id].en-hash.vtt'
    # (no '|' in the name — Windows refuses to create those in tests)
    v = _mk(tmp_path, "lectureJepa.mp4",
            "Yann LeCun Self-Supervised Learning JEPA [yUmDRxV0krg].en-ehkg.vtt")
    assert find(v).name.endswith(".vtt")


def test_find_prefers_stem_match(tmp_path):
    from mindmap.ai.subtitles import find
    v = _mk(tmp_path, "lecture.mp4", "lecture.srt", "other-language.vtt")
    assert find(v).name == "lecture.srt"


def test_find_refuses_to_guess_among_unrelated(tmp_path):
    from mindmap.ai.subtitles import find
    v = _mk(tmp_path, "lecture.mp4", "talk.en.vtt", "talk.fr.vtt")
    assert find(v) is None
    assert find(tmp_path / "nowhere.mp4") is None


# ------------------------------------------------------------------- pipeline
def _fake_audio(monkeypatch, seconds: int = 30):
    """Stand in for ffmpeg: extract_wav writes a silent 16 kHz mono wav."""
    import io
    import wave
    from mindmap.ai import audio

    def fake_extract(video, out_wav, runner=None, timeout=0):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(b"\x00\x00" * (seconds * 16000))
        open(out_wav, "wb").write(buf.getvalue())
        return out_wav
    monkeypatch.setattr(audio, "extract_wav", fake_extract)


def test_pipeline_explicit_subtitles_skip_asr(tmp_path):
    from mindmap.ai import pipeline
    video = _mk(tmp_path, "lectureJepa.mp4")
    vtt = tmp_path / "some other name.vtt"
    vtt.write_text(VTT, encoding="utf-8")
    client = FakeClient()
    out = tmp_path / "analysis"
    res = pipeline.run(str(video), out_dir=out, client=client,
                       subtitles=str(vtt), assets_dir=out / "assets")
    assert client.transcribe_calls == 0          # whisper never ran
    assert res["asr"].startswith("subtitles:")
    assert res["segments"][0][1] == "Welcome everyone."
    cache = json.loads((out / "lectureJepa.transcript.json")
                       .read_text(encoding="utf-8"))
    assert cache["model"].startswith("subtitles:")
    doc = json.loads(open(res["scene"], encoding="utf-8").read())
    assert len(doc["topics"]) >= 4


def test_pipeline_explicit_subtitles_beat_stale_cache(tmp_path):
    from mindmap.ai import pipeline
    video = _mk(tmp_path, "reef.mp4")
    out = tmp_path / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    pipeline.write_transcript_cache(out / "reef.transcript.json",
                                    [(0.0, "cached whisper words")],
                                    model="whisper:fake", video=video)
    vtt = tmp_path / "reef.vtt"
    vtt.write_text(VTT, encoding="utf-8")
    c = FakeClient()
    res = pipeline.run(str(video), out_dir=out, client=c, subtitles=str(vtt),
                       assets_dir=out / "assets")
    assert res["segments"][0][1] == "Welcome everyone."   # cache was NOT reused
    assert c.transcribe_calls == 0


def test_pipeline_auto_detects_subtitles(tmp_path):
    from mindmap.ai import pipeline
    video = _mk(tmp_path, "lectureJepa.mp4", "Yann LeCun JEPA [id].en.vtt")
    subs = tmp_path / "Yann LeCun JEPA [id].en.vtt"
    subs.write_text(VTT, encoding="utf-8")
    client = FakeClient()
    res = pipeline.run(str(video), out_dir=tmp_path / "analysis", client=client,
                       assets_dir=tmp_path / "analysis" / "assets")
    assert client.transcribe_calls == 0
    assert res["asr"].startswith("subtitles:")


def test_pipeline_subtitles_false_forces_transcription(tmp_path, monkeypatch):
    from mindmap.ai import pipeline
    _fake_audio(monkeypatch)
    video = _mk(tmp_path, "lectureJepa.mp4", "captions.vtt")
    (tmp_path / "captions.vtt").write_text(VTT, encoding="utf-8")
    client = FakeClient()
    out = tmp_path / "analysis"
    res = pipeline.run(str(video), out_dir=out, client=client,
                       asr_kind="ollama", subtitles=False,
                       assets_dir=out / "assets")
    assert client.transcribe_calls > 0           # unticked means transcribe
    assert res["asr"] == "ollama"


def test_pipeline_unreadable_auto_subtitle_falls_back(tmp_path, monkeypatch):
    from mindmap.ai import pipeline
    _fake_audio(monkeypatch)
    video = _mk(tmp_path, "lecture.mp4")          # header-only vtt: no cues
    (tmp_path / "lecture.vtt").write_text("WEBVTT\nKind: captions\n",
                                          encoding="utf-8")
    client = FakeClient()
    out = tmp_path / "analysis"
    res = pipeline.run(str(video), out_dir=out, client=client,
                       asr_kind="ollama", assets_dir=out / "assets")
    assert client.transcribe_calls > 0           # fell through to whisper
    assert res["asr"] == "ollama"


def test_pipeline_explicit_bad_subtitles_raise(tmp_path):
    from mindmap.ai import pipeline
    video = _mk(tmp_path, "lecture.mp4")
    empty = tmp_path / "empty.vtt"
    empty.write_text("WEBVTT\n", encoding="utf-8")
    client = FakeClient()
    try:
        pipeline.run(str(video), out_dir=tmp_path / "a", client=client,
                     subtitles=str(empty))
    except pipeline.PipelineError as e:
        assert "no readable cues" in str(e)
    else:
        raise AssertionError("empty subtitle file must raise PipelineError")
    try:
        pipeline.run(str(video), out_dir=tmp_path / "a", client=client,
                     subtitles=str(tmp_path / "missing.vtt"))
    except pipeline.PipelineError as e:
        assert "not found" in str(e)
    else:
        raise AssertionError("missing subtitle file must raise PipelineError")
    assert client.transcribe_calls == 0

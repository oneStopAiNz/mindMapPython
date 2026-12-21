"""Tests for transcript timestamps + double-click video seek (§6.14, 2026-12-14).

Covers the timecode matcher, the player command builder/launcher (no real
process), the additive codec round-trip (video + topic time), tree2scene
stamping, and the viewport seek wiring.
"""

import json
import os


# --------------------------------------------------------------------- timecode
def test_format_tc():
    from mindmap.ai.timecode import format_tc
    assert format_tc(0) == "0:00"
    assert format_tc(75) == "1:15"
    assert format_tc(3725) == "1:02:05"


def test_parse_tc_variants():
    from mindmap.ai.timecode import parse_tc
    assert parse_tc("1:30") == 90.0
    assert parse_tc("0:02:30") == 150.0
    assert parse_tc(45) == 45.0
    assert parse_tc("45") == 45.0
    assert parse_tc("nonsense") is None
    assert parse_tc("10:01", max_seconds=600) is None   # over the clip length


def test_match_time_finds_segment_by_keywords():
    from mindmap.ai.timecode import match_time
    segs = [(0.0, "intro to the topic"),
            (30.0, "the transformer uses attention layers"),
            (60.0, "conclusion and results")]
    assert match_time("Attention Layers", segs) == 30.0
    assert match_time("zzz nothing", segs) is None


def test_attach_timestamps_mutates_plan_nodes():
    from mindmap.ai import timecode
    plan = {"subject": "x", "sections": [
        {"title": "Attention", "subsections": [
            {"title": "Layers", "points": [{"title": "Multi-head"}]}]}]}
    segs = [(0.0, "warmup"), (42.0, "attention and layers and multi head")]
    n = timecode.attach_timestamps(plan, segs)
    assert n >= 1
    assert plan["sections"][0]["t"] == 42.0


# --------------------------------------------------------------------- videojump
def test_build_cmd_per_player():
    from mindmap.ai.videojump import build_cmd
    assert build_cmd("mpv", "v.mp4", 90) == ["mpv", "--start=90", "v.mp4"]
    assert build_cmd("vlc", "v.mp4", 30)[:3] == ["vlc", "--start-time=30", "v.mp4"]
    fp = build_cmd("ffplay", "v.mp4", 10)
    assert "-ss" in fp and "10" in fp and fp[-1] == "v.mp4"


def test_launch_uses_seekable_player(tmp_path):
    from mindmap.ai import videojump
    vid = tmp_path / "clip.mp4"
    vid.write_bytes(b"x")
    cmds = []
    r = videojump.launch(str(vid), 45, player="mpv",
                         popen=lambda c: cmds.append(c),
                         startfile=lambda p: (_ for _ in ()).throw(AssertionError))
    assert r["seeked"] is True and r["player"] == "mpv"
    assert r["timecode"] == "0:45"
    assert cmds and "--start=45" in cmds[0]


def test_launch_falls_back_to_default_open(tmp_path):
    from mindmap.ai import videojump
    vid = tmp_path / "clip.mp4"
    vid.write_bytes(b"x")
    opened = []
    r = videojump.launch(str(vid), 12, player=None,
                         popen=lambda c: (_ for _ in ()).throw(AssertionError),
                         startfile=lambda p: opened.append(p))
    assert r["seeked"] is False and r["opened"] is True
    assert opened == [str(vid)] and r["timecode"] == "0:12"


def test_launch_missing_video(tmp_path):
    from mindmap.ai import videojump
    r = videojump.launch(str(tmp_path / "nope.mp4"), 5,
                         popen=lambda c: c, startfile=lambda p: p)
    assert r["opened"] is False


# ---------------------------------------------------------------- codec additive
def _minimal_state(with_time=True, with_video=True):
    t = {"uid": "u1", "pos": [0, 70, 0], "rot": [0, 0, 0],
         "scale": [50, 100, 50], "color": [1, 0, 0], "message": "M",
         "light_off": False, "overrides": {}}
    if with_time:
        t["time"] = 33.5
    state = {"camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
             "target": [0, 0, 0], "topics": [t], "links": [], "fillers": []}
    if with_video:
        state["video"] = "../clip.mp4"
    return state


def test_codec_time_video_roundtrip():
    from mindmap.io.scene_json import encode_scene, decode_scene
    doc = encode_scene(_minimal_state())
    assert doc["video"] == "../clip.mp4"
    assert doc["topics"][0]["time"] == 33.5
    rt = decode_scene(doc)
    assert rt["video"] == "../clip.mp4"
    assert rt["topics"][0]["time"] == 33.5


def test_codec_frozen_key_order_holds_without_time():
    from mindmap.io.scene_json import encode_scene
    doc = encode_scene(_minimal_state(with_time=False, with_video=False))
    assert list(doc["topics"][0].keys()) == [
        "posList", "colorList", "scaleList", "message", "addLight", "textMesh",
        "light", "topicBox", "links", "uid"]           # unchanged web shape
    assert "video" not in doc                          # additive-only


# --------------------------------------------------------------- tree2scene stamp
def test_tree2scene_carries_time_and_video():
    from mindmap.ai import tree2scene
    plan = {"subject": "Reef", "sections": [
        {"id": "S1", "title": "Algae", "t": 12.0, "subsections": [],
         "prop": {"name": "P", "prompt": "x"}}], "relations": []}
    state, counts = tree2scene.build_state(plan, fillers=[], video="../a.mp4")
    root = state["topics"][0]
    assert state["video"] == "../a.mp4"
    sect = next(t for t in state["topics"] if t.get("message", "").startswith("Algae"))
    assert sect["time"] == 12.0
    assert root.get("time") is None                    # root has no stamp


# --------------------------------------------------------------------- pipeline
class _Chat:
    def chat_json(self, model, system, user, **k):
        return json.dumps({"topics": [{"title": "Coral bleaching"}]}
                          if "slice of a video transcript" in user else {
                              "subject": "Coral Reef", "sections": [
                                  {"title": "Coral bleaching",
                                   "subsections": [],
                                   "prop": {"name": "Coral", "prompt": "p"}}],
                              "relations": []})

    def select_chat(self, preferred=None):
        return "chat:fake"


class _ASR:
    name = "fake"
    model = "m"

    def transcribe_all(self, wav_bytes, **k):
        return [(0.0, "intro"), (40.0, "coral bleaching from warming")]


def test_pipeline_stores_video_and_timestamps(tmp_path, monkeypatch):
    import io
    import wave
    from mindmap.ai import audio, pipeline

    def fake_extract(video, out_wav, runner=None, timeout=0):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(b"\x00\x00" * (10 * 16000))
        open(out_wav, "wb").write(buf.getvalue())
        return out_wav
    monkeypatch.setattr(audio, "extract_wav", fake_extract)

    video = tmp_path / "lecture.mp4"
    video.write_bytes(b"x")
    out = tmp_path / "analysis"
    res = pipeline.run(str(video), out_dir=out, client=_Chat(),
                       asr_backend=_ASR(), assets_dir=out / "assets")
    doc = json.loads(open(res["scene"], encoding="utf-8").read())
    assert doc.get("video", "").endswith("lecture.mp4")
    assert any("time" in t for t in doc["topics"])     # stamped topics


# ---------------------------------------------------------------- viewport seek
def test_viewport_seek_source_video(qapp, tmp_path, monkeypatch):
    from mindmap.app.viewport import Viewport
    vp = Viewport(); vp.resize(400, 300)
    vid = tmp_path / "clip.mp4"; vid.write_bytes(b"x")
    vp.source_video = str(vid)
    vp.scene_dir = str(tmp_path)
    calls = []
    from mindmap.ai import videojump

    def _fake_launch(path, sec, **k):
        calls.append((path, sec))
        return {"opened": True, "seeked": True, "player": "mpv",
                "timecode": "0:30", "message": "mpv → 0:30"}
    monkeypatch.setattr(videojump, "launch", _fake_launch)
    r = vp.seek_source_video(30)
    assert calls and calls[0][1] == 30
    assert r["seeked"] is True
    # unconfigured scene → no call, graceful message
    vp.source_video = ""
    r2 = vp.seek_source_video(5)
    assert r2["opened"] is False


# ------------------------------------------------------------------ outliner badge
def test_topic_badge_text():
    from mindmap.app.outliner import topic_badge
    assert topic_badge({"uid": "x"}) == ""
    assert topic_badge({"time": 83}) == "▶ 1:23"


def _row_map(panel):
    from mindmap.app.outliner import R_DESC

    def walk(item):
        for i in range(item.childCount()):
            c = item.child(i)
            yield c.data(0, R_DESC), (c.text(2), c.text(4))
            yield from walk(c)
    return dict(walk(panel.tree.invisibleRootItem()))


def test_outliner_seek_stamp_is_orange_in_the_time_column(qapp):
    from PySide6.QtCore import QObject, Signal
    from PySide6.QtGui import QColor
    from mindmap.app.outliner import OutlinePanel, SEEK_BADGE_COLOR

    class _VP(QObject):
        selection_changed = Signal()

        def __init__(self):
            super().__init__()
            self.topics = [
                {"uid": "s1", "message": "Intro", "time": 12.0,
                 "pos": [0, 70, 0], "scale": [50, 100, 50]},
                {"uid": "s2", "message": "Plain",
                 "pos": [0, 70, 0], "scale": [50, 100, 50]}]
            self.links = [{"a": "s1", "b": "s2"}]
            self.fillers = []
            self.asset_nodes = []
            self._sel = {"kind": None, "uid": None, "obj": None,
                         "filler": None, "adapter": None}

        def _topic(self, uid):
            return next((t for t in self.topics if t.get("uid") == uid), None)

        def _select_at(self, sel):
            return None

    panel = OutlinePanel(_VP())
    panel.refresh(force=True)
    rows = _row_map(panel)
    name1, badge1 = rows[("topic", "s1")]
    name2, badge2 = rows[("topic", "s2")]
    assert name1 == "Intro" and badge1 == "▶ 0:12"       # Time column (3)
    assert name2 == "Plain" and badge2 == ""             # plain topic: no stamp
    item = panel._index[("topic", "s1")]
    assert item.foreground(4).color() == QColor(SEEK_BADGE_COLOR)  # orange


def test_scene_signature_detects_time_change():
    from mindmap.app.outliner import scene_signature

    class V:
        asset_nodes, fillers, links = [], [], []
        topics = [{"uid": "a", "message": "X"}]
    plain = scene_signature(V())
    V.topics = [{"uid": "a", "message": "X", "time": 5.0}]
    assert scene_signature(V()) != plain              # rebuild triggers on stamp


# --------------------------------------------------------------------- hover hint
def test_hover_hint_reports_seekable_once(qapp, monkeypatch):
    from mindmap.app.viewport import Viewport
    vp = Viewport(); vp.resize(400, 300)
    node = {"uid": "s1", "message": "Intro", "time": 90.0}
    monkeypatch.setattr(vp, "pick", lambda x, y: ("topic", "s1"))
    monkeypatch.setattr(vp, "_topic", lambda uid: node)
    first = vp.hover_hint(10, 10)
    assert first is not None and "1:30" in first
    assert vp.hover_hint(10, 10) is None              # same text -> de-duped
    # non-stamped, meta-less topic yields nothing and clears the marker
    monkeypatch.setattr(vp, "_topic", lambda uid: {"uid": "s1"})
    assert vp.hover_hint(10, 10) is None
    assert vp._hover_seek_hint == ""


def test_hover_hint_badges_knowledge_fields(qapp, monkeypatch):
    """io/entity_meta: a node with notes/tags/documents gets a status badge,
    combined with the seekable hint when it is also a video topic."""
    from mindmap.app.viewport import Viewport
    vp = Viewport(); vp.resize(400, 300)
    node = {"uid": "m1", "message": "Latent", "time": 125.0,
            "notes": ["predicts in latent space", "avoids pixel reconstruction"],
            "tags": ["jepa", "world-models"],
            "documents": [{"name": "lecture.mp4", "file": "lecture.mp4"}]}
    monkeypatch.setattr(vp, "pick", lambda x, y: ("topic", "m1"))
    monkeypatch.setattr(vp, "_topic", lambda uid: node)
    hint = vp.hover_hint(10, 10)
    assert "2:05" in hint                          # seek part preserved
    assert "2 notes" in hint and "#jepa" in hint and "1 doc" in hint

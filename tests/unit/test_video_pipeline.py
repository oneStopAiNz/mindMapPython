"""Integration tests for the distill→scene flow using a scripted fake client.

No network, no ffmpeg, no Qt: a FakeClient returns canned JSON per endpoint,
an injected audio wav drives the transcribe path, and the produced scene.json
is checked against the exact contracts the codec + corpus tests enforce.
"""

import json


# --------------------------------------------------------- validate_plan shape
def test_validate_plan_clamps_and_drops_bogus():
    from mindmap.ai.distill import validate_plan
    dropped = []
    plan = {
        "subject": "one two three four five six seven",
        "sections": [{"id": f"S{i}", "title": f"Section {i}", "summary": "s",
                      "subsections": [{"id": f"S{i}.1", "title": f"Sub {i}",
                                       "points": [{"id": f"S{i}.1.1",
                                                  "title": "pt"}]}],
                      "prop": {"name": f"Prop {i}", "prompt": "p"}}
                     for i in range(1, 12)],                       # > MAX_SECTIONS
        "relations": [{"from": "S1", "to": "S2", "kind": "made_up_kind"},
                      {"from": "ghost", "to": "S3", "kind": "causes"}],
    }
    p = validate_plan(plan, warn=lambda m: dropped.append(m))
    assert len(p["subject"].split()) <= 5
    assert len(p["sections"]) == 8                                 # MAX_SECTIONS
    assert p["relations"][0]["kind"] == "relates_to"               # unmapped kind
    assert all(r["from"] != "ghost" for r in p["relations"])       # dropped endpoint
    assert any("dropped relation" in d for d in dropped)


def test_validate_plan_requires_sections():
    from mindmap.ai.distill import DistillError, validate_plan
    try:
        validate_plan({"subject": "x", "sections": []})
    except DistillError:
        pass
    else:
        raise AssertionError("empty plan must raise")


def test_validate_plan_string_sections_and_default_prop():
    from mindmap.ai.distill import validate_plan
    p = validate_plan({"subject": "Topic", "sections": ["just a title"]})
    assert p["sections"][0]["title"] == "just a title"
    assert p["sections"][0]["prop"]["prompt"]                    # auto prompt exists
    assert p["sections"][0]["id"] == "S1"


# ---------------------------------------------------------------- tree2scene
def _mini_plan():
    return {
        "subject": "Coral Reef Balance",
        "sections": [
            {"id": "S1", "title": "Algae", "summary": "feed coral",
             "subsections": [{"id": "S1.1", "title": "Photosynthesis",
                              "points": [{"id": "S1.1.1", "title": "Light",
                                          "note": "shallow"}]}],
             "prop": {"name": "Algae Cell", "prompt": "glowing algae"}},
            {"id": "S2", "title": "Warming", "summary": "bleaching",
             "subsections": [{"id": "S2.1", "title": "Heat", "points": []}],
             "prop": {"name": "Thermometer", "prompt": "a red thermometer"}},
            {"id": "S3", "title": "Recovery", "summary": "rebound",
             "subsections": [], "prop": {"name": "Baby Coral", "prompt": "polyp"}},
        ],
        "relations": [
            {"from": "S2", "to": "S1", "kind": "causes", "note": "heat kills algae"},
            {"from": "S1.1", "to": "S3", "kind": "leads_to"},
        ],
    }


def test_build_state_shape_and_links():
    from mindmap.ai import tree2scene
    state, counts = tree2scene.build_state(_mini_plan(), fillers=[],
                                          assets_dir="analysis/assets",
                                          scene_dir="analysis")
    assert counts["topics"] == len(state["topics"])
    uids = {t["uid"] for t in state["topics"]}
    assert len(uids) == len(state["topics"])                 # uids unique
    for l in state["links"]:
        assert l["a"] in uids and l["b"] in uids             # links resolve
    # connectors for both relations
    msgs = " ".join(t["message"] for t in state["topics"])
    assert "causes" in msgs and "leads to" in msgs
    # asset file paths are scene-relative posix
    for a in state["assets"]:
        assert a["file"].startswith("../") or "/" in a["file"]
        assert not a["file"].startswith("analysis/assets/assets")
    assert counts["lights"] <= 22


def test_build_state_deterministic():
    from mindmap.ai import tree2scene
    a, _ = tree2scene.build_state(_mini_plan(), seed=7, fillers=[])
    b, _ = tree2scene.build_state(_mini_plan(), seed=7, fillers=[])
    assert [t["pos"] for t in a["topics"]] == [t["pos"] for t in b["topics"]]
    assert [t["uid"] for t in a["topics"]] == [t["uid"] for t in b["topics"]]


def test_scene_document_matches_web_schema_contract():
    from mindmap.ai import tree2scene
    from mindmap.io.scene_json import decode_scene
    doc = tree2scene.scene_document(_mini_plan(), seed=1, fillers=[])
    # top-level contract fields
    assert set(doc) >= {"camera", "target", "topics", "fillers"}
    assert "position" in doc["camera"] and "rotation" in doc["camera"]
    assert list(doc)[:4] == ["fillers", "topics", "camera", "target"]
    for t in doc["topics"]:
        assert set(t) >= {"posList", "colorList", "scaleList", "message",
                          "addLight", "uid", "links", "topicBox", "textMesh",
                          "light"}
        assert set(t["topicBox"]) >= {"position", "rotation"}
        assert set(t["topicBox"]["rotation"]) >= {"_x", "_y", "_z", "_order"}
        assert set(t["light"]) >= {"intensity", "enabled"}
        for l in t["links"]:
            assert set(l) >= {"parent", "child", "helperPosition"}
    # round-trips through the decoder without loss of topic count
    assert len(decode_scene(doc)["topics"]) == len(doc["topics"])


def test_scene_filename():
    from mindmap.ai.tree2scene import scene_filename
    assert scene_filename("Coral Reef Ecosystem Balance") == \
        "coral_reef_ecosystem_balance.json"
    assert scene_filename("") == "video_mind_map.json"


# --------------------------------------------------------- pipeline transcript
def test_transcript_cache_roundtrip(tmp_path):
    from mindmap.ai.pipeline import (read_transcript_cache,
                                     write_transcript_cache)
    segs = [(0.0, "first line"), (25.0, "second line")]
    cache = tmp_path / "v.transcript.json"
    write_transcript_cache(cache, segs, model="whisper:tiny", video="v.mp4")
    got = read_transcript_cache(cache)
    assert [round(t) for t, _ in got] == [0, 25]
    assert got[1][1] == "second line"
    assert read_transcript_cache(tmp_path / "missing.json") is None


def test_de_overlap_dedupes_shared_tail():
    from mindmap.ai.pipeline import _de_overlap
    prev = "the reef is warming fast"
    new = "warming fast and corals bleach"
    assert _de_overlap(new, prev) == "and corals bleach"


# --------------------------------------------------------- full run with a fake
class FakeClient:
    """Scripted Ollama: whisper slices return fixed text; the chat endpoints
    return map candidates then a reduce plan (all valid JSON)."""

    def __init__(self):
        self.transcribe_calls = 0
        self.chat_calls = 0

    def select_asr(self, preferred=None):
        return "whisper:fake"

    def select_chat(self, preferred=None):
        return "qwen:fake"

    def transcribe(self, wav_bytes, model, language="en"):
        self.transcribe_calls += 1
        return f"segment number {self.transcribe_calls} about coral reefs"

    def chat_json(self, model, system, user, max_tokens=0, temperature=0.0):
        self.chat_calls += 1
        if "slice of a video transcript" in user:              # MAP prompt
            return json.dumps({
                "topics": [{"title": "Coral bleaching", "note": "heat stress",
                            "time": "00:03"},
                           {"title": "Zooxanthellae", "note": "symbiont algae",
                            "time": "00:10"}],
                "relations": [{"from": "heat", "to": "Coral bleaching",
                               "kind": "causes"}],
                "props": [{"name": "Coral", "prompt": "a branching coral"}]})
        return json.dumps(_mini_plan())                        # REDUCE prompt


def test_pipeline_run_end_to_end(tmp_path, monkeypatch):
    # a 60 s silent mono wav stands in for the video's extracted audio
    import io
    import wave
    from mindmap.ai import audio, pipeline

    def fake_extract(video, out_wav, runner=None, timeout=0):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(b"\x00\x00" * (60 * 16000))
        with open(out_wav, "wb") as f:
            f.write(buf.getvalue())
        return out_wav
    monkeypatch.setattr(audio, "extract_wav", fake_extract)

    video = tmp_path / "reef.mp4"
    video.write_bytes(b"not-a-real-video-but-exists")
    out = tmp_path / "analysis"
    client = FakeClient()
    stages = []
    result = pipeline.run(str(video), out_dir=out, client=client,
                          asr_kind="ollama",          # pin the fake ASR path
                          progress=lambda f, l, d: stages.append((f, l)),
                          assets_dir=out / "assets")

    scene = result["scene"]
    assert scene.endswith(".json")
    doc = json.loads(open(scene, encoding="utf-8").read())
    assert set(doc) >= {"camera", "target", "topics", "fillers", "assets"}
    assert len(doc["topics"]) >= 4
    # stubs written for every section prop
    glbs = list((out / "assets").glob("*.glb"))
    prompts = list((out / "assets").glob("*.prompt.txt"))
    assert glbs and len(glbs) == len(prompts)
    # transcript cached next to the scene
    assert (out / "reef.transcript.json").exists()
    # progress reached 1.0
    assert stages and stages[-1][0] == 1.0


def test_pipeline_reuses_cached_transcript(tmp_path, monkeypatch):
    import io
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
    out = tmp_path / "analysis"
    c1 = FakeClient()
    pipeline.run(str(video), out_dir=out, client=c1, asr_kind="ollama",
                 assets_dir=out / "assets")
    t1 = c1.transcribe_calls
    c2 = FakeClient()
    pipeline.run(str(video), out_dir=out, client=c2, asr_kind="ollama",
                 assets_dir=out / "assets")
    assert c2.transcribe_calls == 0          # cache reused, whisper never re-ran
    assert t1 > 0


def test_pipeline_empty_transcript_raises(tmp_path, monkeypatch):
    import io
    import wave
    from mindmap.ai import audio, pipeline

    def fake_extract(video, out_wav, runner=None, timeout=0):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
            w.writeframes(b"\x00\x00" * (2 * 16000))
        open(out_wav, "wb").write(buf.getvalue())
        return out_wav
    monkeypatch.setattr(audio, "extract_wav", fake_extract)

    class SilentClient(FakeClient):
        def transcribe(self, wav_bytes, model, language="en"):
            return ""                          # every slice silent
    video = tmp_path / "quiet.mp4"
    video.write_bytes(b"x")
    try:
        pipeline.run(str(video), out_dir=tmp_path / "a", client=SilentClient(),
                     asr_kind="ollama", assets_dir=tmp_path / "a" / "assets")
    except pipeline.PipelineError as e:
        assert "empty" in str(e).lower()
    else:
        raise AssertionError("silent video must raise PipelineError")


def test_pipeline_honours_cancel(tmp_path, monkeypatch):
    from mindmap.ai import pipeline
    video = tmp_path / "reef.mp4"
    video.write_bytes(b"x")
    try:
        pipeline.run(str(video), out_dir=tmp_path / "a", client=FakeClient(),
                     cancel=lambda: True)
    except pipeline.PipelineCancel:
        pass
    else:
        raise AssertionError("cancel before work must raise PipelineCancel")


# -------------------------- session-mindmap skill topic-craft rules (2026-12-21)
def _dense_plan():
    sections = []
    for i in range(1, 6):
        subs = [{"id": f"S{i}.{j}", "title": f"Subgroup {i}-{j} mechanism",
                 "points": [{"id": f"S{i}.{j}.{k}",
                             "title": f"Detail concept {i}-{j}-{k} with quite a few words"}
                            for k in range(4)]}
                for j in range(1, 5)]
        sections.append({"id": f"S{i}", "title": f"Section {i} overview at length",
                         "summary": "s", "subsections": subs,
                         "prop": {"name": f"Prop {i}", "prompt": "p"}})
    return {"subject": "Dense Lecture Subject", "sections": sections,
            "relations": [{"from": "S1", "to": "S3", "kind": "causes"}]}


def test_topic_boxes_backdrop_wrapped_text():
    from mindmap.ai import tree2scene
    state, _ = tree2scene.build_state(_dense_plan(), fillers=[])
    for t in state["topics"]:
        lines = t["message"].split("\n")
        assert all(len(ln) <= 30 for ln in lines)       # word-wrapped budget
        assert len(lines) <= 7                          # wall-of-text guard
        longest = max(len(ln) for ln in lines)
        assert t["scale"][0] >= longest * 6.2           # width backs the label
        assert t["scale"][1] >= (len(lines) - 1) * 11.6 + 9.0
        assert t["overrides"]["textHexColorOverride"] in ("#eef3ff", "#ff9100")


def test_root_pale_box_gets_orange_text():
    from mindmap.ai import tree2scene
    state, _ = tree2scene.build_state(_mini_plan(), fillers=[])
    assert state["topics"][0]["overrides"]["textHexColorOverride"] == "#ff9100"
    assert any(t["overrides"]["textHexColorOverride"] == "#eef3ff"
               for t in state["topics"][1:])


def test_label_anchor_is_box_face_centre():
    from mindmap.ai import tree2scene
    from mindmap.spec_constants import TOPIC
    state, _ = tree2scene.build_state(_mini_plan(), fillers=[])
    for t in state["topics"]:
        assert abs(t["text_position"][0] - t["pos"][0]) < 1e-9
        assert abs(t["text_position"][2] - t["pos"][2]) < 1e-9
        assert abs(t["text_position"][1] - (t["pos"][1] + TOPIC.box_y_offset)) < 1e-6


def test_topics_stored_breadth_first_and_lit_prefix_wins_pool():
    from mindmap.ai import tree2scene
    state, counts = tree2scene.build_state(_dense_plan(), fillers=[])
    flags = [not t["light_off"] for t in state["topics"]]
    assert flags == sorted(flags, reverse=True)    # lit block is the file head
    assert sum(flags) <= tree2scene.LIGHT_BUDGET   # inside the viewport pool
    assert counts["lights"] == sum(flags)


def test_dense_import_has_no_overlapping_footprints():
    from mindmap.ai import tree2scene
    from mindmap.render.relayout import default_label_width, footprint
    state, _ = tree2scene.build_state(_dense_plan(), fillers=[])
    boxes = []
    for t in state["topics"]:
        rx, rz = footprint(t, default_label_width)
        boxes.append((t["pos"][0], t["pos"][2], rx, rz))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            ax, az, arx, arz = boxes[i]
            bx, bz, brx, brz = boxes[j]
            assert abs(ax - bx) >= arx + brx or abs(az - bz) >= arz + brz, (i, j)


def test_camera_frames_the_final_map():
    import math
    from mindmap.ai import tree2scene
    state, _ = tree2scene.build_state(_dense_plan(), fillers=[])
    far = max(
        [math.hypot(t["pos"][0], t["pos"][2]) for t in state["topics"]] +
        [math.hypot(a["transform"]["position"][0], a["transform"]["position"][2])
         for a in state["assets"]])
    cam = state["camera"]["position"]
    assert abs(cam[1] - max(220.0, far * 0.55)) < 1e-6
    assert abs(cam[2] - -max(400.0, min(1150.0, far + 350.0))) < 1e-6


def test_point_message_carries_wrapped_note():
    from mindmap.ai import tree2scene
    plan = {"subject": "S", "sections": [
        {"id": "S1", "title": "T", "subsections": [
            {"id": "S1.1", "title": "u",
             "points": [{"id": "S1.1.1", "title": "ttt", "note": "n n n"}]}],
         "prop": {"name": "p", "prompt": "q"}}], "relations": []}
    state, _ = tree2scene.build_state(plan, fillers=[])
    pt = [t for t in state["topics"] if "ttt" in t["message"]][0]
    assert "n n n" in pt["message"]


# ------------------------------------------------ weak-model fallback guarantees
class _WeakReduceClient(FakeClient):
    """Map returns real topics; the reduce endpoint always returns garbage JSON
    that validates to zero sections — exactly the failure the user hit."""
    def chat_json(self, model, system, user, max_tokens=0, temperature=0.0):
        self.chat_calls += 1
        if "slice of a video transcript" in user:            # MAP
            return json.dumps({"topics": [
                {"title": "Diffusion transformers", "note": "replace U-Net"},
                {"title": "Latent space", "note": "compress first"},
                {"title": "AdaLN conditioning", "note": "class + timestep"},
                {"title": "Training objective", "note": "predict noise"},
                {"title": "Sampling", "note": "iterative denoise"}]})
        return json.dumps({"garbage": True})                 # REDUCE -> no sections


def test_build_plan_falls_back_to_candidates_when_reduce_fails():
    from mindmap.ai import distill
    cands = distill.map_windows([[(0, "a"), (1, "b")]], _WeakReduceClient(), "m")
    plan = distill.build_plan(cands, _WeakReduceClient(), "m")
    assert plan["sections"], "fallback must still produce sections"
    assert plan["subject"]
    titles = " ".join(s["title"] for s in plan["sections"])
    assert "iffusion" in titles or "Latent" in titles or "AdaLN" in titles


def test_map_windows_reports_zero_topic_windows_without_dropping_others():
    from mindmap.ai import distill

    class Mixed:
        def __init__(self): self.n = 0
        def chat_json(self, model, system, user, **k):
            self.n += 1
            if self.n % 2 == 0:                 # even windows: empty topics
                return json.dumps({"topics": []})
            return json.dumps({"topics": [{"title": f"Topic {self.n}"}]})
    windows = [[(0, "x")]] * 4
    cands = distill.map_windows(windows, Mixed(), "m")
    assert len(cands) == 4
    got = [t["topics"] for t in cands]
    assert any(got) and any(not g for g in got)  # mix preserved, no crash


def test_plan_from_candidates_groups_topics_into_sections():
    from mindmap.ai.distill import _plan_from_candidates, validate_plan
    cands = [{"topics": [{"title": f"T{i}", "note": f"n{i}"} for i in range(7)],
              "relations": [{"from": "T0", "to": "T1", "kind": "causes"}],
              "props": [{"name": "P0", "prompt": "x"}]}]
    plan = validate_plan(_plan_from_candidates(cands))
    assert len(plan["sections"]) >= 2              # grouped, not one blob
    assert plan["subject"]


def test_placeholder_filter_drops_echoed_schema_text():
    from mindmap.ai.distill import _is_placeholder, _real_title
    for bad in ("max 5 words", "Max 6 words", "one sentence",
                "<real section name>", "scene object name", "topic title"):
        assert _is_placeholder(bad), bad
        assert _real_title(bad) == ""
    for good in ("Diffusion Transformers", "Latent Space", "AdaLN Conditioning",
                 "Training Objective"):
        assert not _is_placeholder(good), good
        assert _real_title(good) == good


def test_map_topics_drops_echoed_titles():
    from mindmap.ai.distill import _map_topics
    doc = {"topics": [{"title": "Max 5 words", "note": "one sentence"},
                      {"title": "Patch Embedding", "note": "splits image"}]}
    out = _map_topics(doc)
    assert [t["title"] for t in out] == ["Patch Embedding"]


def test_plan_is_weak_flags_single_section_maps():
    from mindmap.ai.distill import _plan_is_weak
    weak = {"sections": [{"title": "Only", "subsections": []}]}
    assert _plan_is_weak(weak, topic_count=30) is True
    strong = {"sections": [{"title": "A", "subsections": [{"title": "x"}, {"title": "y"}]},
                           {"title": "B", "subsections": [{"title": "z"}]},
                           {"title": "C", "subsections": [{"title": "w"}]}]}
    assert _plan_is_weak(strong, topic_count=8) is False


def test_build_plan_prefers_fallback_over_weak_single_section():
    from mindmap.ai import distill

    class WeakReduce:
        def chat_json(self, model, system, user, **k):
            if "slice of a video transcript" in user:
                return distill.json.dumps({"topics": [
                    {"title": f"Topic {i}", "note": "n"} for i in range(12)]})
            # reduce returns a degenerate 1-section plan echoing the schema
            return distill.json.dumps({"subject": "x", "sections": [
                {"title": "Max 5 words", "subsections": []}], "relations": []})
    cands = distill.map_windows([[(0, "a")] * 4], WeakReduce(), "m")
    plan = distill.build_plan(cands, WeakReduce(), "m")
    titles = " ".join(s["title"] for s in plan["sections"])
    assert "Max 5 words" not in titles          # placeholder filtered out
    assert len(plan["sections"]) >= 2           # fallback built real sections

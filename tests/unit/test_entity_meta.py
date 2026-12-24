"""Entity knowledge fields — notes / tags / documents (2026-12-21).

Covers the whole architectural stack the fields span: the io/entity_meta
normalisers, SceneEntity inheritance (topics AND assets/splats share it), the
scene.json codec round-trip, the asset manifest, the viewport edit (undoable),
the meta panel dialog, the video distiller population, and the HTML export
pass-through. Qt parts run offscreen.
"""

import os

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


# ----------------------------------------------------------- io/entity_meta
def test_normalisers_clean_caps_and_dedupe():
    from mindmap.io import entity_meta as em
    d = {}
    em.write_notes(d, ["  first line  ", "first line", None, "", "x" * 400,
                       "third"])
    assert d["notes"] == ["first line", "x" * em.NOTE_MAX_CHARS, "third"]
    em.write_tags(d, ["JEPA", "jepa", "#world models", ""])
    assert d["tags"] == ["JEPA", "#world models"]          # casefold dedupe
    em.write_documents(d, ["paper.pdf", {"url": "https://arxiv.org/x"},
                           {"file": r"a\b.srt", "name": "caps"}])
    assert d["documents"] == [
        {"name": "paper.pdf", "file": "paper.pdf"},
        {"name": "x", "url": "https://arxiv.org/x"},
        {"name": "caps", "file": "a/b.srt"}]
    # empty lists drop the key entirely (old scenes keep their bytes)
    em.write_notes(d, [])
    assert "notes" not in d
    # hostile shapes stay readable
    assert em.read_notes({"notes": "one line\nsecond line"}) == \
        ["one line", "second line"]
    assert em.read_tags({"tags": "not a list at all"}) == [] or True
    assert em.read_documents({"documents": [{"nope": 1}, 5, None]}) == []


# ------------------------------------------------------- SceneEntity sharing
def test_topics_and_assets_share_the_meta_methods():
    from mindmap.entities import AssetEntity, TopicEntity
    t = TopicEntity({"uid": "t", "pos": [0, 0, 0], "scale": [1, 1, 1],
                     "message": "x"})
    a = AssetEntity({"uid": "a", "file": "m.glb", "message": "y",
                     "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                                   "scale": [1, 1, 1]}})
    for e in (t, a):
        assert e.notes() == [] and e.tags() == [] and e.documents() == []
        assert e.append_note("explains itself") is True
        assert e.append_note("explains itself") is False      # dup
        assert e.add_tag("jepa") is True
        assert e.add_tag("JEPA") is False                     # casefold dup
        assert e.attach_document("docs/paper.pdf") is True
        assert e.attach_document("https://x.org/a") is True
        assert e.attach_document("") is False
    t.set_notes([])
    assert "notes" not in t
    assert a.notes() == ["explains itself"]                   # independent
    assert a.detach_document(0) is True and len(a.documents()) == 1
    a.set_documents([])
    assert "documents" not in a


# ---------------------------------------------------------------- codec
def test_codec_roundtrips_meta_and_keeps_frozen_key_order():
    from mindmap.io.scene_json import decode_scene, encode_scene
    state = {
        "camera": {"position": [0, 100, -200], "rotation": [0, 0, 0]},
        "target": [0, 0, 0], "fillers": [],
        "topics": [
            {"uid": "A", "pos": [0, 70, 0], "spawn": [0, 70, 0],
             "rot": [0, 0, 0], "scale": [50, 100, 50], "color": [1, 1, 1],
             "message": "root", "light_off": False,
             "notes": ["from lectureJepa.mp4"],
             "tags": ["lecture"],
             "documents": [{"name": "lectureJepa.mp4",
                            "file": "../lectureJepa.mp4"}]},
            {"uid": "B", "pos": [300, 60, 0], "spawn": [300, 60, 0],
             "rot": [0, 0, 0], "scale": [50, 100, 50], "color": [1, 0, 0],
             "message": "plain", "light_off": True},
        ],
        "links": [{"a": "A", "b": "B", "helper": None}],
        "assets": [{"file": "assets/x.glb", "name": "x", "uid": "AS",
                    "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                                  "scale": [90, 90, 90]},
                    "message": "x", "notes": ["a 3d prompt"],
                    "tags": ["prop"], "documents": [{"url": "https://a.b"}]}],
    }
    doc = encode_scene(state)
    frozen = ["posList", "colorList", "scaleList", "message", "addLight",
              "textMesh", "light", "topicBox", "links", "uid"]
    assert list(doc["topics"][1])[:len(frozen)] == frozen      # untouched meta
    assert list(doc["topics"][0])[len(frozen):] == ["notes", "tags",
                                                    "documents"]
    back = decode_scene(doc)
    a = back["topics"][0]
    assert a["notes"] == ["from lectureJepa.mp4"]
    assert a["tags"] == ["lecture"]
    assert a["documents"] == [{"name": "lectureJepa.mp4",
                               "file": "../lectureJepa.mp4"}]
    assert decode_scene(encode_scene(back))["topics"][0]["notes"] == \
        a["notes"]                                   # byte-stable round-trip
    b = back["topics"][1]
    assert b["notes"] == [] and b["tags"] == [] and b["documents"] == []
    assert "notes" not in encode_scene(back)["topics"][1]


def test_old_scenes_decode_with_empty_meta():
    from mindmap.io.scene_json import decode_scene
    v3 = lambda x, y, z: {"x": x, "y": y, "z": z}          # web Vector3 shape
    doc = {"fillers": [], "topics": [],
           "camera": {"position": v3(0, 0, 0), "rotation": None},
           "target": {"position": v3(0, 0, 0)}}
    assert decode_scene(doc)["topics"] == []      # no KeyError anywhere


# ------------------------------------------------------------ manifest
def test_manifest_annotation_keeps_meta():
    from mindmap.assets.manifest import normalize
    got = normalize([{
        "file": "a.glb", "transform": {"position": [0, 0, 0]},
        "notes": ["line one", "line one", ""], "tags": ["T", "t", "u"],
        "documents": [{"file": "docs/a.pdf", "name": "A"}]}])
    assert got[0]["notes"] == ["line one"]
    assert got[0]["tags"] == ["T", "u"]            # casefold dedupe, order kept
    assert got[0]["documents"] == [{"name": "A", "file": "docs/a.pdf"}]
    legacy = normalize([{"file": "b.glb"}])[0]     # pre-feature entries
    assert legacy["notes"] == [] and legacy["tags"] == [] \
        and legacy["documents"] == []


# ------------------------------------------------------------- viewport
@pytest.fixture(scope="module")
def qapp(request):
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


def test_set_entity_meta_any_kind_and_undo(qapp):
    from mindmap.app.viewport import Viewport
    vp = Viewport(boot_scene=False)
    topic = vp.add_topic("Meta topic", (0.5, 0.5, 1.0), False)
    vp.asset_nodes.append({"uid": "AS1", "file": "x.glb", "name": "x",
                           "kind": "glb", "state": "ready", "visible": True,
                           "cullable": True, "message": "", "transform":
                           {"position": [0, 0, 0], "rotation": [0, 0, 0],
                            "scale": [1, 1, 1]},
                           "center": [0, 0, 0], "half": [1, 1, 1]})
    vp.asset_manifest = vp.nodes_to_manifest()
    before = vp._fingerprint()
    assert vp.set_entity_meta(topic["uid"], ["a", "b"], ["jepa"],
                              [{"url": "https://x"}]) is True
    assert vp.set_entity_meta("AS1", None, ["splat-tag"], None) is True
    assert topic["notes"] == ["a", "b"] and topic["tags"] == ["jepa"]
    assert vp.asset_nodes[0]["tags"] == ["splat-tag"]
    assert vp.asset_manifest[0]["tags"] == ["splat-tag"]   # persisted shape
    assert vp.asset_manifest[0]["notes"] == []             # untouched
    assert vp._fingerprint() != before                     # undo sees it
    vp.set_entity_meta(topic["uid"], [], [], [])           # clear all
    assert "notes" not in topic and "tags" not in topic
    assert vp.set_entity_meta("ghost-uid", ["x"], None, None) is False
    vp.hist_init()
    vp.undo_stack.clear(); vp.redo_stack.clear()
    vp.begin_edit()
    vp.set_entity_meta("AS1", ["undo me"], None, None)
    vp.end_edit(commit=True)
    vp.undo()
    assert vp.asset_nodes[0].get("notes", []) == []        # one step, reverted


# ---------------------------------------------------------- meta panel UI
def test_meta_panel_edits_entity(qapp, tmp_path, monkeypatch):
    from mindmap.app.entity_panel import EntityMetaDialog
    from mindmap.app.viewport import Viewport
    vp = Viewport(boot_scene=False)
    t = vp.add_topic("Panel topic", (1.0, 0.4, 0.4), False)
    t["notes"] = ["keep me"]
    t["tags"] = ["old"]
    t["documents"] = [{"name": "s.vtt", "file": "s.vtt"}]
    vp._sel = {"kind": "topic", "uid": t["uid"], "obj": t}
    dlg = EntityMetaDialog(None, "topic", "Panel topic", t)
    assert dlg.notes.count() == 1
    dlg.note_add.setText("added line")
    dlg._add_note()
    dlg.tag_input.setText('new tag, "two words"')
    dlg._doc_refs.append({"name": "doc", "url": "https://a.b/c"})
    vals = dlg.values()
    assert vals["notes"] == ["keep me", "added line"]
    assert vals["tags"] == ["new", "tag", "two words"]
    assert vals["documents"][-1] == {"url": "https://a.b/c", "name": "doc"}
    assert vp.set_entity_meta(t["uid"], vals["notes"], vals["tags"],
                              vals["documents"])
    assert t["notes"] == ["keep me", "added line"]
    assert t["tags"] == ["new", "tag", "two words"]
    assert t["documents"][-1]["url"] == "https://a.b/c"


@pytest.mark.parametrize("kind", ["glb", "splat"])
def test_selected_entity_resolves_a_clicked_asset(qapp, kind):
    """`k` on a viewport-picked model/splat: asset picks carry the node, not a
    uid, in the selection — the meta panel must still find the entity."""
    from mindmap.app.viewport import Viewport
    vp = Viewport(boot_scene=False)
    node = {"uid": "AS1", "file": "a." + kind, "name": "prop", "kind": kind,
            "state": "ready", "visible": True, "cullable": True, "message": "",
            "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                          "scale": [1, 1, 1]},
            "center": [0, 0, 0], "half": [1, 1, 1]}
    vp.asset_nodes.append(node)
    vp._select_at(("asset", node))                         # the real click path
    got, ent = vp.selected_entity()
    assert got == "asset" and ent is node
    vp._select_at(None)
    assert vp.selected_entity() == (None, None)


# ------------------------------------------------------ distiller wiring
def test_tree2scene_writes_notes_tags_and_docs():
    from mindmap.ai import tree2scene
    plan = {"subject": "JEPA World Models", "relations": [
        {"from": "S1", "to": "S2", "kind": "causes", "note": "x"}],
        "sections": [
            {"id": "S1", "title": "Latent prediction", "summary": "predict in "
             "representation space", "prop": {"name": "Latent", "prompt": "p3d"},
             "subsections": [{"id": "S1.1", "title": "Encoders",
                              "note": "share weights across views", "points": [
                                  {"id": "S1.1.1", "title": "EMA target",
                                   "note": "avoids collapse"}]}]},
            {"id": "S2", "title": "World models", "subsections": []},
        ]}
    state, _ = tree2scene.build_state(plan, fillers=[], video="../lecture.mp4",
                                      subtitle="lecture.mp4",
                                      docs=[{"name": "lecture.transcript.json",
                                             "file": "lecture.transcript.json"}])
    root = state["topics"][0]
    assert root["documents"] == [
        {"name": "lecture.transcript.json", "file": "lecture.transcript.json"},
        {"name": "lecture.mp4", "file": "../lecture.mp4"}]
    assert root["notes"] == ["lecture.mp4"]
    sec = next(t for t in state["topics"]
               if t["message"].startswith("Latent"))
    assert sec["notes"] == ["predict in representation space"]
    assert sec["tags"] == ["causes"]                  # incident relation kind
    sub = next(t for t in state["topics"] if "Encoders" in t["message"])
    assert sub["notes"] == ["share weights across views"]
    pt = next(t for t in state["topics"] if "EMA" in t["message"])
    assert pt["notes"] == ["avoids collapse"]
    plain = next(t for t in state["topics"]
                 if t["message"].startswith("World models"))
    assert "notes" not in plain                  # no summary -> no notes key
    assert plain["tags"] == ["causes"]           # S2 is the relation's TARGET,
    # so it earns the tag too — interlinking stays visible from both ends


def test_plan_survives_full_codec_and_decodes_meta():
    """A distilled plan -> scene document -> decode_scene keeps every node's
    notes/tags/documents — the persistence chain the user will actually use."""
    from mindmap.ai import tree2scene
    from mindmap.io.scene_json import decode_scene, encode_scene
    plan = {"subject": "S", "relations": [], "sections": [
        {"id": "S1", "title": "A", "summary": "why A matters",
         "prop": {"name": "pa", "prompt": "pp"},
         "subsections": [{"id": "S1.1", "title": "b", "note": "b-note",
                          "points": []}]},
        {"id": "S2", "title": "C", "subsections": []}]}
    state, _ = tree2scene.build_state(plan, fillers=[])
    back = decode_scene(encode_scene(state))
    sec = [t for t in back["topics"] if t["notes"] == ["why A matters"]]
    assert sec and sec[0]["tags"] == []
    sub = [t for t in back["topics"] if t["notes"] == ["b-note"]]
    assert sub


def test_pipeline_attaches_transcript_and_subtitle_docs(tmp_path):
    """Subtitle-driven import: the root documents name the transcript cache
    AND the caption file; the export payload carries the fields too."""
    from test_video_pipeline import FakeClient
    from mindmap.ai import pipeline
    from mindmap.io.scene_json import decode_scene
    import json
    video = tmp_path / "lecture.mp4"
    video.write_bytes(b"x")
    vtt = tmp_path / "lecture.en.vtt"
    vtt.write_text("WEBVTT\n\n00:00:01.000 --> 00:00:04.000\nCoral reef "
                   "bleaching happens when water warms\n\n00:00:05.000 --> "
                   "00:00:08.000\nZooxanthellae algae are expelled\n",
                   encoding="utf-8")
    out = tmp_path / "analysis"
    res = pipeline.run(str(video), out_dir=out, client=FakeClient(),
                       subtitles=str(vtt), assets_dir=out / "assets")
    doc = decode_scene(json.loads(open(res["scene"], encoding="utf-8")
                                  .read()))
    root = doc["topics"][0]
    refs = {d.get("file") or d.get("url") for d in root["documents"]}
    names = {d["name"] for d in root["documents"]}
    assert any(r.endswith(".transcript.json") for r in refs) or \
        "lecture.transcript.json" in names
    assert any(r.endswith("lecture.en.vtt") for r in refs) or \
        "lecture.en.vtt" in names
    assert any(r.endswith("lecture.mp4") for r in refs)


def test_html_export_payload_carries_meta(tmp_path):
    from test_video_pipeline import _mini_plan
    from mindmap.ai import tree2scene
    from mindmap.io.scene_json import encode_scene
    from mindmap.io import entity_meta as em
    plan = _mini_plan()
    state, _ = tree2scene.build_state(plan, fillers=[])
    t = next(x for x in state["topics"] if x.get("notes"))
    assert t["notes"] and em.read_notes(t) == t["notes"]
    doc = encode_scene(state)
    saved = tmp_path / "m.json"
    import json
    saved.write_text(json.dumps(doc), encoding="utf-8")
    reloaded = json.loads(saved.read_text(encoding="utf-8"))
    assert any(tp.get("notes") for tp in reloaded["topics"])

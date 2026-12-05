"""Sub-scene feature ('o' key): pure helpers, codec persistence, flow."""

import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.app.subscene import (SubSceneMixin, basic_subscene_state,
                                  resolve_subscene_link, sanitize_scene_name,
                                  subscene_target)
from mindmap.io.scene_json import decode_scene, encode_scene

pytest.importorskip("PySide6")

CORPUS = Path(__file__).resolve().parents[1] / "compat" / "corpus"


# --------------------------------------------------------------------- helpers
def test_sanitize_scene_name():
    assert sanitize_scene_name(" Cave One ") == "Cave_One"
    assert sanitize_scene_name("hello world") == "hello_world"
    assert sanitize_scene_name("../../evil") == "evil"        # traversal gone
    assert sanitize_scene_name(r"a\b/c.glb") == "a_b_c.glb"   # no separators
    assert sanitize_scene_name("süß") == "süß"          # unicode letters survive
    assert sanitize_scene_name("...") == ""
    assert sanitize_scene_name(None) == ""
    for p in (sanitize_scene_name(x) for x in ("../x", "a/b", "c\\d")):
        assert "/" not in p and "\\" not in p and ".." not in p


def test_subscene_target_folder_named_after_scene(tmp_path):
    scene = tmp_path / "alpha.json"
    folder, target, rel = subscene_target(scene, "cave_one")
    assert folder == tmp_path / "alpha"
    assert target == tmp_path / "alpha" / "cave_one.json"
    assert rel == "alpha/cave_one.json"          # posix, relative to scene dir


def test_basic_subscene_state_is_minimal_and_loadable():
    doc = basic_subscene_state()
    assert list(doc)[:4] == ["fillers", "topics", "camera", "target"]
    st = decode_scene(doc)
    assert st["topics"] == [] and st["links"] == []
    assert st["camera"]["position"] == [0.0, 200.0, -400.0]   # home camera
    assert st["target"] == [0.0, 0.0, 0.0]
    # grid ground is procedural; the file carries exactly one skyline cube,
    # non-empty so iter_load_state's skyline healing (D21/D22) never fires.
    assert len(st["fillers"]) == 1
    cubes = st["fillers"][0]["cubes"]
    assert len(cubes) == 1 and cubes[0]["pos"] == [0.0, 20.0, 0.0]


def test_resolve_subscene_link(tmp_path):
    assert resolve_subscene_link({"subscene": ""}, tmp_path / "a.json") is None
    assert resolve_subscene_link({}, None) is None
    p = resolve_subscene_link({"subscene": "alpha/cave.json"},
                              tmp_path / "alpha.json")
    assert p == tmp_path / "alpha" / "cave.json"          # relative to scene
    q = resolve_subscene_link({"subscene": str(tmp_path / "x.json")}, None)
    assert q == tmp_path / "x.json"                       # absolute passes


# ----------------------------------------------------------------------- codec
def test_topic_subscene_codec_roundtrip():
    d = json.loads(next(CORPUS.glob("*.json")).read_text(encoding="utf-8"))
    st = decode_scene(d)
    assert st["topics"][0]["subscene"] == ""      # absent -> empty, not missing
    enc = encode_scene(st)
    assert "subscene" not in enc["topics"][0]     # frozen web key order holds
    st["topics"][0]["subscene"] = "alpha/cave.json"
    enc = encode_scene(st)
    t0 = enc["topics"][0]
    assert list(t0)[:10] == ["posList", "colorList", "scaleList", "message",
                             "addLight", "textMesh", "light", "topicBox",
                             "links", "uid"]
    assert list(t0)[-1] == "subscene"             # appended last, additive
    assert decode_scene(enc)["topics"][0]["subscene"] == "alpha/cave.json"


def test_asset_manifest_carries_subscene():
    from mindmap.assets.manifest import normalize
    e = normalize([{"file": "a/a.glb", "transform": {}, "subscene":
                    "alpha/cave.json"}])[0]
    assert e["subscene"] == "alpha/cave.json"
    assert normalize([{"file": "a/a.glb"}])[0]["subscene"] == ""


# ------------------------------------------------------------------------ flow
class _FakeViewport:
    """Just enough Viewport for SubSceneMixin: selection + save plumbing."""

    def __init__(self):
        from mindmap.entities import TopicEntity
        self.topics = [TopicEntity({"uid": "t1", "pos": [0, 70, 0],
                                    "scale": [50, 100, 50], "color": [1, 0, 0],
                                    "message": "Topic 1", "_box_y": -20.0})]
        self.asset_nodes = []
        self.asset_manifest = []
        self.selected_uid = "t1"
        self._sel = {"kind": "topic", "uid": "t1", "obj": self.topics[0],
                     "filler": None, "adapter": None}

    def _topic(self, uid):
        return next((t for t in self.topics if t.get("uid") == uid), None)

    def save_state(self):
        return encode_scene({"camera": {"position": [0, 200, -400],
                                        "rotation": [0, 0, 0]},
                             "target": [0, 0, 0], "topics": self.topics,
                             "links": [], "fillers": []})

    def nodes_to_manifest(self):
        from mindmap.assets.manifest import normalize
        return normalize(self.asset_nodes)


class _FakeWindow(SubSceneMixin):
    def __init__(self, scene_path=None):
        self.viewport = _FakeViewport()
        self.scene_path = str(scene_path) if scene_path else None
        self.status = []
        self.opened = []

    def set_status(self, msg):
        self.status.append(msg)

    def open_scene(self, path, **kw):
        self.opened.append(str(path))
        self.scene_path = str(path)


def test_no_selection_or_filler_is_refused():
    w = _FakeWindow()
    w.viewport._sel = {"kind": None, "uid": None, "obj": None, "filler": None}
    w.act_subscene()
    assert not w.opened and "select a topic or asset" in w.status[-1]
    w.viewport._sel = {"kind": "filler", "obj": {}, "uid": None, "filler": (0, 0)}
    w.act_subscene()
    assert not w.opened and "select a topic or asset" in w.status[-1]


def test_open_existing_subscene_skips_popup(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QInputDialog
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: pytest.fail("popup shown")))
    target = tmp_path / "alpha" / "cave.json"
    target.parent.mkdir()
    target.write_text(json.dumps(basic_subscene_state()), encoding="utf-8")
    w = _FakeWindow(tmp_path / "alpha.json")
    w.viewport.topics[0]["subscene"] = "alpha/cave.json"
    w.act_subscene()
    assert w.opened == [str(target)]           # straight to the viewport
    assert "opening sub-scene 'cave'" in w.status[-1]


def test_missing_linked_file_is_reseeded(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QInputDialog
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: pytest.fail("popup shown")))
    w = _FakeWindow(tmp_path / "alpha.json")
    w.viewport.topics[0]["subscene"] = "alpha/cave.json"
    w.act_subscene()
    link = tmp_path / "alpha" / "cave.json"
    assert link.exists()                        # basic setup recreated
    assert decode_scene(json.loads(link.read_text(encoding="utf-8")))["topics"] == []
    assert w.opened == [str(link)]


def test_create_subscene_flow(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QInputDialog
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: ("Cave One", True)))
    scene = tmp_path / "alpha.json"
    w = _FakeWindow(scene)
    w.act_subscene()
    topic = w.viewport.topics[0]
    assert topic["subscene"] == "alpha/Cave_One.json"
    # current scene saved with the link inside:
    saved = json.loads(scene.read_text(encoding="utf-8"))
    assert saved["topics"][0]["subscene"] == "alpha/Cave_One.json"
    # new scene filed under the folder named after the current scene:
    target = tmp_path / "alpha" / "Cave_One.json"
    assert target.exists() and target.parent.name == "alpha"
    st = decode_scene(json.loads(target.read_text(encoding="utf-8")))
    assert st["topics"] == []
    assert sum(len(c["cubes"]) for c in st["fillers"]) == 1
    assert w.opened == [str(target)]
    assert w.scene_path == str(target)          # subsequent 'o' loads from here


def test_create_cancels_on_empty_name(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QInputDialog
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: ("   ", True)))
    w = _FakeWindow(tmp_path / "alpha.json")
    w.act_subscene()
    assert not w.opened and not (tmp_path / "alpha").exists()
    assert "cancelled" in w.status[-1]


def test_create_prompts_to_save_unnamed_scene_first(tmp_path, monkeypatch):
    """Boot scene never saved: SAVE is requested first, then the folder is
    named after that file."""
    from PySide6.QtWidgets import QFileDialog, QInputDialog
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: ("Cave", True)))
    scene = tmp_path / "beta.json"
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda *a, **k: (str(scene), "JSON (*.json)")))
    w = _FakeWindow(None)
    w.act_subscene()
    assert scene.exists()
    assert json.loads(scene.read_text(encoding="utf-8"))["topics"][0]["subscene"] \
        == "beta/Cave.json"
    assert w.opened == [str(tmp_path / "beta" / "Cave.json")]


def test_asset_selection_stores_link_on_node(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QInputDialog
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: ("Cave", True)))
    w = _FakeWindow(tmp_path / "alpha.json")
    from mindmap.entities import AssetEntity
    node = AssetEntity({"file": "a.glb", "name": "art", "subscene": "",
                        "transform": {"position": [0, 0, 0],
                                      "rotation": [0, 0, 0], "scale": [100.0] * 3}})
    w.viewport.asset_nodes = [node]
    w.viewport._sel = {"kind": "asset", "uid": None, "obj": node,
                       "filler": None, "adapter": None}
    w.act_subscene()
    assert node["subscene"] == "alpha/Cave.json"
    # manifest folded so a plain SAVE without re-pumping keeps the link:
    assert w.viewport.asset_manifest[0]["subscene"] == "alpha/Cave.json"
    assert (tmp_path / "alpha" / "Cave.json").exists()

"""Entity visibility — the shared SceneEntity `visible` flag + the `h` key
(Functions.md §6.21, added 2026-12-23).

Coverage: the base-entity API every kind inherits (topic / GLB / splat), the
additive scene.json persistence (emitted only while hidden -> untouched files
stay byte-stable), the viewport toggle action (active selection + shift buffer
+ outliner-made picks), the ray-pick skip, the paint pools (lights + labels),
the undo fingerprint, the outliner row state (· hidden suffix, muted font,
slashed glyph, signature change), and the HTML export dropping hidden topics.
"""

from __future__ import annotations

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")

from mindmap.app.outliner import OutlinePanel, R_ICON, scene_signature   # noqa: E402
from mindmap.app.viewport_actions import ActionsMixin                    # noqa: E402
from mindmap.app.viewport_paint import PaintMixin                        # noqa: E402
from mindmap.app.viewport_pick import PickMixin                          # noqa: E402
from mindmap.entities import (AssetEntity, TopicEntity, read_visible,   # noqa: E402
                              write_visible)
from mindmap.io.scene_json import decode_scene, encode_scene             # noqa: E402


def _topic(uid, msg="T", visible=None):
    t = TopicEntity(uid=uid, pos=[0.0, 70.0, 0.0], scale=[50.0, 100.0, 50.0],
                    color=[1.0, 0.0, 0.0], message=msg, light_off=False)
    if visible is not None:
        t["visible"] = visible
    return t


def _asset(uid, kind="glb"):
    return AssetEntity(uid=uid, name=f"model_{uid}", kind=kind,
                       file=f"assets/{uid}.glb", state="ready",
                       center=[0.0, 50.0, 0.0], half=[10.0, 10.0, 10.0],
                       transform={"position": [0.0, 0.0, 0.0],
                                  "rotation": [0.0, 0.0, 0.0], "scale": 100.0},
                       message="")


# ------------------------------------------------------- base-entity behaviour
@pytest.mark.parametrize("make", [lambda: _topic("t1"),
                                  lambda: _asset("a1"),
                                  lambda: _asset("s1", kind="splat")])
def test_visibility_is_shared_scene_entity_behaviour(make):
    """Topics, GLB assets and splat records all answer through the SAME
    SceneEntity methods and all store the plain "visible" dict key."""
    ent = make()
    assert isinstance(ent, type(ent).__mro__[1]) and "visible" not in ent
    assert ent.visible() is True and read_visible(ent) is True
    assert ent.toggle_visible() is False
    assert ent["visible"] is False and not ent.visible()
    assert ent.toggle_visible() is True and ent["visible"] is True
    ent.set_visible(False)
    assert read_visible(ent) is False
    assert type(ent).__mro__[1].__name__ == "SceneEntity"


# ------------------------------------------------------------------- codec
def test_scene_json_visible_roundtrip_and_byte_stability():
    """Hidden topics persist; visible ones never gain the key, so scenes that
    never used `h` re-save byte-identically (the frozen web topic shape)."""
    state = {"camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
             "target": [0, 0, 0],
             "topics": [_topic("shown"), _topic("hidden", visible=False)],
             "links": [], "fillers": []}
    doc = encode_scene(state)
    by_uid = {t["uid"]: t for t in doc["topics"]}
    assert "visible" not in by_uid["shown"]        # additive-only, default off
    assert by_uid["hidden"]["visible"] is False

    back = decode_scene(doc)
    got = {t["uid"]: t for t in back["topics"]}
    assert got["shown"]["visible"] is True
    assert got["hidden"]["visible"] is False
    # legacy web docs (no key anywhere) decode to visible topics
    legacy = json.loads(json.dumps(doc))
    legacy["topics"][1].pop("visible")
    assert all(t["visible"] for t in decode_scene(legacy)["topics"])


# --------------------------------------------------------- viewport toggle
class _Host(ActionsMixin):
    """The surface toggle_visibility touches, no Qt, no GL."""

    def __init__(self, topics, assets=()):
        self.topics = list(topics)
        self.links = []
        self.fillers = []
        self.asset_nodes = list(assets)
        self.asset_manifest = []
        self.nodes_selected = []
        self._sel = {"kind": None, "uid": None, "obj": None, "filler": None,
                     "adapter": None}
        self.updates = 0
        self._text_cache, self._text_gc = {}, []

    def _topic(self, uid):
        return next((t for t in self.topics if t.get("uid") == uid), None)

    def nodes_to_manifest(self):
        return [{"file": n["file"], "name": n.get("name"),
                 "visible": bool(n.get("visible", True)),
                 "transform": n["transform"]} for n in self.asset_nodes]

    def update(self):
        self.updates += 1

    def begin_edit(self):
        pass

    def end_edit(self, commit=True):
        pass


def test_toggle_visibility_needs_a_selection():
    h = _Host([_topic("t1")])
    assert "select" in h.toggle_visibility()
    assert read_visible(h.topics[0]) is True       # nothing was hidden


def test_toggle_visibility_active_and_buffered_picks():
    a, b = _topic("ta"), _topic("tb")
    c = _asset("tc")
    h = _Host([a, b], assets=[c])
    # active topic selection only (the outliner path: no nodes_selected buffer)
    h._sel = {"kind": "topic", "uid": "ta", "obj": a, "filler": None, "adapter": None}
    msg = h.toggle_visibility()
    assert "hidden" in msg and a["visible"] is False
    # the shift-buffer pair hides together, deduped against the active pick
    h.nodes_selected = [("topic", "ta"), ("topic", "tb")]
    h._sel = {"kind": "asset", "uid": None, "obj": c, "filler": None, "adapter": None}
    msg = h.toggle_visibility()
    assert a["visible"] is True and b["visible"] is False
    assert c["visible"] is False
    assert h.asset_manifest[0]["visible"] is False  # manifest synced for save
    assert "shown" in msg and "hidden" in msg


# -------------------------------------------------------------------- undo
def test_toggle_visibility_is_one_undo_step():
    from mindmap.app.history import HistoryMixin

    class _UndoHost(HistoryMixin, _Host):
        """HistoryMixin FIRST so its begin/end_edit snapshot machinery beats
        the no-op scope stubs on _Host."""

        def nodes_to_manifest(self):
            return list(self.asset_nodes)

        def _asset_pending_sync(self):
            pass

        def _set_selection(self, kind, obj, uid=None, filler=None, adapter=None):
            self._sel = {"kind": kind, "uid": uid, "obj": obj,
                         "filler": filler, "adapter": adapter}

    t = _topic("u1")
    h = _UndoHost([t])
    h.hist_init()
    h._sel = {"kind": "topic", "uid": "u1", "obj": t, "filler": None, "adapter": None}
    h.toggle_visibility()
    assert t["visible"] is False and h.can_undo()
    h.undo()
    assert read_visible(h.topics[0]) is True       # key absent: pre-toggle shape
    h.redo()
    assert h.topics[0]["visible"] is False


# ------------------------------------------------------- paint / pick gating
class _PaintStub(PaintMixin):
    def __init__(self, topics, assets):
        self.topics, self.asset_nodes = topics, assets


def test_hidden_entities_leave_light_and_label_pools():
    lit = _topic("on", "Hello")
    off = _topic("off", "Byne", visible=False)
    ast_on, ast_off = _asset("g1"), _asset("g2", kind="splat")
    ast_on["message"] = ast_off["message"] = "Tag"
    ast_on["has_light"] = ast_off["has_light"] = True
    ast_off["visible"] = False
    p = _PaintStub([lit, off], [ast_on, ast_off])
    assert {e["uid"] for e in p._light_entities()} == {"on", "g1"}
    assert {e["uid"] for e in p._text_entities()} == {"on", "g1"}


class _PickStub(PickMixin):
    def __init__(self, topics):
        self.topics = topics
        self.fillers, self.links, self.asset_nodes = [], [], []
        self.show_link_helpers = False
        self.pure_select = True
        self._sel = {}

    def _ray(self, x, y):                       # straight +z through the box
        return (0.0, 70.0, -500.0), (0.0, 0.0, 1.0)


def test_hidden_topic_is_not_ray_pickable():
    t = _topic("p1")
    t["_box_y"] = 0.0
    p = _PickStub([t])
    assert p.pick(0, 0) == ("topic", "p1")
    t["visible"] = False
    assert p.pick(0, 0) is None


# ----------------------------------------------------------------- outliner
class _VP:
    """Only the surface OutlinePanel + scene_signature touch."""

    def __init__(self, topics):
        self.topics, self.links, self.fillers = list(topics), [], []
        self.asset_nodes, self.image_plane, self.triggers = [], None, []
        self._sel = {"kind": None}
        self.picked = []

    def _topic(self, uid):
        return next((t for t in self.topics if t.get("uid") == uid), None)

    def _select_at(self, sel):
        self.picked.append(sel)
        return f"selected {sel[0]}"


def test_outliner_shows_hidden_topic_and_slashes_its_icon(qapp):
    shown, hidden = _topic("v1", "Visible"), _topic("h1", "Hidden", visible=False)
    vp = _VP([shown, hidden])
    sig0 = scene_signature(vp)
    hidden["visible"] = True
    assert scene_signature(vp) != sig0             # the poll rebuilds on the flip
    hidden["visible"] = False

    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    row, other = panel._index[("topic", "h1")], panel._index[("topic", "v1")]
    assert row.text(2) == "Hidden · hidden"        # state suffix, named row kept
    assert row.toolTip(2).count("hidden") >= 1     # + the re-show hint
    assert row.font(2).italic() and not other.font(2).italic()
    img = row.data(1, R_ICON).pixmap(16, 16).toImage()
    ref = other.data(1, R_ICON).pixmap(16, 16).toImage()
    assert img != ref                              # slashed glyph variant
    assert img.pixelColor(3, 12).alpha() > 100     # slash reaches the corners
    assert panel._index[("group", "topic")]        # row still selectable


# --------------------------------------------------------------- HTML export
def test_export_drops_hidden_topics_like_hidden_assets(tmp_path, monkeypatch):
    import base64
    import gzip

    from mindmap.htmlexport import export_document_html

    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0],
        "topics": [_topic("keep", "Kept"), _topic("drop", "Dropped", visible=False)],
        "links": [{"a": "keep", "b": "drop"}],
        "fillers": [],
    })
    out = tmp_path / "vis.html"
    export_document_html(out, doc)
    text = out.read_text(encoding="utf-8")
    meta = json.loads(gzip.decompress(base64.b64decode(
        text.split('<script id="mm-meta" type="text/plain">', 1)[1]
        .split("</script>", 1)[0])))
    # export_document_html roots the document at <cwd>/boot.json
    scene = meta["scenes"]["boot.json"]
    assert [t["uid"] for t in scene["topics"]] == ["keep"]
    assert len(scene["lights"]) == 1               # the hidden topic casts no light
    assert scene["lights"][0]["pos"] == scene["topics"][0]["lightPos"]
    assert len(scene["links"]) == 1                # link curve stays (app parity)


# ------------------------------------------------------- window keymap chain
def test_h_key_reaches_the_toggle_through_the_window(qapp):
    from mindmap.app.window import MainWindow

    w = MainWindow(boot_scene=False)
    w.viewport.load_boot_scene()
    t = w.viewport.topics[0]
    w.viewport._set_selection("topic", t, t["uid"], None)
    assert w.keymap.dispatch("h") == "toggle_visibility"
    assert t["visible"] is False                   # hidden through the whole chain
    assert w.keymap.dispatch("h") == "toggle_visibility"
    assert t["visible"] is True
    w.close()

"""Entity selection lock — the shared SceneEntity `locked` flag + Edit ▸ Lock
Selected (`Ctrl+K`, Functions.md §6.23, added 2026-12-25).

Coverage: the base-entity API every kind inherits (topic / GLB / splat) and the
plain-dict helper path trigger-zone rules share, the additive scene.json
persistence (emitted only while locked -> untouched files stay byte-stable),
the asset-manifest and trigger-rule round-trips, the viewport toggle action
(shift buffer + active selection + zone), the ray-pick skip (topics, GLB and
splat assets alike), the outliner row state (· locked suffix + signature) and
that a LOCKED row is still selectable from the outliner, the undo fingerprint,
and the menu-bar Ctrl+K wiring through a live window.
"""

from __future__ import annotations

import json
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

pytest.importorskip("PySide6")

from mindmap.app.outliner import OutlinePanel, scene_signature        # noqa: E402
from mindmap.app.viewport_actions import ActionsMixin                  # noqa: E402
from mindmap.app.viewport_pick import PickMixin                        # noqa: E402
from mindmap.entities import (AssetEntity, TopicEntity, read_locked,   # noqa: E402
                              write_locked)
from mindmap.io.scene_json import decode_scene, encode_scene           # noqa: E402


def _topic(uid, msg="T", locked=None):
    t = TopicEntity(uid=uid, pos=[0.0, 70.0, 0.0], scale=[50.0, 100.0, 50.0],
                    color=[1.0, 0.0, 0.0], message=msg, light_off=False)
    if locked is not None:
        t["locked"] = locked
    return t


def _asset(uid, kind="glb"):
    return AssetEntity(uid=uid, name=f"model_{uid}", kind=kind,
                       file=f"assets/{uid}.glb", state="ready", visible=True,
                       center=[0.0, 70.0, 0.0], half=[10.0, 10.0, 10.0],
                       transform={"position": [0.0, 0.0, 0.0],
                                  "rotation": [0.0, 0.0, 0.0], "scale": 100.0},
                       message="")


def _zone(uid="z1"):
    """A norm_triggers-shaped zone rule — a PLAIN dict, not a SceneEntity."""
    return {"uid": uid, "name": "gate", "enabled": True,
            "on": {"event": "zone", "video": None,
                   "bbox": {"min": [-5.0, -5.0, -5.0],
                            "max": [5.0, 5.0, 5.0]},
                   "facing": None, "dwell_ms": 0.0, "exit": False},
            "do": [{"action": "sfx", "file": "a.ogg", "volume": 1.0}],
            "once": False, "cooldown_ms": 0.0}


# ------------------------------------------------------- base-entity behaviour
@pytest.mark.parametrize("make", [lambda: _topic("t1"),
                                  lambda: _asset("a1"),
                                  lambda: _asset("s1", kind="splat")])
def test_lock_is_shared_scene_entity_behaviour(make):
    """Topics, GLB assets and splat records all answer through the SAME
    SceneEntity methods and all store the plain "locked" dict key."""
    ent = make()
    assert "locked" not in ent
    assert ent.locked() is False and read_locked(ent) is False
    assert ent.toggle_locked() is True
    assert ent["locked"] is True and ent.locked()
    assert ent.toggle_locked() is False and ent["locked"] is False
    ent.set_locked(True)
    assert read_locked(ent) is True
    assert type(ent).__mro__[1].__name__ == "SceneEntity"


def test_lock_helpers_work_on_plain_zone_dicts():
    """Zones are trigger-rule dicts, not SceneEntity subclasses — the helpers
    read/write the identical key on any mapping."""
    z = _zone()
    assert read_locked(z) is False          # missing key = unlocked
    write_locked(z, True)
    assert z["locked"] is True
    assert read_locked(z) is True


# ------------------------------------------------------------------- codec
def test_scene_json_locked_roundtrip_and_byte_stability():
    """Locked topics persist; unlocked ones never gain the key, so scenes that
    never used Ctrl+K re-save byte-identically (the frozen web topic shape)."""
    state = {"camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
             "target": [0, 0, 0],
             "topics": [_topic("free"), _topic("shut", locked=True)],
             "links": [], "fillers": []}
    doc = encode_scene(state)
    by_uid = {t["uid"]: t for t in doc["topics"]}
    assert "locked" not in by_uid["free"]         # additive-only, default off
    assert by_uid["shut"]["locked"] is True

    back = decode_scene(doc)
    got = {t["uid"]: t for t in back["topics"]}
    assert got["free"]["locked"] is False
    assert got["shut"]["locked"] is True
    # legacy web docs (no key anywhere) decode to unlocked topics
    legacy = json.loads(json.dumps(doc))
    legacy["topics"][1].pop("locked")
    assert all(not t["locked"] for t in decode_scene(legacy)["topics"])


def test_trigger_zone_lock_survives_normalisation():
    """norm_triggers rebuilds rules total-style — the locked flag must ride
    through, and unlocked rules must not gain the key (byte-stability)."""
    from mindmap.game.triggers import norm_triggers
    shut, free = _zone("zA"), _zone("zB")
    shut["locked"] = True
    out = norm_triggers([shut, free])
    assert {r["uid"]: r.get("locked") for r in out} == {"zA": True,
                                                        "zB": None}
    # idempotent: the normalised output re-normalises identically
    assert norm_triggers(out) == out


def test_asset_manifest_carries_locked():
    """The manifest normalize() is the asset persistence whitelist — locked
    flows scene.json -> manifest entry -> live node there and back."""
    from mindmap.assets.manifest import normalize
    e = normalize([{"file": "assets/x.glb", "name": "x",
                    "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                                  "scale": 100.0},
                    "visible": True, "cullable": True, "locked": True}])[0]
    assert e["locked"] is True
    assert normalize([{"file": "assets/y.glb",
                       "transform": {}}])[0]["locked"] is False   # legacy entry


# --------------------------------------------------------- viewport toggle
class _Host(ActionsMixin):
    """The surface toggle_locked touches, no Qt, no GL."""

    def __init__(self, topics, assets=(), triggers=()):
        self.topics = list(topics)
        self.links = []
        self.fillers = []
        self.asset_nodes = list(assets)
        self.asset_manifest = []
        self.triggers = list(triggers)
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
                 "locked": bool(n.get("locked", False)),
                 "transform": n["transform"]} for n in self.asset_nodes]

    def update(self):
        self.updates += 1

    def begin_edit(self):
        pass

    def end_edit(self, commit=True):
        pass


def test_toggle_locked_needs_a_selection():
    h = _Host([_topic("t1")])
    assert "select" in h.toggle_locked()
    assert read_locked(h.topics[0]) is False      # nothing was locked


def test_toggle_locked_active_buffered_and_zone_picks():
    a, b = _topic("ta"), _topic("tb")
    c, z = _asset("tc"), _zone("tz")
    h = _Host([a, b], assets=[c], triggers=[z])
    # active topic selection only (the outliner path: no nodes_selected buffer)
    h._sel = {"kind": "topic", "uid": "ta", "obj": a, "filler": None, "adapter": None}
    msg = h.toggle_locked()
    assert "locked" in msg and a["locked"] is True
    # the shift-buffer pair locks together, deduped against the active asset
    h.nodes_selected = [("topic", "ta"), ("topic", "tb")]
    h._sel = {"kind": "asset", "uid": None, "obj": c, "filler": None, "adapter": None}
    msg = h.toggle_locked()
    assert a["locked"] is False and b["locked"] is True
    assert c["locked"] is True
    assert h.asset_manifest[0]["locked"] is True   # manifest synced for save
    assert "locked" in msg and "unlocked" in msg
    # a zone selected from the outliner rides the same plain-dict key
    h._sel = {"kind": "zone", "uid": "tz", "obj": z, "filler": None,
              "adapter": object()}
    h.toggle_locked()
    assert z["locked"] is True


# -------------------------------------------------------------------- undo
def test_toggle_locked_is_one_undo_step():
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
    h.toggle_locked()
    assert t["locked"] is True and h.can_undo()
    h.undo()
    assert read_locked(h.topics[0]) is False       # key absent: pre-toggle shape
    h.redo()
    assert h.topics[0]["locked"] is True


# ------------------------------------------------------- pick gating
class _PickStub(PickMixin):
    def __init__(self, topics, assets=()):
        self.topics = topics
        self.asset_nodes = list(assets)
        self.fillers, self.links = [], []
        self.show_link_helpers = False
        self.pure_select = True
        self._sel = {}

    def _ray(self, x, y):                       # straight +z through the box
        return (0.0, 70.0, -500.0), (0.0, 0.0, 1.0)


def test_locked_topic_is_not_ray_pickable():
    t = _topic("p1")
    t["_box_y"] = 0.0
    p = _PickStub([t])
    assert p.pick(0, 0) == ("topic", "p1")
    t["locked"] = True
    assert p.pick(0, 0) is None
    t["locked"] = False                          # Ctrl+K again restores picking
    assert p.pick(0, 0) == ("topic", "p1")


def test_locked_assets_and_splats_leave_the_ray_and_occlusion_pools():
    glb, splat = _asset("g1"), _asset("s1", kind="splat")
    p = _PickStub([], assets=[glb, splat])
    assert p.pick(0, 0)[1] in (glb, splat)
    glb["locked"] = True
    assert p.pick(0, 0)[1] is splat
    splat["locked"] = True
    assert p.pick(0, 0) is None
    assert p._pick_under == []                   # locked splat not a cycle ring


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

    def on_status(self, msg):
        pass


def test_outliner_marks_locked_row_and_stays_selectable(qapp):
    free, shut = _topic("f1", "Free"), _topic("l1", "Shut", locked=True)
    vp = _VP([free, shut])
    sig0 = scene_signature(vp)
    shut["locked"] = False
    assert scene_signature(vp) != sig0            # the poll rebuilds on the flip
    shut["locked"] = True

    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    row, other = panel._index[("topic", "l1")], panel._index[("topic", "f1")]
    assert row.text(2) == "Shut · locked"         # state suffix, named row kept
    assert "Ctrl+K" in row.toolTip(2)             # + the release hint
    assert "locked" not in other.text(2)          # the free row untouched
    # THE contract: a locked entity stays selectable from its outliner row
    assert panel._apply_desc(("topic", "l1")) is True
    assert vp.picked == [("topic", "l1")]
    # ... while the viewport ray would skip it entirely
    assert _PickStub([shut], assets=()).pick(0, 0) is None


def test_outliner_locked_assets_and_zones(qapp):
    vp = _VP([])
    a = _asset("a1")
    a["locked"] = True
    z = _zone("z9")
    z["locked"] = True
    vp.asset_nodes, vp.triggers = [a], [z]
    panel = OutlinePanel(vp)
    panel.refresh(force=True)
    # row text follows the entity text/ordinal rule (display_name), like every
    # other outliner row — the lock suffix rides on top of it
    assert panel._index[("asset", "a1")].text(2) == "Asset 1 · locked"
    assert panel._index[("zone", "z9")].text(2) == "gate · locked"


# --------------------------------------------------------------- HTML export
def test_export_keeps_locked_topics_painted_but_unpickable(tmp_path, monkeypatch):
    import base64
    import gzip

    from mindmap.htmlexport import export_document_html

    monkeypatch.setenv("MINDMAP_IMAGES_DIR", str(tmp_path / "noimg"))
    doc = encode_scene({
        "camera": {"position": [0, 200, -400], "rotation": [0, 0, 0]},
        "target": [0, 0, 0],
        "topics": [_topic("free", "Free"), _topic("shut", "Shut", locked=True)],
        "links": [],
        "fillers": [],
    })
    out = tmp_path / "lock.html"
    export_document_html(out, doc)
    text = out.read_text(encoding="utf-8")
    meta = json.loads(gzip.decompress(base64.b64decode(
        text.split('<script id="mm-meta" type="text/plain">', 1)[1]
        .split("</script>", 1)[0])))
    scene = meta["scenes"]["boot.json"]
    # unlike hidden entities, locked ones STAY in the viewer — flagged
    assert {t["uid"]: t.get("locked", False) for t in scene["topics"]} \
        == {"free": False, "shut": True}
    # the viewer pick loop skips the flag (mm-pick.js mirrors viewport_pick)
    assert "if (t.locked) continue" in text or "if (a.locked) continue" in text


# -------------------------------------------------- window menu / Ctrl+K chain
def test_ctrl_k_menu_action_locks_through_the_window(qapp):
    from PySide6.QtGui import QAction, QKeySequence
    from mindmap.app.window import MainWindow

    w = MainWindow(boot_scene=False)
    w.viewport.load_boot_scene()
    t = w.viewport.topics[0]
    w.viewport._set_selection("topic", t, t["uid"], None)

    # the Ctrl+K chord lives on the Edit ▸ Lock Selected QAction (the app's
    # D25 rule: Ctrl-chords are menu-owned, window.keyPressEvent forwards them)
    acts = [a for a in w.findChildren(QAction)
            if a.shortcut() == QKeySequence("Ctrl+K")]
    assert len(acts) == 1
    assert "Lock Selected" in acts[0].text()
    acts[0].trigger()
    assert read_locked(t) is True                 # locked through the chain
    assert "locked" in w.statusBar().currentMessage().lower()
    acts[0].trigger()
    assert read_locked(t) is False
    # the bare 'k' keymap row is untouched (meta panel, not the lock — stub the
    # handler so dispatch proves the routing without opening the panel)
    hits = []
    w.keymap.handlers["open_meta_panel"] = lambda: hits.append("k")
    assert w.keymap.dispatch("k") == "open_meta_panel" and hits == ["k"]
    w.close()

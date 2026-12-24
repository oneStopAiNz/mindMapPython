"""Shift-select feedback + Blender-style selection stroke (silhouette mask).

Covers viewport.mousePressEvent's shift branch (the last click becomes the
ACTIVE selection: gizmo moves, selection_changed fires) and OutlineMixin's
pure-python halves: pick-tuple resolution/dedup for multi-draw, and the
mask VAO cache lifecycle (upload once per sha:part, release when unselected)
using GL-recording stubs — no real context needed.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytest.importorskip("PySide6")

from mindmap.app.viewport_outline import (OutlineMixin, SEL_ACTIVE, SEL_EXTRA,
                                          SEL_STROKE_PX)
from mindmap.entities import TopicEntity


# ------------------------------------------------------------------ shift click
def _vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport()
    v.resize(900, 600)
    v.ctx = v.ctx or object()                    # press() bails without a "context"
    v.gizmo.pick = lambda o, d, eye: None        # clicks reach pick(), never a handle
    return v


def _click(vp, x, y, shift=False):
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    mods = Qt.KeyboardModifier.ShiftModifier if shift else Qt.KeyboardModifier.NoModifier
    pos = QPointF(x, y)
    return vp.mousePressEvent(QMouseEvent(
        QMouseEvent.Type.MouseButtonPress, pos, pos, Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton, mods))


def _picks(vp, monkeypatch, seq):
    seq = list(seq)
    monkeypatch.setattr(vp, "pick", lambda x, y, **kw: seq.pop(0))


def test_shift_click_makes_pick_active(qapp, monkeypatch):
    """The bug this file exists for: shift-click used to be invisible in the
    viewport. It must now move the active selection (gizmo/_sel) AND keep the
    running buffer for the `l` link rule, emitting selection_changed."""
    vp = _vp(qapp)
    _picks(vp, monkeypatch, [("topic", "topic1"), ("topic", "topic2")])
    fired = []
    vp.selection_changed.connect(lambda: fired.append(1))

    _click(vp, 100, 100)
    assert vp._sel["uid"] == "topic1" and vp.nodes_selected == [("topic", "topic1")]
    n_fired = len(fired)

    _click(vp, 200, 100, shift=True)
    assert vp._sel["uid"] == "topic2"          # active followed the click
    assert vp.gizmo.target is vp._topic("topic2")
    assert vp.nodes_selected == [("topic", "topic1"), ("topic", "topic2")]
    assert len(fired) == n_fired + 1           # outliner gets its sync


def test_shift_click_repeats_are_deduped(qapp, monkeypatch):
    vp = _vp(qapp)
    _picks(vp, monkeypatch, [("topic", "topic1"), ("topic", "topic2"),
                             ("topic", "topic2")])
    _click(vp, 100, 100)
    _click(vp, 200, 100, shift=True)
    _click(vp, 200, 100, shift=True)
    assert vp.nodes_selected == [("topic", "topic1"), ("topic", "topic2")]
    assert vp._sel["uid"] == "topic2"


def test_shift_buffer_stays_two_deep(qapp, monkeypatch):
    vp = _vp(qapp)
    _picks(vp, monkeypatch, [("topic", "topic1"), ("topic", "topic2"),
                             ("topic", "topic3")])
    _click(vp, 100, 100)
    _click(vp, 150, 100, shift=True)
    _click(vp, 200, 100, shift=True)
    assert vp.nodes_selected == [("topic", "topic2"), ("topic", "topic3")]
    assert vp._sel["uid"] == "topic3"


def test_shift_click_empty_keeps_active(qapp, monkeypatch):
    vp = _vp(qapp)
    _picks(vp, monkeypatch, [("topic", "topic1"), None])
    _click(vp, 100, 100)
    _click(vp, 200, 500, shift=True)
    assert vp._sel["uid"] == "topic1"
    assert vp.nodes_selected == [("topic", "topic1")]


# ------------------------------------------------------- renderables (mask pass)
class _Stub(OutlineMixin):
    """Bare mixin host: exactly the attributes the mask pass touches."""

    def __init__(self, topics=(), fillers=(), asset_nodes=(), links=()):
        self.topics = [TopicEntity(t) for t in topics]
        self.fillers = list(fillers)
        self.asset_nodes = list(asset_nodes)
        self.links = list(links)
        self._sel = {"kind": None, "uid": None, "obj": None, "filler": None}
        self.nodes_selected = []
        self.select_mode = True
        self._mask_gpu = {}
        self._asset_payloads = {}
        self._log = []
        self.p_mask = _Prog(self._log)
        self.p_seloutline = _Prog(self._log)
        self._ctx = _Ctx(self._log)
        self._cube_vao_mask = _Obj(self._log, "mask")
        self._sel_mask_rt = _Fbo(self._log, "maskrt")

    def _topic(self, uid):
        return next((t for t in self.topics if t["uid"] == uid), None)

    def _asset_effective_pos(self, node):
        return list(node["transform"]["position"])


class _Uni:
    def __init__(self, log, name):
        self.log, self.name, self.writes = log, name, []

    def write(self, data):
        self.log.append(f"{self.name}.write")
        self.writes.append(data)

    @property
    def value(self):
        return getattr(self, "_v", None)

    @value.setter
    def value(self, v):
        self._v = v
        self.writes.append(v)
        self.log.append(f"{self.name}.value")


class _Prog:
    def __init__(self, log):
        self.log, self._u = log, {}

    def __getitem__(self, name):
        return self._u.setdefault(name, _Uni(self.log, name))


class _Obj:
    def __init__(self, log, name):
        self.log, self.name = log, name

    def release(self):
        self.log.append(f"{self.name}.release")

    def render(self, *a, **k):
        self.log.append(f"{self.name}.render")


class _Fbo:
    def __init__(self, log, name):
        self.log, self.name = log, name

    def use(self):
        self.log.append(f"{self.name}.use")

    def release(self):
        self.log.append(f"{self.name}.release")


class _Ctx:
    def __init__(self, log):
        self.log = log

    def clear(self, *a, **k):
        self.log.append("clear")

    def enable(self, flag):
        self.log.append("enable")

    def disable(self, flag):
        self.log.append("disable")

    def blend_func(self, *a):
        self.log.append("blend_func")

    def buffer(self, data):
        self.log.append("buffer")
        return _Obj(self.log, "buf")

    def vertex_array(self, prog, attrs, **k):
        return _Obj(self.log, "vao")


def _topic(uid):
    return {"uid": uid, "pos": [0.0, 70.0, 0.0], "rot": [0, 0, 0],
            "scale": [50.0, 100.0, 50.0], "_box_y": -20.0}


def _node(name="a"):
    return {"name": name, "uid": f"u-{name}", "sha": "sha1", "state": "ready",
            "visible": True, "center": [0.0, 1.0, 0.0], "half": [1.0, 1.0, 1.0],
            "transform": {"position": [0.0, 0.0, 0.0], "rotation": [0.0, 0.0, 0.0],
                          "scale": [1.0, 1.0, 1.0]}}


def test_renderables_dedupe_active_and_drop_stale():
    s = _Stub(topics=[_topic("t1"), _topic("t2")],
              fillers=[{"cubes": [_topic("f0")]}],
              asset_nodes=[_node("live")])
    t1 = s.topics[0]
    s._sel = {"kind": "topic", "uid": "t1", "obj": t1, "filler": None}
    s.nodes_selected = [
        ("topic", "t1"),                     # == active → deduped
        ("topic", "gone"),                   # deleted topic → dropped
        ("filler", (0, 0)),                  # live
        ("filler", (7, 3)),                  # missing cluster → dropped
        ("asset", s.asset_nodes[0]),         # live
        ("asset", _node("ghost")),           # not in asset_nodes → dropped
    ]
    got = s._selection_renderables()
    kinds = [(k, id(o)) for k, o, _ in got]
    assert [k for k, _, _ in got] == ["topic", "filler", "asset"]
    assert [a for _, _, a in got] == [True, False, False]
    assert kinds[0] == ("topic", id(t1))


def test_mask_strokes_active_and_extra_slots():
    s = _Stub(topics=[_topic("t1"), _topic("t2")])
    t1, t2 = s.topics
    s._sel = {"kind": "topic", "uid": "t2", "obj": t2, "filler": None}
    s.nodes_selected = [("topic", "t1"), ("topic", "t2")]
    s._paint_selection_mask(s._ctx, 800, 600, np.eye(4, dtype="f4"))
    assert s._log[0] == "maskrt.use"
    assert "clear" in s._log                       # never stale strokes
    assert s._log.count("mask.render") == 2        # solid cube into the mask
    # slot vector, not colour: R = active, G = additional
    assert sorted(s.p_mask["u_slot"].writes) == sorted([(1.0, 0.0), (0.0, 1.0)])
    # depth fully ignored by the mask pass, scene state restored afterwards
    i_first_draw = s._log.index("mask.render")
    assert s._log[0] == "maskrt.use"
    assert "clear" in s._log[:i_first_draw]
    assert len(s._log) - 1 - s._log[::-1].index("enable") > i_first_draw
    # post-pass stroke parameters configured
    assert s.p_seloutline["uThick"].value == SEL_STROKE_PX
    assert s.p_seloutline["uActive"].value == SEL_ACTIVE
    assert s.p_seloutline["uExtra"].value == SEL_EXTRA


def test_select_mode_off_clears_mask_but_draws_nothing():
    s = _Stub(topics=[_topic("t1")])
    s._sel = {"kind": "topic", "uid": "t1", "obj": s.topics[0], "filler": None}
    s.select_mode = False
    s._paint_selection_mask(s._ctx, 800, 600, np.eye(4, dtype="f4"))
    assert "clear" in s._log                       # stale strokes erased
    assert "mask.render" not in s._log


def test_asset_mask_cache_uploads_once_and_prunes_on_deselect():
    pos = np.array([[-1, 0, 0], [1, 0, 0], [0, 1, 0]], "f4")
    idx = np.array([0, 1, 2], "i4")
    s = _Stub(asset_nodes=[_node()])
    s._asset_payloads = {"sha1": {"parts": [{"position": pos, "indices": idx},
                                            {"position": np.zeros((0, 3), "f4"),
                                             "indices": np.zeros(0, "i4")}]}}
    node = s.asset_nodes[0]
    s._sel = {"kind": "asset", "uid": None, "obj": node, "filler": None}

    s._paint_selection_mask(s._ctx, 800, 600, np.eye(4, dtype="f4"))
    buffers = sum(1 for c in s._log if c == "buffer")
    assert buffers == 2                            # position + index (indexed!)
    assert s._log.count("vao.render") == 1         # degenerate part never drawn
    assert set(s._mask_gpu) == {"sha1:0", "sha1:1"}

    s._log.clear()
    s._paint_selection_mask(s._ctx, 800, 600, np.eye(4, dtype="f4"))
    assert "buffer" not in s._log                  # second frame: cache hit

    s._log.clear()
    s._sel = {"kind": None, "uid": None, "obj": None, "filler": None}
    s._paint_selection_mask(s._ctx, 800, 600, np.eye(4, dtype="f4"))
    assert sorted(c for c in s._log
                  if c in ("vao.release", "buf.release")) == \
        ["buf.release", "buf.release", "vao.release"]
    assert s._mask_gpu == {}


def test_outline_constants_are_distinct():
    assert SEL_ACTIVE != SEL_EXTRA

"""Functional link arrows: pickable, gizmo-draggable, curve anchors.

Design contract being tested:
  * link["helper"] (None = auto) is the WORLD ANCHOR the arrow sits at AND the
    Catmull/quadratic control of the curve — dragging the arrow bends the line.
  * Auto anchors follow their topics (chord midpoint + link_mid_raise).
  * Pinning is an undoable edit; double-click-release un-pins; Delete removes
    the whole link; the codec round-trips helperPosition losslessly.
"""

import copy
import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.app.bootscene import boot_links, boot_topics
from mindmap.render.procedural import link_anchor

pytest.importorskip("PySide6")


@pytest.fixture(scope="module")
def vp(qapp):
    from mindmap.app.viewport import Viewport
    return Viewport()


@pytest.fixture
def scene(vp):
    """Boot topics/links, no fillers (nothing may occlude the test rays);
    everything restored afterwards."""
    saved = (list(vp.topics), list(vp.links), list(vp.fillers),
             vp.show_link_helpers, dict(vp._sel))
    vp.topics = [dict(t) for t in boot_topics()]
    vp.links = boot_links()
    vp.fillers = []
    vp.show_link_helpers = True
    yield vp
    (vp.topics, vp.links, vp.fillers, vp.show_link_helpers, vp._sel) = saved
    vp.selected_uid = vp._sel.get("uid")
    vp.gizmo.attach(vp._sel.get("adapter") or vp._sel.get("obj"))


def _lk3(vp):
    """The topic1 -> topic3 boot link."""
    return next(l for l in vp.links if l["b"] == "topic3")


def _face(vp, point, dist=400.0, elev_deg=20.0):
    """Point the orbit camera straight at `point` (azimuth 0 = eye on -Z)."""
    vp.camera.target = [float(v) for v in point]
    vp.camera.azimuth = 0.0
    vp.camera.elevation = math.radians(elev_deg)
    vp.camera.distance = dist


# ---------------------------------------------------------------- anchors
def test_auto_anchor_is_curve_midpoint(scene):
    vp = scene
    lk = _lk3(vp)
    assert lk.get("helper") is None
    # topic1 [-100,70,-190] & topic3 [150,70,190], boxes at pos-20y:
    # control C = chord mid [25,50,0] + 10y; arrow = curve P(0.5) = (C+cm)/2
    assert np.allclose(vp._link_anchor(lk), [25.0, 55.0, 0.0])


def test_auto_anchor_follows_topics(scene):
    vp = scene
    lk = _lk3(vp)
    vp._topic("topic3")["pos"][0] += 100.0
    assert np.allclose(vp._link_anchor(lk), [75.0, 55.0, 0.0])


def test_helper_is_control_and_anchor_snaps_to_curve():
    from mindmap.render.procedural import catmull, link_control
    pa, pb = np.array([0.0, 0.0, 0.0]), np.array([2.0, 0.0, 2.0])
    C = link_control(pa, pb, [9.0, 9.0, 9.0])          # stored helper = control
    assert np.allclose(C, [9.0, 9.0, 9.0])
    M = link_anchor(pa, pb, [9.0, 9.0, 9.0])           # arrow = curve midpoint
    assert np.allclose(M, [5.0, 4.5, 5.0])
    pts = catmull(pa, C, pb)                           # curve passes through M
    assert np.allclose(pts[len(pts) // 2], M, atol=1e-4)


# ---------------------------------------------------------------- picking
def test_pick_hits_arrow(scene):
    vp = scene
    anchor = vp._link_anchor(_lk3(vp))                 # point ON the curve
    _face(vp, anchor)
    sel = vp.pick(vp.width() / 2.0, vp.height() / 2.0)
    assert sel is not None and sel[0] == "link"
    assert sel[1] is _lk3(vp)


def test_pick_center_matches_arrow_seat(scene):
    """The sphere is tested at the SAME point the cone is seated — no offset
    between what you click, what you see and what the gizmo grabs."""
    from mindmap.render.procedural import catmull, link_control
    vp = scene
    lk = _lk3(vp)
    pa, pb = vp._link_box_pair(lk)
    pts = catmull(pa, link_control(pa, pb, lk.get("helper")), pb)
    assert np.allclose(vp._link_anchor(lk), pts[len(pts) // 2], atol=1e-4)


def test_pick_ignores_arrows_when_hidden(scene):
    vp = scene
    anchor = vp._link_anchor(_lk3(vp))
    _face(vp, anchor)
    vp.show_link_helpers = False
    try:
        sel = vp.pick(vp.width() / 2.0, vp.height() / 2.0)
        assert sel is None or sel[0] != "link"
    finally:
        vp.show_link_helpers = True


def test_select_link_attaches_gizmo_anchor(scene):
    from mindmap.render.sceneops import LinkHelperAdapter
    vp = scene
    lk = _lk3(vp)
    msg = vp._select_at(("link", lk))
    assert "selected link arrow" in msg
    assert vp._sel["kind"] == "link" and vp._sel["adapter"] is not None
    assert isinstance(vp._sel["adapter"], LinkHelperAdapter)
    assert np.allclose(vp.sel_center(), [25.0, 55.0, 0.0])   # ON the curve
    assert vp.sel_top_center() == vp.sel_center()      # no box top for arrows


# ---------------------------------------------------------------- dragging
def _screen_ray(vp, world_pt, eye):
    """(o, d) ray like _ray(), but aimed through the pixel of world_pt."""
    from mindmap.render.matrix import look_at, perspective
    from mindmap.spec_constants import CAMERA
    w, h = max(vp.width(), 1), max(vp.height(), 1)
    proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
    view = look_at(eye, np.array(vp.camera.target, "f8"))
    mvp = proj @ view
    clip = mvp @ np.array([*world_pt, 1.0], "f8")
    ndc = (clip / clip[3])[:3]
    x, y = (ndc[0] + 1) / 2 * w, (1 - ndc[1]) / 2 * h
    return vp._ray(x, y)


def test_gizmo_y_drag_pins_and_bends(scene):
    """Drag the arrow (snapped on the curve) +120 along the Y handle: the
    anchor follows 1:1 with NO snap-in, link["helper"] stores the matching
    CONTROL (C = 2M - chord-mid), and the curve keeps passing through the
    arrow as topics move afterwards."""
    vp = scene
    lk = _lk3(vp)
    anchor0 = np.array(vp._link_anchor(lk))            # [25, 55, 0] — on the curve
    _face(vp, anchor0)
    vp._select_at(("link", lk))
    g = vp.gizmo
    g.space = "world"
    eye = np.array(vp.camera.position(), "f8")
    L = g.size(eye)
    o0, d0 = _screen_ray(vp, anchor0 + np.array([0.0, L * 0.5, 0.0]), eye)
    hit = g.pick(o0, d0, eye)
    assert hit == ("axis", "y")
    g.begin_drag(hit, o0, d0, eye)
    # dragging with the SAME ray must not move anything (no snap-in offset)
    before = list(g.target["pos"])
    g.drag(o0, d0, eye)
    assert np.allclose(g.target["pos"], before, atol=1e-6)
    o1, d1 = _screen_ray(vp, anchor0 + np.array([0.0, L * 0.5 + 120.0, 0.0]), eye)
    assert g.drag(o1, d1, eye) is True
    assert lk["helper"] is not None
    anchor1 = vp._link_anchor(lk)
    assert np.allclose(anchor1, anchor0 + [0.0, 120.0, 0.0], atol=1.5)
    # helper stays the web-style CONTROL: twice the anchor minus chord mid
    cm = (np.array([-100.0, 50.0, -190.0]) + np.array([150.0, 50.0, 190.0])) / 2.0
    assert np.allclose(np.array(lk["helper"]), 2.0 * np.array(anchor1) - cm,
                       atol=1.5)
    # arrow keeps its relationship to the line: topics move, anchor follows
    vp._topic("topic3")["pos"][0] += 100.0
    moved = vp._link_anchor(lk)
    assert np.allclose(moved, anchor1 + [25.0, 0.0, 0.0], atol=1e-6)


def test_pin_via_adapter_is_undoable(scene):
    vp = scene
    lk = _lk3(vp)
    vp._select_at(("link", lk))
    vp.clear_history()
    vp.begin_edit()
    vp._link_adapter(lk)["pos"] = [400.0, 300.0, -50.0]
    vp.end_edit()
    assert lk["helper"] is not None                    # pinned
    assert vp.can_undo()
    assert vp.undo() is True
    assert _lk3(vp).get("helper") is None              # un-pinned by undo


def test_release_link_arrow_unpins(scene):
    vp = scene
    lk = _lk3(vp)
    lk["helper"] = [1.0, 2.0, 3.0]
    assert vp.release_link_arrow(lk) is True
    assert lk["helper"] is None
    assert vp.release_link_arrow(lk) is False          # already auto


def test_adapter_rot_scale_writes_dropped(scene):
    vp = scene
    lk = _lk3(vp)
    a = vp._link_adapter(lk)
    a["rot"] = [1.0, 2.0, 3.0]                          # e/r modes: inert
    a["scale"] = [9.0, 9.0, 9.0]
    assert a["rot"] == [0.0, 0.0, 0.0]
    assert a["scale"] == [36.0, 36.0, 36.0]
    assert lk.get("helper") is None                     # nothing pinned either
    a["pos"] = [70.0, 80.0, 10.0]                       # pos pins via control math
    assert lk["helper"] is not None
    assert np.allclose(a["pos"], [70.0, 80.0, 10.0])    # anchor reads back 1:1
    with pytest.raises(KeyError):
        a["nope"] = 1


def test_double_click_release_via_handler(scene, monkeypatch):
    """The Qt dblclick handler releases a pinned arrow instead of fly-to."""
    vp = scene
    lk = _lk3(vp)
    lk["helper"] = [25.0, 300.0, 0.0]                  # pinned control
    _face(vp, vp._link_anchor(lk))                     # aim at the ON-CURVE arrow
    flies = []
    monkeypatch.setattr(vp, "fly_to", lambda *a, **k: flies.append(a))
    x, y = vp.width() / 2.0, vp.height() / 2.0
    vp.mouseDoubleClickEvent(_FakeMouseEvent(x, y))
    assert lk["helper"] is None and flies == []
    assert vp._sel["kind"] == "link"                   # re-selected + gizmo moved


class _FakeMouseEvent:
    def __init__(self, x, y):
        self._p = (x, y)

    def position(self):
        class P:
            def __init__(self, x, y):
                self._x, self._y = x, y

            def x(self):
                return self._x

            def y(self):
                return self._y
        return P(*self._p)


# ---------------------------------------------------------------- deletion
def test_delete_selected_removes_link(scene):
    vp = scene
    lk = _lk3(vp)
    vp._select_at(("link", lk))
    res = vp.delete_selected()
    assert res is not None and res[0] == "link"
    assert lk not in vp.links
    assert len(vp.links) == 1                          # the other boot link stays
    assert vp._sel["obj"] is None


# ---------------------------------------------------------------- persistence
def test_codec_missing_helper_is_auto():
    from mindmap.io.scene_json import decode_scene, encode_scene
    web = {"topics": [
        {"uid": "A", "posList": [0, 70, 0], "colorList": [1, 1, 1],
         "scaleList": [50, 100, 50], "message": "a", "addLight": True,
         "textMesh": {}, "light": {}, "topicBox": {},
         "links": [{"parent": "A", "child": "B"}], "uid": "A"},
        {"uid": "B", "posList": [100, 70, 100], "colorList": [1, 1, 1],
         "scaleList": [50, 100, 50], "message": "b", "addLight": True,
         "textMesh": {}, "light": {}, "topicBox": {}, "links": [], "uid": "B"}],
        "fillers": [], "camera": {}, "target": {}}
    st = decode_scene(web)
    assert st["links"][0]["helper"] is None            # no bogus [0,0,0]
    enc = encode_scene(st)
    hp = enc["topics"][0]["links"][0]["helperPosition"]
    assert hp == {"x": 50.0, "y": 60.0, "z": 50.0}     # box mids +10 raise
    assert decode_scene(enc)["links"][0]["helper"] == [50.0, 60.0, 50.0]


def test_codec_pinned_helper_roundtrips():
    from mindmap.io.scene_json import decode_scene, encode_scene
    links = [{"a": "A", "b": "B", "helper": [1.5, 2.5, 3.5]}]
    topics = [{"uid": "A", "pos": [0, 70, 0], "color": [1, 1, 1], "scale": [50, 100, 50]},
              {"uid": "B", "pos": [100, 70, 100], "color": [1, 1, 1], "scale": [50, 100, 50]}]
    enc = encode_scene({"topics": topics, "links": links, "fillers": [],
                        "camera": {"position": [0, 200, -400]}, "target": [0, 0, 0]})
    assert enc["topics"][0]["links"][0]["helperPosition"] == {"x": 1.5, "y": 2.5, "z": 3.5}
    assert decode_scene(enc)["links"][0]["helper"] == [1.5, 2.5, 3.5]


def test_load_state_preserves_pinned_helper(scene):
    vp = scene
    from mindmap.io.scene_json import dump_scene
    st = {"topics": vp.topics, "links": [{"a": "topic1", "b": "topic2",
                                          "helper": [5.0, 6.0, 7.0]}],
          "fillers": [], "camera": {"position": [0, 200, -400]}, "target": [0, 0, 0]}
    doc = copy.deepcopy(__import__("json").loads(dump_scene(st)))
    vp.load_state(doc)
    lk = next(l for l in vp.links if l["b"] == "topic2")
    assert lk["helper"] == [5.0, 6.0, 7.0]

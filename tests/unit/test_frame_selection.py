"""'f' framing (app/viewport_frame.py): the camera solves the exact fit
distance from the selection's world AABB, centres it in the viewport and
bypasses every orbit rule (dolly band, target-Y, polar) by design."""

import math
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

import numpy as np

from mindmap.render.matrix import look_at, perspective
from mindmap.spec_constants import CAMERA, CONTROLS, TWEEN

pytest.importorskip("PySide6")


@pytest.fixture(scope="module")
def vp(qapp):
    from mindmap.app.viewport import Viewport
    return Viewport()


def _settle(vp):
    """Drive the running camera tween to its end (same state the pump lands)."""
    for _ in range(200):
        if not vp.tweens.active:
            break
        vp.tweens.tick(50)


def _view_axes(c):
    """Unit eye-relative axes, same convention as FrameMixin._frame_fit_distance."""
    u = (math.cos(c.elevation) * math.sin(c.azimuth), math.sin(c.elevation),
         -math.cos(c.elevation) * math.cos(c.azimuth))
    x = (math.cos(c.azimuth), 0.0, math.sin(c.azimuth))
    y = (-math.sin(c.elevation) * math.sin(c.azimuth), math.cos(c.elevation),
         math.sin(c.elevation) * math.cos(c.azimuth))
    return u, x, y


def test_frame_topic_centres_and_records_pose(vp):
    t = vp._topic("topic1")
    vp._set_selection("topic", t, "topic1", None)
    center, half = vp.sel_bounds()
    assert center == pytest.approx(vp.sel_center())
    assert half == [t["scale"][0] / 2, t["scale"][1] / 2, t["scale"][2] / 2]
    want_d = vp._frame_fit_distance(half)
    az0, el0 = vp.camera.azimuth, vp.camera.elevation
    n = len(vp.pose_hist.poses)
    assert vp.frame_selection() == "topic1"
    assert len(vp.pose_hist.poses) == n + 1        # [ / ] history still fed
    assert vp.tweens.active
    _settle(vp)
    c = vp.camera
    assert list(c.target) == pytest.approx(center)   # selection dead-centre
    assert c.distance == pytest.approx(want_d)       # solved fit distance
    assert (c.azimuth, c.elevation) == pytest.approx((az0, el0))  # no roll jump


def test_frame_small_box_dips_under_dolly_min(vp):
    """Rule bypass proof (part 1): a 12-unit cube never fits at the spec min
    distance — framing ignores the 100 floor and lands closer."""
    cube = {"pos": [10.0, 6.0, -30.0], "rot": [0, 0, 0],
            "scale": [12.0, 12.0, 12.0], "_box_y": 0.0}
    vp.fillers[0]["cubes"].append(cube)
    vp._set_selection("filler", cube, None, (0, len(vp.fillers[0]["cubes"]) - 1))
    vp.frame_selection()
    _settle(vp)
    assert vp.camera.distance < CONTROLS.min_distance
    assert list(vp.camera.target) == pytest.approx(cube["pos"])


def test_frame_huge_asset_clears_dolly_max(vp):
    """Rule bypass proof (part 2): a capture bigger than the 800 ceiling backs
    off past it instead of framing cropped like the deprecated fly did."""
    node = {"name": "mega", "kind": "splat", "state": "ready", "visible": True,
            "center": [1200.0, 50.0, -800.0], "half": [900.0, 600.0, 700.0]}
    vp._set_selection("asset", node, None, None)
    assert vp.frame_selection() == "mega"
    _settle(vp)
    assert vp.camera.distance > CONTROLS.max_distance
    assert list(vp.camera.target) == pytest.approx(node["center"])


def test_frame_keeps_whole_box_inside_the_frustum(vp):
    """Hard check: after framing, all eight AABB corners project inside the
    viewport rect (z in [near, far] and |ndc x/y| < 1)."""
    node = {"name": "loft", "state": "ready", "visible": True,
            "center": [40.0, 15.0, 60.0], "half": [12.0, 90.0, 30.0]}
    vp._set_selection("asset", node, None, None)
    vp.frame_selection()
    _settle(vp)
    c = vp.camera
    eye = c.position()
    aspect = max(vp.width(), 1) / max(vp.height(), 1)
    mvp = perspective(CAMERA.fov, aspect, c.near, max(c.far, c.distance * 4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                p = (node["center"][0] + node["half"][0] * sx,
                     node["center"][1] + node["half"][1] * sy,
                     node["center"][2] + node["half"][2] * sz)
                # look_at(eye, target): view then project (matrix.py helpers)
                clip = mvp @ look_at(eye, c.target) @ np.array([*p, 1.0])
                ndc = [clip[i] / clip[3] for i in range(3)]
                assert -1.0 < ndc[0] < 1.0 and -1.0 < ndc[1] < 1.0, (sx, sy, sz, ndc)
                assert -1.0 < ndc[2] < 1.0, (sx, sy, sz, ndc)     # GL clip z


def test_frame_needs_a_selection(vp):
    vp._set_selection(None, None, None, None)
    n = len(vp.pose_hist.poses)
    assert vp.frame_selection() is None
    assert len(vp.pose_hist.poses) == n
    assert not vp.tweens.active


def test_frame_unloaded_asset_has_no_bounds(vp):
    node = {"name": "loading", "state": "loading", "center": None, "half": None}
    vp._set_selection("asset", node, None, None)
    assert vp.sel_bounds() is None
    assert vp.frame_selection() is None
    assert not vp.tweens.active


def test_legacy_focus_still_works(vp):
    """Deprecated but NOT deleted: the old settle-offset fly still answers for
    legacy callers (test_fillers) and the Edit menu's legacy route — it lands
    at the fixed center + (0, 100, -200) pose, size ignored."""
    t = vp._topic("topic2")
    vp._set_selection("topic", t, "topic2", None)
    n = len(vp.pose_hist.poses)
    assert vp.focus_selection() == "topic2"
    assert len(vp.pose_hist.poses) == n + 1
    assert vp.tweens.active
    _settle(vp)
    want = tuple(vp.sel_center()[i] + TWEEN.settle_offset[i] for i in range(3))
    assert vp.camera.position() == pytest.approx(want)

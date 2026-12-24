"""Gizmo math tests (Phase 6): analytic picking + constrained drag deltas."""

import math

import numpy as np
import pytest

from mindmap.render.gizmo import Gizmo


def make_gizmo(mode="translate", space="local"):
    g = Gizmo()
    g.mode, g.space = mode, space
    g.target = {"pos": [0.0, 70.0, 0.0], "rot": [0.0, 0.0, 0.0], "scale": [50.0, 50.0, 50.0]}
    g.visible = True
    return g


def ray_between(o, target):
    d = np.asarray(target, "f8") - np.asarray(o, "f8")
    return d / np.linalg.norm(d)


def test_pick_x_axis():
    g = make_gizmo()
    c = g.center()                     # (0,50,0)
    eye = np.array([300.0, 260.0, -300.0])
    L = g.size(eye)                    # respects the 0.4 default factor
    mid = c + np.array([L * 0.5, 0.0, 0.0])   # halfway along X arrow
    d = ray_between(eye, mid)
    hit = g.pick(eye, d, eye)
    assert hit == ("axis", "x")


def test_translate_axis_delta_along_x_only():
    g = make_gizmo()
    c = g.center()
    eye = np.array([300.0, 260.0, -300.0])
    start_on_axis = c + np.array([g.size(eye) * 0.6, 0.0, 0.0])
    d0 = ray_between(eye, start_on_axis)
    hit = g.pick(eye, d0, eye)
    assert hit == ("axis", "x")
    g.begin_drag(hit, eye, d0, eye)
    moved = c + np.array([150.0, 0.0, 0.0]) + np.array([0.0, 2.0, 0.0])  # small off-axis noise
    d1 = ray_between(eye, moved)
    before = list(g.target["pos"])
    assert g.drag(eye, d1, eye)
    dx = g.target["pos"][0] - before[0]
    assert dx > 30.0, "expected motion along +X"
    assert abs(g.target["pos"][1] - before[1]) < abs(dx) * 0.15
    assert abs(g.target["pos"][2] - before[2]) < abs(dx) * 0.15


def test_rotate_circle_delta_magnitude():
    g = make_gizmo(mode="rotate")
    c = g.center()
    L = g.size(np.array([0.0, 50.0, -400.0]))
    R = L * 0.85
    eye = np.array([300.0, 250.0, -300.0])  # off the X-circle plane (x != 0)
    p0 = c + np.array([0.0, R, 0.0])
    p1 = c + np.array([0.0, R * math.cos(0.5), R * math.sin(0.5)])
    d0 = ray_between(eye, p0)
    hit = g.pick(eye, d0, eye)
    assert hit is not None and hit[0] == "circle"
    g.begin_drag(hit, eye, d0, eye)
    d1 = ray_between(eye, p1)
    before = list(g.target["rot"])
    assert g.drag(eye, d1, eye)
    delta = abs(g.target["rot"][0] - before[0])
    assert 0.3 < delta < 0.7          # ~0.5 rad swept


def test_scale_axis_grows_only_that_axis():
    g = make_gizmo(mode="scale", space="world")
    c = g.center()
    eye = np.array([400.0, 400.0, -400.0])
    L = g.size(eye)
    p0 = c + np.array([L * 0.9, 0.0, 0.0])
    d0 = ray_between(eye, p0)
    hit = g.pick(eye, d0, eye)
    assert hit is not None and hit[1] == "x"
    g.begin_drag(hit, eye, d0, eye)
    p1 = c + np.array([L * 1.35, 0.0, 0.0])
    d1 = ray_between(eye, p1)
    before = list(g.target["scale"])
    assert g.drag(eye, d1, eye)
    assert g.target["scale"][0] > before[0] * 1.05
    assert g.target["scale"][1:] == before[1:]


def test_local_space_basis_rotates_with_object():
    g = make_gizmo(space="local")
    g.target["rot"] = [0.0, math.pi / 2, 0.0]
    b = g.basis()
    # 90° about Y maps world x̂ to -ẑ-ish: x basis should have z component near -1
    assert abs(b["x"][2] + 1.0) < 0.05 or abs(b["x"][2] - 1.0) < 0.05
    g.space = "world"
    b2 = g.basis()
    assert tuple(round(v) for v in b2["x"]) == (1, 0, 0)


# ------------------------------------------------------------------ drag feel
def test_drag_has_no_snap_in_on_first_move():
    """Dragging with the SAME ray that grabbed the handle moves NOTHING:
    the begin-time grab offset must be subtracted, else the object teleports
    by center->cursor the instant the mouse twitches (user-reported)."""
    g = make_gizmo()
    c = g.center()
    eye = np.array([300.0, 260.0, -300.0])
    start = c + np.array([g.size(eye) * 0.6, 0.0, 0.0])
    d0 = (start - eye) / np.linalg.norm(start - eye)
    g.begin_drag(("axis", "x"), eye, d0, eye)
    before = list(g.target["pos"])
    g.drag(eye, d0, eye)
    assert np.allclose(g.target["pos"], before)


def test_axis_drag_bounded_for_far_cursor():
    """A cursor far down the axis line moves far — but a cursor thrown AWAY
    from the line (the old ray-plane blowup zone) stays bounded."""
    g = make_gizmo()
    c = g.center()
    eye = np.array([300.0, 260.0, -300.0])
    start = c + np.array([g.size(eye) * 0.6, 0.0, 0.0])
    d0 = (start - eye) / np.linalg.norm(start - eye)
    g.begin_drag(("axis", "x"), eye, d0, eye)
    # ray grazing the axis plane toward a distant off-axis point
    far = c + np.array([40.0, 0.0, -9000.0])
    d1 = (far - eye) / np.linalg.norm(far - eye)
    before = list(g.target["pos"])
    g.drag(eye, d1, eye)
    assert abs(g.target["pos"][0] - before[0]) < 6 * g.size(eye)


def test_plane_drag_small_move_stays_small_near_horizon():
    """Plane drags map the cursor on a screen-facing plane: a ~0.2 deg cursor
    nudge moves the object a couple of world units — even when the pointer
    rays sit near the constraint plane's horizon, where the old ray-plane
    solve projected to 1e4+ units (the wildly-sensitive offscreen flights)."""
    g = make_gizmo()
    c = g.center()
    eye = np.array([300.0, 260.0, -300.0])
    grab = c + np.array([g.size(eye) * 0.3, g.size(eye) * 0.3, 0.0])
    d0 = (grab - eye) / np.linalg.norm(grab - eye)
    g.begin_drag(("plane", "xy"), eye, d0, eye)
    before = list(g.target["pos"])
    far = eye + 9000.0 * d0 + np.array([0.0, 0.0, 30.0])   # grazing the horizon
    d1 = (far - eye) / np.linalg.norm(far - eye)
    assert g.drag(eye, d1, eye) is True
    disp = np.linalg.norm(np.array(g.target["pos"]) - np.array(before))
    assert disp < 50.0


def test_trackball_no_snap_in():
    g = make_gizmo()
    c = g.center()
    eye = np.array([300.0, 260.0, -300.0])
    d0 = (c - eye) / np.linalg.norm(c - eye)
    g.begin_drag(("trackball", "c"), eye, d0, eye)
    before = list(g.target["pos"])
    g.drag(eye, d0, eye)
    assert np.allclose(g.target["pos"], before, atol=1e-9)


# ------------------------------------------------- gizmo size shortcut (D25)
def test_default_size_and_shrink_floor():
    """Default stays at a usable 0.4; '-' can shrink far below it (2026-12-22:
    zoomed to the pivot the screen-size gizmo towers over the object, so the
    floor moved from 0.4 to 0.001)."""
    from mindmap.render.gizmo import SIZE_DEFAULT, SIZE_MIN
    g = make_gizmo()
    assert math.isclose(g.size_factor, SIZE_DEFAULT)
    assert math.isclose(SIZE_DEFAULT, 0.4)
    assert math.isclose(SIZE_MIN, 0.001)


def test_size_can_shrink_to_floor():
    from mindmap.render.gizmo import SIZE_MIN
    g = make_gizmo()
    for _ in range(200):
        g.bump_size(False)
    assert math.isclose(g.size_factor, SIZE_MIN)


def test_bump_size_scales_and_clamps():
    from mindmap.render.gizmo import SIZE_DEFAULT, SIZE_MAX, SIZE_MIN, SIZE_STEP
    g = make_gizmo()
    eye = np.array([300.0, 260.0, -300.0])
    s0 = g.size(eye)
    f = g.bump_size(True)
    assert math.isclose(f, SIZE_DEFAULT * SIZE_STEP)
    assert math.isclose(g.size(eye), s0 * SIZE_STEP)
    for _ in range(40):                       # grows clamp at SIZE_MAX
        assert g.bump_size(True) <= SIZE_MAX
    for _ in range(80):                       # shrinks clamp at SIZE_MIN
        assert g.bump_size(False) >= SIZE_MIN
    assert math.isclose(g.reset_size(), SIZE_DEFAULT)
    assert math.isclose(g.size(eye), s0)


def test_size_factor_moves_the_pick_envelope():
    g = make_gizmo()
    c = g.center()
    eye = np.array([300.0, 260.0, -300.0])
    base = g.size(eye)                    # envelope at the current factor
    # a point just beyond the default arrow tip does not pick at the default factor...
    far = c + np.array([base * 1.12, 0.0, 0.0])
    d = ray_between(eye, far)
    assert g.pick(eye, d, eye) is None
    # ...but does after scaling the gizmo up (geometry + tolerances derive from size())
    g.bump_size(True)
    assert g.pick(eye, d, eye) == ("axis", "x")


# ------------------------------------------------- look primitives (2026-12-22)
def test_scale_boxes_are_solid_primitives():
    """Scale handles render as filled boxes, not wireframe edge lines."""
    g = make_gizmo(mode="scale")
    eye = np.array([300.0, 260.0, -300.0])
    scubes = [p for p in g.primitives(eye) if p[1] == "scube"]
    # 4 boxes (x, y, z, center-all) × 6 shaded faces, 6 verts per quad face
    assert len(scubes) == 24
    assert all(p[3] == "tris" and len(p[0]) == 6 for p in scubes)


def test_rotate_rings_flagged_for_thicker_lines():
    """Rotate rings draw as constant-pixel screen-space ribbons: p_basic's
    line_width is a no-op on core profiles, so the paint pass thickens
    'circle' primitives via render/thickline.py instead (2026-12-24 fix —
    LINE_WIDTH_ROTATE counts LOGICAL PIXELS and is a user knob, so the test
    pins the contract, not the current taste value)."""
    from mindmap.render.gizmo import LINE_WIDTH_DEFAULT, LINE_WIDTH_ROTATE
    assert LINE_WIDTH_ROTATE > LINE_WIDTH_DEFAULT
    g = make_gizmo(mode="rotate")
    eye = np.array([300.0, 260.0, -300.0])
    rings = [p for p in g.primitives(eye) if p[1] == "circle"]
    assert len(rings) == 3 and all(p[3] == "lines" for p in rings)


def test_auto_shrink_near_pivot():
    """2026-12-22: inside LEN the gizmo tracks camera distance (SIZE_AUTO_CAP)
    instead of keeping its world-unit floor — zooming to the pivot shrinks it
    with the view instead of engulfing it."""
    g = make_gizmo()
    c = g.center()
    f = g.size_factor
    far = g.size(c + np.array([0.0, 0.0, -400.0]))
    assert math.isclose(far, g.LEN * f)          # old regime untouched
    for dd in (120.0, 60.0, 30.0, 10.0, 3.0):    # near: L = dist * factor
        assert math.isclose(g.size(c + np.array([0.0, 0.0, -dd])), dd * f)
    assert g.size(c + np.array([0.0, 0.0, -10.0])) < far   # monotonic squeeze


def test_pick_envelope_follows_auto_shrink():
    """Geometry/picking stay in sync: a point past the shrunk tip misses."""
    g = make_gizmo()
    c = g.center()
    eye = c + np.array([80.0, 0.0, -80.0])       # ~113 from the pivot
    L = g.size(eye)
    d = ray_between(eye, c + np.array([L * 1.3, 0.0, 0.0]))
    assert g.pick(eye, d, eye) is None
    d = ray_between(eye, c + np.array([L * 0.5, 0.0, 0.0]))
    assert g.pick(eye, d, eye) == ("axis", "x")

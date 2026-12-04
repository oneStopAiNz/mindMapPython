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
    L = g.size(eye)                    # respects the (smallest) default factor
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


# ------------------------------------------------- gizmo size shortcut (D25)
def test_default_size_is_smallest():
    from mindmap.render.gizmo import SIZE_DEFAULT, SIZE_MIN
    g = make_gizmo()
    assert math.isclose(g.size_factor, SIZE_DEFAULT)
    assert math.isclose(SIZE_DEFAULT, SIZE_MIN)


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

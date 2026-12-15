"""CPU splat sorter tests (no GL): depth semantics, far-first ordering,
behind-camera handling and the re-sort gate. This is also the ORACLE the M4
compute radix sorter must reproduce index-for-index."""

import numpy as np
import pytest

from mindmap.render.splatsort import (resort_needed, sort_depths, sort_order,
                                      view_resort_needed)

I4 = np.eye(4, dtype="f4")


def _view_at(z: float) -> np.ndarray:
    """Camera on +z looking at the origin along -z (look_at convention)."""
    from mindmap.render.matrix import look_at
    return look_at(np.array([0.0, 0.0, z]), np.zeros(3))


def test_depths_increase_away_from_camera():
    view = _view_at(10.0)
    centers = np.array([[0, 0, 9], [0, 0, 0], [0, 0, -6]], "f4")
    d = sort_depths(centers, I4, view)
    assert np.allclose(d, [1.0, 10.0, 16.0], atol=1e-4)


def test_order_is_far_first():
    view = _view_at(10.0)
    centers = np.array([[0, 0, 9], [0, 0, 0], [0, 0, -6]], "f4")
    order = sort_order(sort_depths(centers, I4, view))
    assert order.dtype == np.uint32
    assert order.tolist() == [2, 1, 0]           # 16, 10, 1 -> far first


def test_behind_camera_clamped_not_dropped():
    view = _view_at(10.0)
    centers = np.array([[0, 0, 20], [0, 0, 0]], "f4")   # first is behind eye
    d = sort_depths(centers, I4, view)
    assert d[0] < 0 and d[1] == pytest.approx(10.0)
    order = sort_order(d)
    assert order.tolist() == [1, 0]              # behind camera drawn last


def test_model_translate_shifts_depth():
    from mindmap.render.matrix import trs
    view = _view_at(10.0)
    c = np.array([[0.0, 0.0, 0.0]], "f4")
    near = sort_depths(c, trs(position=(0, 0, 5)), view)   # node moved toward?
    far = sort_depths(c, trs(position=(0, 0, -5)), view)
    assert near[0] < far[0]                       # +z is toward the camera


def test_quantization_stable_and_total():
    rng = np.random.default_rng(5)
    d = rng.uniform(0.5, 500.0, size=10_000)
    order = sort_order(d)
    assert sorted(order.tolist()) == list(range(10_000))
    assert np.all(np.diff(d[order]) <= 0.1)       # non-increasing up to bucket
    # bucket size = (500-0)/65535 ≈ 0.0076 << 0.1


def test_empty_and_single():
    assert sort_order(np.zeros(0, "f8")).size == 0
    assert sort_order(np.array([3.0])).tolist() == [0]


def test_resort_gate():
    assert resort_needed(I4, None) is True
    same = I4.copy()
    assert resort_needed(same, I4) is False
    moved = I4.copy()
    moved[3, 2] -= 0.5                            # dolly
    assert resort_needed(moved, I4) is True
    tiny = I4.copy()
    tiny[0, 0] += 1e-9
    assert resort_needed(tiny, I4) is False       # noise doesn't thrash


def test_view_gate_has_hysteresis():
    """Step 1: small orbit steps reuse the sort; big turns or moves re-sort."""
    from mindmap.render.matrix import look_at
    eye = np.array([0.0, 0.0, 10.0])
    base = look_at(eye, np.zeros(3))
    assert view_resort_needed(base, None, 10.0) is True
    assert view_resort_needed(base, base, 10.0) is False
    small = look_at(eye, np.array([0.1, 0.0, 0.0]))       # ~0.57 deg turn
    assert view_resort_needed(small, base, 10.0, angle_deg=1.0) is False
    big = look_at(eye, np.array([1.0, 0.0, 0.0]))         # ~5.7 deg turn
    assert view_resort_needed(big, base, 10.0, angle_deg=1.0) is True
    slide = np.array([0.5, 0.0, 0.0])                    # same heading, 5% of 10
    moved = look_at(eye + slide, slide + np.array([0.0, 0.0, -10.0]))
    assert view_resort_needed(moved, base, 10.0, pos_frac=0.01) is True
    assert view_resort_needed(moved, base, 100.0, pos_frac=0.01) is False

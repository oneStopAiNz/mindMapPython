"""Camera ▸ Camera Clipping Planes… — live near/far/focal frustum sliders.

Pure OrbitCamera tests (defaults, clamping, near<far guard, focal-length band
+ mm<->deg conversion) plus the Qt path: the modeless dialog must retune the
viewport camera on every slider tick, Reset must restore the spec defaults,
the CAMERA menu must carry the entry (it left the Edit menu 2026-12-26), and
re-opening must reuse one instance and re-sync to the live values. The record
persistence lives in io/scene_json.py — covered by tests/compat/test_camera_view.py.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.render.camera import (CLIP_FAR_MAX, CLIP_NEAR_MAX, CLIP_NEAR_MIN,
                                   FOV_MAX, FOV_MIN, OrbitCamera,
                                   focal_mm_from_fov, fov_from_focal_mm)
from mindmap.spec_constants import CAMERA


def test_camera_defaults_follow_spec():
    c = OrbitCamera()
    assert (c.near, c.far) == (CAMERA.near, CAMERA.far)
    assert c.fov == CAMERA.fov


def test_set_clipping_clamps_into_bands():
    c = OrbitCamera()
    n, f = c.set_clipping(0.0001, 1e9)
    assert (n, f) == (CLIP_NEAR_MIN, CLIP_FAR_MAX)
    n, f = c.set_clipping(10_000.0, 0.5)     # both out of band, near >= far
    assert n < f <= CLIP_FAR_MAX


def test_near_far_guard_pulls_near_under_far():
    c = OrbitCamera()
    n, f = c.set_clipping(80.0, 60.0)        # far below CLIP_FAR_MIN first
    assert (n, f) == (80.0, 100.0)           # far clamped up, frustum sane
    n, f = c.set_clipping(120.0, 90.0)       # both clamps land on 100 -> near >= far
    assert (n, f) == (50.0, 100.0)           # near = far / 2


def test_focal_length_band_and_conversion():
    c = OrbitCamera()
    assert c.set_fov(1.0) == FOV_MIN         # clamped up
    assert c.set_fov(300.0) == FOV_MAX       # clamped down
    # the spec 60 deg <-> mm round trip is lossless
    mm = focal_mm_from_fov(CAMERA.fov)
    assert fov_from_focal_mm(mm) == pytest.approx(CAMERA.fov, abs=1e-9)
    fov, _ = c.set_focal_length(50.0)        # telephoto -> narrower
    assert fov == pytest.approx(fov_from_focal_mm(50.0), abs=1e-9)
    assert FOV_MIN <= c.set_focal_length(-5)[0] <= FOV_MAX


def _camera_actions(win):
    for ma in win.menuBar().actions():
        if ma.menu() and ma.menu().title() == "&Camera":
            return ma.menu().actions()
    raise AssertionError("no Camera menu")


def test_viewport_action_returns_effective_planes(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        assert win.viewport.set_clipping(2.5, 4000.0) == (2.5, 4000.0)
        assert (win.viewport.camera.near, win.viewport.camera.far) == (2.5, 4000.0)
        fov, mm = win.viewport.set_focal_length(80.0)
        assert win.viewport.camera.fov == fov and mm == 80.0
    finally:
        win.close()


def test_pick_ray_uses_live_planes(qapp):
    """Picking must agree with rendering: _ray builds its projection from the
    camera's CURRENT planes, not the frozen spec constants."""
    import numpy as np
    from mindmap.app.window import MainWindow
    from mindmap.render.matrix import look_at, perspective
    win = MainWindow(boot_scene=False)
    try:
        vp = win.viewport
        vp.set_clipping(40.0, 9000.0)
        w, h = max(vp.width(), 1), max(vp.height(), 1)

        def unproject(near, far, fov):
            inv = np.linalg.inv(perspective(fov, w / h, near, far)
                                @ look_at(vp.camera.position(), vp.camera.target))
            nx, ny = 0.25 * 2 - 1, 1 - 0.3 * 2      # matches _ray(0.25*w, 0.3*h)
            p0 = inv @ np.array([nx, ny, -1.0, 1.0], "f8")
            p1 = inv @ np.array([nx, ny, 1.0, 1.0], "f8")
            o = (p0 / p0[3])[:3]
            d = (p1 / p1[3])[:3] - o
            return o, d / np.linalg.norm(d)

        o, d = vp._ray(0.25 * w, 0.3 * h)
        eo, ed = unproject(40.0, 9000.0, CAMERA.fov)
        assert np.allclose(o, eo, atol=1e-3) and np.allclose(d, ed, atol=1e-3)
        # the near origin rides the near plane: spec defaults would NOT match
        so, _ = unproject(CAMERA.near, CAMERA.far, CAMERA.fov)
        assert not np.allclose(o, so, atol=1e-3)
        # and the focal length rides along: a telephoto ray differs
        vp.set_focal_length(90.0)
        o2, d2 = vp._ray(0.25 * w, 0.3 * h)
        assert not np.allclose(d2, ed, atol=1e-3)
    finally:
        win.close()


def test_dialog_sliders_live_apply(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        win.act_clipping()
        dlg = win._clip_dlg
        assert dlg is not None and not dlg.isModal() and dlg.isVisible()
        dlg.far.setValue(3000)
        assert win.viewport.camera.far == 3000.0
        dlg.near.setValue(25)                  # slider int = units * 10
        assert win.viewport.camera.near == 2.5
        assert dlg.near_label.text() == "2.5"
        assert dlg.far_label.text() == "3000"
        dlg.focal.setValue(800)                # 80 mm, scale 10
        assert win.viewport.camera.fov == pytest.approx(fov_from_focal_mm(80.0), abs=1e-6)
        # Close hides; re-open reuses the SAME instance, resynced
        dlg.reject()
        win.act_clipping()
        assert win._clip_dlg is dlg and dlg.isVisible()
        assert dlg.near.value() == 25 and dlg.far.value() == 3000
        assert dlg.focal.value() == 800
        # a programmatic change is reflected on reopen too
        win.viewport.set_clipping(5.0, 2000.0)
        win.viewport.set_focal_length(30.0)
        win.act_clipping()
        assert dlg.near.value() == 50 and dlg.far.value() == 2000
        assert dlg.focal.value() == int(round(focal_mm_from_fov(
            win.viewport.camera.fov) * 10))
    finally:
        win.close()


def test_dialog_reset_restores_defaults(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        win.act_clipping()
        dlg = win._clip_dlg
        dlg.far.setValue(8000)
        dlg.focal.setValue(1200)
        dlg.reset()
        assert (win.viewport.camera.near, win.viewport.camera.far) == (
            CAMERA.near, CAMERA.far)
        assert win.viewport.camera.fov == CAMERA.fov
        assert dlg.near.value() == int(CAMERA.near * 10) and dlg.far.value() == int(CAMERA.far)
        assert dlg.focal.value() == int(round(focal_mm_from_fov(CAMERA.fov) * 10))
    finally:
        win.close()


def test_camera_menu_entry_opens_dialog(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _camera_actions(win)
                   if "Clipping Planes" in a.text().replace("&", ""))
        assert "Camera" in hit.text()
        hit.trigger()
        assert win._clip_dlg is not None and win._clip_dlg.isVisible()
        # the Edit menu no longer carries it (moved 2026-12-26)
        for ma in win.menuBar().actions():
            if ma.menu() and ma.menu().title() == "&Edit":
                assert not any("Clipping" in a.text()
                               for a in ma.menu().actions())
    finally:
        win.close()

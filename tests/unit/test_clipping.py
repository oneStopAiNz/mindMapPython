"""Edit ▸ Camera Clipping Planes… — live near/far frustum sliders.

Pure OrbitCamera tests (defaults, clamping, near<far guard) plus the Qt path:
the modeless dialog must retune the viewport camera on every slider tick,
Reset must restore the spec defaults, the Edit menu must carry the entry, and
re-opening must reuse one instance and re-sync to the live values.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from mindmap.render.camera import (CLIP_FAR_MAX, CLIP_NEAR_MAX, CLIP_NEAR_MIN,
                                   OrbitCamera)
from mindmap.spec_constants import CAMERA


def test_camera_defaults_follow_spec():
    c = OrbitCamera()
    assert (c.near, c.far) == (CAMERA.near, CAMERA.far)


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


def _edit_actions(win):
    for ma in win.menuBar().actions():
        if ma.menu() and ma.menu().title() == "&Edit":
            return ma.menu().actions()
    raise AssertionError("no Edit menu")


def test_viewport_action_returns_effective_planes(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        assert win.viewport.set_clipping(2.5, 4000.0) == (2.5, 4000.0)
        assert (win.viewport.camera.near, win.viewport.camera.far) == (2.5, 4000.0)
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

        def unproject(near, far):
            inv = np.linalg.inv(perspective(CAMERA.fov, w / h, near, far)
                                @ look_at(vp.camera.position(), vp.camera.target))
            nx, ny = 0.25 * 2 - 1, 1 - 0.3 * 2      # matches _ray(0.25*w, 0.3*h)
            p0 = inv @ np.array([nx, ny, -1.0, 1.0], "f8")
            p1 = inv @ np.array([nx, ny, 1.0, 1.0], "f8")
            o = (p0 / p0[3])[:3]
            d = (p1 / p1[3])[:3] - o
            return o, d / np.linalg.norm(d)

        o, d = vp._ray(0.25 * w, 0.3 * h)
        eo, ed = unproject(40.0, 9000.0)
        assert np.allclose(o, eo, atol=1e-3) and np.allclose(d, ed, atol=1e-3)
        # the near origin rides the near plane: spec defaults would NOT match
        so, _ = unproject(CAMERA.near, CAMERA.far)
        assert not np.allclose(o, so, atol=1e-3)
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
        # Close hides; re-open reuses the SAME instance, resynced
        dlg.reject()
        win.act_clipping()
        assert win._clip_dlg is dlg and dlg.isVisible()
        assert dlg.near.value() == 25 and dlg.far.value() == 3000
        # a programmatic change is reflected on reopen too
        win.viewport.set_clipping(5.0, 2000.0)
        win.act_clipping()
        assert dlg.near.value() == 50 and dlg.far.value() == 2000
    finally:
        win.close()


def test_dialog_reset_restores_defaults(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        win.act_clipping()
        dlg = win._clip_dlg
        dlg.far.setValue(8000)
        dlg.reset()
        assert (win.viewport.camera.near, win.viewport.camera.far) == (
            CAMERA.near, CAMERA.far)
        assert dlg.near.value() == int(CAMERA.near * 10) and dlg.far.value() == int(CAMERA.far)
    finally:
        win.close()


def test_edit_menu_entry_opens_dialog(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _edit_actions(win)
                   if "Clipping Planes" in a.text().replace("&", ""))
        assert "Camera" in hit.text()
        hit.trigger()
        assert win._clip_dlg is not None and win._clip_dlg.isVisible()
    finally:
        win.close()

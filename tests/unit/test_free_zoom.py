"""View ▸ Free Zoom — lift the spec dolly clamp (100..800 -> 5..20000).

Pure OrbitCamera tests for the band switch and the re-clamp on disable, plus
the Qt path: a checkable View-menu entry whose tick stays in sync whichever
way the flag flips, wired to viewport.toggle_free_zoom.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from mindmap.render.camera import (FREE_MAX_DISTANCE, FREE_MIN_DISTANCE,
                                   OrbitCamera)
from mindmap.spec_constants import CONTROLS


def test_default_off_spec_clamp_active():
    c = OrbitCamera()
    assert c.free_zoom is False
    for _ in range(200):
        c.wheel_dolly(-1000)
    assert c.distance == CONTROLS.min_distance


def test_free_zoom_dollies_past_the_spec_band():
    c = OrbitCamera()
    c.set_free_zoom(True)
    for _ in range(300):
        c.wheel_dolly(-1000)                 # zoom in hard
    assert c.distance < CONTROLS.min_distance
    assert c.distance >= FREE_MIN_DISTANCE
    for _ in range(600):
        c.wheel_dolly(1000)                  # zoom out hard
    assert c.distance > CONTROLS.max_distance
    assert c.distance <= FREE_MAX_DISTANCE


def test_disable_reclamps_distance_at_once():
    c = OrbitCamera()
    c.set_free_zoom(True)
    for _ in range(600):
        c.wheel_dolly(1000)
    far = c.distance
    assert far > CONTROLS.max_distance
    c.set_free_zoom(False)
    assert c.distance == CONTROLS.max_distance != far


def _view_actions(win):
    for ma in win.menuBar().actions():
        if ma.menu() and ma.menu().title() == "&View":
            return ma.menu().actions()
    raise AssertionError("no View menu")


def test_view_menu_free_zoom_contract(qapp):
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _view_actions(win)
                   if a.text().replace("&", "") == "Free Zoom")
        assert hit.isCheckable() and not hit.isChecked()
        hit.trigger()                         # user click path
        assert win.viewport.camera.free_zoom is True
        assert hit.isChecked() is True
        hit.trigger()
        assert win.viewport.camera.free_zoom is False
        assert hit.isChecked() is False
    finally:
        win.close()


def test_act_free_zoom_keeps_checkable_in_sync(qapp):
    """Programmatic flip (no menu click) still re-ticks the entry — and the
    disable path reports the re-clamped distance in the status message."""
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        hit = next(a for a in _view_actions(win)
                   if a.text().replace("&", "") == "Free Zoom")
        win.viewport.camera.free_zoom = True  # flipped without the menu
        win.act_free_zoom()                    # toggles OFF, re-syncs the tick
        assert win.viewport.camera.free_zoom is False
        assert hit.isChecked() is False
        assert win.statusBar().currentMessage().startswith("free zoom OFF")
        d = win.viewport.camera.distance
        assert CONTROLS.min_distance <= d <= CONTROLS.max_distance
    finally:
        win.close()

"""F12 viewport-only fullscreen: borderless mode, chrome hide/restore, routing.

The HDR fix (2026-12-14): the mode must be a *normal-state* frameless window
covering the monitor — Qt's native WindowFullScreen state is what makes
Windows renegotiate the display and flip HDR on/off. These tests pin that
invariant plus the chrome round-trip.
"""

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt, QRect                       # noqa: E402
from PySide6.QtGui import QKeyEvent                              # noqa: E402


def _window(qapp):
    from mindmap.app.window import MainWindow
    return MainWindow(boot_scene=False)


def test_fullscreen_hides_chrome_and_restores(qapp):
    win = _window(qapp)
    win.show()
    assert not win._fullscreen
    assert not win.header.isHidden()
    assert win.menuBar().isVisible()

    win.act_toggle_fullscreen()
    assert win._fullscreen
    assert win.header.isHidden()
    assert win.menuBar().isHidden()
    assert win.statusBar().isHidden()
    # viewport stays the visible surface
    assert not win.viewport.isHidden()

    win.act_toggle_fullscreen()
    assert not win._fullscreen
    assert not win.header.isHidden()
    assert not win.menuBar().isHidden()
    assert not win.statusBar().isHidden()


def test_fullscreen_is_borderless_not_native_state(qapp, monkeypatch):
    """HDR regression guard: no Qt::WindowFullScreen state; a frameless,
    top-most window in NORMAL state covering the monitor MINUS the 1px
    detection inset (the default)."""
    monkeypatch.delenv("MINDMAP_FS_NATIVE", raising=False)
    monkeypatch.delenv("MINDMAP_FS_QT", raising=False)
    win = _window(qapp)
    win.show()
    flags_orig = win.windowFlags()
    win.act_toggle_fullscreen()
    assert not win.isFullScreen()              # native state must stay OFF
    assert not (win.windowState() & Qt.WindowFullScreen)
    assert win.windowFlags() & Qt.FramelessWindowHint
    assert win.windowFlags() & Qt.WindowStaysOnTopHint
    sg = win.screen().geometry()
    assert win.geometry() == QRect(sg.x(), sg.y(), sg.width(), sg.height() - 1)
    assert win.fullscreen_geometry() == win.geometry()

    win.act_toggle_fullscreen()
    assert not (win.windowFlags() & Qt.FramelessWindowHint)
    assert not (win.windowFlags() & Qt.WindowStaysOnTopHint)
    assert win.windowFlags() == flags_orig     # flags round-trip exactly


def test_inset_env_can_be_disabled(qapp, monkeypatch):
    """MINDMAP_FS_INSET=0 restores full pixel coverage (legacy look)."""
    monkeypatch.delenv("MINDMAP_FS_NATIVE", raising=False)
    monkeypatch.delenv("MINDMAP_FS_QT", raising=False)
    monkeypatch.setenv("MINDMAP_FS_INSET", "0")
    win = _window(qapp)
    win.show()
    win.act_toggle_fullscreen()
    assert win.geometry() == win.screen().geometry()


def test_fullscreen_native_env_fallback(qapp, monkeypatch):
    """MINDMAP_FS_NATIVE=1 restores the legacy showFullScreen() path."""
    monkeypatch.setenv("MINDMAP_FS_NATIVE", "1")
    win = _window(qapp)
    win.show()
    win.act_toggle_fullscreen()
    assert win._fs_backend_name == "native"
    assert win.isFullScreen()
    assert win._fullscreen
    win.act_toggle_fullscreen()
    assert not win.isFullScreen()
    assert not win._fullscreen


def test_backend_resolution(qapp, monkeypatch):
    """win32 backend only on the real windows platform; offscreen tests must
    take the Qt path (so no ctypes calls against fake HWNDs); env overrides
    win either way."""
    from PySide6.QtGui import QGuiApplication
    monkeypatch.delenv("MINDMAP_FS_NATIVE", raising=False)
    monkeypatch.delenv("MINDMAP_FS_QT", raising=False)
    win = _window(qapp)
    real = (sys.platform == "win32"
            and QGuiApplication.platformName() == "windows")
    assert win._fs_backend() == ("win32" if real else "qt")
    monkeypatch.setenv("MINDMAP_FS_QT", "1")
    assert win._fs_backend() == "qt"
    monkeypatch.delenv("MINDMAP_FS_QT")
    monkeypatch.setenv("MINDMAP_FS_NATIVE", "1")
    assert win._fs_backend() == "native"


def test_win32_enter_refuses_non_win32_backend(qapp):
    """_fs_win32_enter is inert unless the backend was resolved to win32 —
    the offscreen/fallback path never touches user32."""
    win = _window(qapp)
    win.show()
    win._fs_backend_name = "qt"
    assert win._fs_win32_enter() is False
    assert win._fs_win32 is None


def test_exit_fullscreen_noop_when_windowed(qapp):
    win = _window(qapp)
    win.show()
    win.act_exit_fullscreen()          # windowed: must not swallow the mode
    assert not win._fullscreen


def test_escape_key_exits_fullscreen(qapp):
    win = _window(qapp)
    win.show()
    win.keyPressEvent(QKeyEvent(QKeyEvent.KeyPress, Qt.Key_F12, Qt.NoModifier))
    assert win._fullscreen
    # Esc routes through the keypress handler → keymap → exit action
    win.keyPressEvent(QKeyEvent(QKeyEvent.KeyPress, Qt.Key_Escape, Qt.NoModifier))
    assert not win._fullscreen


def test_outliner_reappears_only_if_it_was_open(qapp):
    win = _window(qapp)
    win.show()
    win.outliner.show()                # docked + open
    win.act_toggle_fullscreen()
    assert win.outliner.isHidden()
    win.act_toggle_fullscreen()
    assert not win.outliner.isHidden()
    # a closed outliner must not pop open after a fullscreen round-trip
    win.outliner.hide()
    win.act_toggle_fullscreen()
    win.act_toggle_fullscreen()
    assert win.outliner.isHidden()

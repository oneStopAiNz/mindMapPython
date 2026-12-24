"""FullscreenMixin — viewport-only presentation mode for the main window.

Entered with **F12** (keymap action `toggle_fullscreen`, or View ▸ Fullscreen
Viewport) and left with **F12 again / Esc** (`exit_fullscreen`). The mode hides
the window chrome that would compete with the GL view — menu bar, header strip,
status bar and the Scene Outliner dock — and covers the whole display.

HDR/colour-renoegotiation background (2026-12-14/15): on some GPU+TV combos
(e.g. an LG OLED over HDMI with Windows HDR on) entering "fullscreen" makes the
display pipeline renegotiate and the TV flips its colour mode (HDR off, and on
some machines it even stays stuck until toggled manually). Three triggers exist
and this implementation avoids all of them:
  1. the native ``Qt::WindowFullScreen`` window state (``showFullScreen()``),
  2. the PLATFORM-WINDOW RECREATION caused by ``setWindowFlags()`` on a visible
     window — Qt destroys/recreates the HWND, re-attaches the GL surface and
     DWM re-registers the window, which renegotiates just as loudly, and
  3. GEOMETRIC FULLSCREEN DETECTION: a top-most window covering the monitor
     *exactly* is classified as a fullscreen/game surface by DWM+drivers, which
     promotes it to a hardware overlay plane (MPO) — that plane change flips
     the HDMI signal (colour-mode re-handshake). Countermeasures: the window
     deliberately misses the bottom pixel row by 1px by default
     (``MINDMAP_FS_INSET=0`` to cover fully again), and we set the per-window
     ``DWMWA_MPO_PREFERENCE = NEVER`` attribute around the mode (best effort —
     ignored on Windows builds without it, ``MINDMAP_FS_MPO=0`` to skip).
So the default Windows backend is a true WIN32 borderless transition: strip
``WS_CAPTION``/``WS_THICKFRAME`` with SetWindowLongW and cover the nearest
monitor rect (minus inset) with SetWindowPos — same HWND, no recreation, no
window-state change, no Qt geometry negotiation (the "QWindowsWindow::
setGeometry: Unable to set geometry … margins" warning is also gone). Exit
restores the saved style and GetWindowPlacement state (normal rect or maximized).
(NOTE: a DisplayConfig-based "restore HDR after the flip" safety net is not
possible on at least this machine: QueryDisplayConfig returns
ERROR_INVALID_PARAMETER even from clean C# P/Invoke, so prevention is the only
route — see tmp/hdr_probe5.ps1.)

Backends (first failing one falls through):
  * ``win32`` — default on the real Windows platform (no recreation),
  * ``qt``    — FramelessWindowHint path (used on non-Windows/offscreen;
                forces hide→flags→show→setGeometry so the style really
                applies and a previously maximized window is un-maximized
                first — those were the source of the geometry warning),
  * ``native``— legacy showFullScreen().
Env knobs: ``MINDMAP_FS_NATIVE=1`` → native, ``MINDMAP_FS_QT=1`` → force the
Qt-flags backend (A/B testing), ``MINDMAP_FS_INSET=0`` → full pixel coverage,
``MINDMAP_FS_MPO=0`` → skip the DWM MPO-preference attribute.

No scene state is touched; the sliding popups ride along since they are
children of the viewport. Escape deliberately bypasses popup suppression in
the keymap so fullscreen is always escapable (see app/keymap.py).
"""

from __future__ import annotations

import ctypes
import os
import sys
from ctypes import wintypes

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QGuiApplication

# ---- win32 bits (only called when platformName()=="windows") -----------------
GWL_STYLE, WS_CAPTION, WS_THICKFRAME = -16, 0x00C00000, 0x00040000
SWP_NOSIZE, SWP_NOMOVE, SWP_NOACTIVATE, SWP_FRAMECHANGED = 0x1, 0x2, 0x10, 0x20
HWND_TOPMOST, HWND_NOTOPMOST, MONITOR_DEFAULTTONEAREST = -1, -2, 2
DWMWA_MPO_PREFERENCE = 27          # Windows 11 22H2+; older builds: no-op fail
DWM_MPO_PREF_NEVER, DWM_MPO_PREF_UNINITIALIZED = 1, 0


class _RECT(ctypes.Structure):
    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]


class _MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", _RECT),
                ("rcWork", _RECT), ("dwFlags", wintypes.DWORD)]


class _WINDOWPLACEMENT(ctypes.Structure):
    _fields_ = [("length", wintypes.UINT), ("flags", wintypes.UINT),
                ("showCmd", wintypes.UINT), ("ptMinPosition", _POINT),
                ("ptMaxPosition", _POINT), ("rcNormalPosition", _RECT)]


def _env(flag: str, default: str = "1") -> bool:
    """Opt-out style env: present==default means ON; "0" turns OFF."""
    return os.environ.get(flag, default) != "0"


def _fs_inset() -> int:
    """Bottom pixel rows deliberately left uncovered (defeats geometric
    fullscreen detection); MINDMAP_FS_INSET=0 restores full coverage."""
    return 0 if os.environ.get("MINDMAP_FS_INSET") == "0" else 1


def _on_windows() -> bool:
    return sys.platform == "win32" and QGuiApplication.platformName() == "windows"


class FullscreenMixin:
    """Mixed into MainWindow (app/window.py). Uses self.header, self.outliner,
    self.viewport and _sync_menu(); state lives in _fullscreen/_fs_hidden/
    _fs_backend_name/_fs_win32/_qt_saved (initialised in MainWindow.__init__)."""

    def _fs_backend(self) -> str:
        """Resolution order: explicit env override > win32 > qt."""
        if os.environ.get("MINDMAP_FS_NATIVE") == "1":
            return "native"
        if os.environ.get("MINDMAP_FS_QT") == "1":
            return "qt"
        return "win32" if _on_windows() else "qt"

    # ------------------------------------------------------------------ enter
    def _fs_enter(self):
        self._fs_backend_name = self._fs_backend()
        self._fs_hidden = tuple(w for w in
                                (self.menuBar(), self.header,
                                 self.statusBar(), self.outliner,
                                 getattr(self, "attr_editor", None))
                                if w is not None and not w.isHidden())
        for w in self._fs_hidden:
            w.hide()
        if self._fs_backend_name == "native":
            self._fs_was_max = self.isMaximized()
            self.showFullScreen()
        elif self._fs_win32_enter():
            pass
        else:
            self._fs_backend_name = "qt"
            self._fs_qt_enter()
        self._fs_set_mpo_never(True)
        self.viewport.setFocus()
        self._fullscreen = True
        self._sync_menu("fullscreen", True)

    def _fs_win32_enter(self) -> bool:
        """Borderless WITHOUT platform-window recreation: same HWND, style
        stripped, monitor rect covered (minus the detection inset).
        Returns False → caller falls back to the Qt path."""
        if self._fs_backend_name != "win32":
            return False
        try:
            u = ctypes.windll.user32
            # Record the maximized state BEFORE showNormal(): afterwards
            # GetWindowPlacement reports SW_SHOWNORMAL and the restore would
            # drop a maximized window to its normal rect — the "window snaps
            # back to default size after the snapshot F12 dance" bug
            # (2026-12-22; the docstring here always promised the round trip).
            was_max = self.isMaximized()
            if was_max:
                self.showNormal()            # keep placement bookkeeping sane
            hwnd = wintypes.HWND(int(self.winId()))
            pl = _WINDOWPLACEMENT()
            pl.length = ctypes.sizeof(pl)
            if not u.GetWindowPlacement(hwnd, ctypes.byref(pl)):
                return False
            mi = _MONITORINFO()
            mi.cbSize = ctypes.sizeof(mi)
            hmon = u.MonitorFromWindow(hwnd, MONITOR_DEFAULTTONEAREST)
            if not hmon or not u.GetMonitorInfoW(hmon, ctypes.byref(mi)):
                return False
            rc = mi.rcMonitor
            inset = _fs_inset()
            style = u.GetWindowLongW(hwnd, GWL_STYLE)
            u.SetWindowLongW(hwnd, GWL_STYLE, style & ~(WS_CAPTION | WS_THICKFRAME))
            # HWND params MUST be typed wintypes.HWND — a bare 64-bit int would
            # be truncated to c_int and hit the wrong window (or fail).
            u.SetWindowPos(wintypes.HWND(hwnd.value), wintypes.HWND(HWND_TOPMOST),
                           rc.left, rc.top,
                           rc.right - rc.left, rc.bottom - rc.top - inset,
                           SWP_FRAMECHANGED | SWP_NOACTIVATE)
            self._fs_win32 = (hwnd.value, style, pl, was_max)
            return True
        except Exception:
            return False

    def _fs_qt_enter(self):
        screen = self.screen() or QGuiApplication.primaryScreen()
        self._qt_saved = (self.windowFlags(), self.geometry(),
                          self.isMaximized())
        # De-maximize BEFORE the style change: re-maximizing a recreated
        # frameless window is what produced the geometry-negotiation warning.
        if self.isMaximized():
            self.showNormal()
        self.hide()                          # flags must change while hidden
        self.setWindowFlags(self._qt_saved[0] | Qt.FramelessWindowHint
                            | Qt.WindowStaysOnTopHint)
        self.show()
        # after show: the real resize sticks; inset keeps the bottom row free
        self.setGeometry(screen.geometry().adjusted(0, 0, 0, -_fs_inset()))
        self.raise_()

    def _fs_set_mpo_never(self, never: bool):
        """Per-window opt-out of hardware overlay (MPO) promotion while the
        mode is active — best effort on older Windows builds."""
        if not _on_windows() or not _env("MINDMAP_FS_MPO"):
            return
        try:
            val = wintypes.DWORD(DWM_MPO_PREF_NEVER if never
                                 else DWM_MPO_PREF_UNINITIALIZED)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                wintypes.HWND(int(self.winId())), DWMWA_MPO_PREFERENCE,
                ctypes.byref(val), ctypes.sizeof(val))
        except Exception:
            pass

    # ------------------------------------------------------------------- leave
    def _fs_leave(self):
        self._fs_set_mpo_never(False)
        backend = getattr(self, "_fs_backend_name", "qt")
        if backend == "native":
            self.showNormal()
            if self._fs_was_max:
                self.showMaximized()
        elif backend == "win32" and self._fs_win32 is not None:
            self._fs_win32_leave()
        elif backend == "qt":
            self._fs_qt_leave()
        for w in self._fs_hidden:
            w.show()
        self._fs_hidden = ()
        self._fullscreen = False
        self._sync_menu("fullscreen", False)
        self.set_status("fullscreen off — window chrome restored")

    def _fs_win32_leave(self):
        hwnd, style, pl, was_max = self._fs_win32
        self._fs_win32 = None
        try:
            u = ctypes.windll.user32
            h = wintypes.HWND(hwnd)
            u.SetWindowLongW(h, GWL_STYLE, style)
            u.SetWindowPos(h, wintypes.HWND(HWND_NOTOPMOST), 0, 0, 0, 0,
                           SWP_FRAMECHANGED | SWP_NOMOVE | SWP_NOSIZE
                           | SWP_NOACTIVATE)
            # Placement restores the saved normal rect; the show state needs
            # its own call because _fs_win32_enter read the placement AFTER
            # showNormal(), so pl.showCmd is SW_SHOWNORMAL by construction.
            u.SetWindowPlacement(h, ctypes.byref(pl))
            if was_max:
                self.showMaximized()
        except Exception:
            self.showNormal()

    def _fs_qt_leave(self):
        flags, geom, was_max = self._qt_saved or (None, None, False)
        self._qt_saved = None
        if flags is not None:
            self.hide()
            self.setWindowFlags(flags)
        if was_max:
            self.showMaximized()
        else:
            self.showNormal()
            if geom is not None:
                self.setGeometry(geom)

    # ------------------------------------------------------------------ public
    def act_toggle_fullscreen(self):
        """F12: fill the whole display with the GL viewport only. Re-press (or
        Esc) restores exactly the chrome/state that was visible before."""
        if self._fullscreen:
            self._fs_leave()
        else:
            self._fs_enter()

    def act_exit_fullscreen(self):
        """Esc: only meaningful in F12 mode — a no-op in windowed mode (the
        focused text popup consumes its own Esc before it ever gets here)."""
        if self._fullscreen:
            self.act_toggle_fullscreen()

    def fullscreen_geometry(self) -> QRect | None:
        """The rect the mode covers (monitor minus inset), None when inactive —
        handy for status/diagnostics."""
        if not self._fullscreen:
            return None
        screen = self.screen() or QGuiApplication.primaryScreen()
        return screen.geometry().adjusted(0, 0, 0, -_fs_inset())

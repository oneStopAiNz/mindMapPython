"""CameraMenuMixin — MainWindow side of the Camera menu (2026-12-26).

window.py sits at its 500-line debt cap, so the handlers moved here when
Camera Clipping Planes left the Edit menu and Black Fog left the View menu.
Owns the two modeless dialogs (one instance each, re-synced on reopen) and
the viewport.on_view_settings hook that keeps the menu tick and both dialogs
honest when the state moves outside a menu click — chiefly a scene load
restoring the persisted camera_view record (planes, focal length, fog).
"""

from __future__ import annotations

from mindmap.app.clipping import ClippingDialog
from mindmap.app.fog_dialog import FogDialog


class CameraMenuMixin:
    """Mixed into MainWindow; needs self.viewport, self._sync_menu,
    self.set_status (and keeps _clip_dlg / _fog_dlg on self)."""

    def act_clipping(self):
        """Camera ▸ Camera Clipping Planes…: modeless near/far/focal sliders
        that retune the render camera live (app/clipping.py). One instance per
        window — reopening re-syncs it to the planes the sliders last set."""
        if getattr(self, "_clip_dlg", None) is None:
            self._clip_dlg = ClippingDialog(self.viewport, self)
        self._clip_dlg.sync()
        self._clip_dlg.show()
        self._clip_dlg.raise_()
        self._clip_dlg.activateWindow()
        c = self.viewport.camera
        self.set_status(f"clipping: near {c.near:g} · far {c.far:g}"
                        f" · focal {c.fov:g}°")

    def act_fog(self):
        """Camera ▸ Black Fog (Ctrl+B): gate the depth fog everywhere. The
        shaping lives in Fog Settings…; both persist via camera_view."""
        on = self.viewport.set_fog(not self.viewport.fog_enabled)
        self._sync_menu("fog", on)
        self.set_status(f"black fog {'ON' if on else 'OFF'}")

    def act_fog_settings(self):
        """Camera ▸ Fog Settings…: modeless colour / density / falloff /
        opacity / distance-window sliders (app/fog_dialog.py). One instance,
        re-synced on reopen like the clipping dialog."""
        if getattr(self, "_fog_dlg", None) is None:
            self._fog_dlg = FogDialog(self.viewport, self)
        self._fog_dlg.sync()
        self._fog_dlg.show()
        self._fog_dlg.raise_()
        self._fog_dlg.activateWindow()

    def _sync_camera_ui(self):
        """viewport.on_view_settings hook: fog (or the whole persisted camera
        view) changed outside a menu click — re-tick Camera ▸ Black Fog and
        re-sync whichever dialog is open."""
        self._sync_menu("fog", self.viewport.fog_enabled)
        for attr in ("_clip_dlg", "_fog_dlg"):
            dlg = getattr(self, attr, None)
            if dlg is not None and dlg.isVisible():
                dlg.sync()

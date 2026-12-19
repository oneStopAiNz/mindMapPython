"""TransformActionsMixin — main-window handlers for the Transform menu and the
bare-key gizmo actions (w/e/r/q, +/-).

Split out of app/window.py (2026-12-19, when `q` became pure selection). The
viewport side of these features lives in app/viewport_gizmo.py; handlers here
only route menu/keymap triggers, keep the checkable menu toggles in sync and
report to the status bar.
"""

from __future__ import annotations


class TransformActionsMixin:
    """MainWindow gizmo handlers; needs self.viewport/keymap/menu_actions."""

    def _gizmo(self, mode: str):
        self.viewport.gizmo_set_mode(mode)
        self.keymap.state["gizmo_enabled"] = True
        self._sync_menu("select_mode", self.viewport.select_mode)
        self._sync_menu("pure_select", False)   # w/e/r leave pure selection
        self.set_status(f"gizmo mode: {mode} ({self.viewport.gizmo.space} space, "
                        f"size x{self.viewport.gizmo.size_factor:.2f})")

    def act_pure_select(self):
        """'q': Maya-style pure selection — hide the transform gizmo while
        selection/editing stay live. (The web app's local/world toggle moved
        to View ▸ Transform ▸ Toggle Local/World Space, Ctrl+Shift+Q.)"""
        on = self.viewport.toggle_pure_select()
        self._sync_menu("pure_select", on)
        self.set_status("pure selection — gizmo hidden (q again, or w/e/r, "
                        "brings it back)" if on else "gizmo visible again")

    def act_gizmo_space(self):
        """View ▸ Transform ▸ Toggle Local/World Space (Ctrl+Shift+Q): the web
        app's old bare-q function, moved off the keymap when q became pure
        selection (2026-12-19)."""
        space = self.viewport.gizmo_toggle_space()
        self.keymap.state["gizmo_enabled"] = True
        self.set_status(f"transform space: {space}")

    def act_gizmo_size(self, up: bool):
        """Shortcut +/- (or View->Transform menu): scale the transform gizmo."""
        f = self.viewport.gizmo_bump_size(up)
        self.keymap.state["gizmo_enabled"] = True
        self.set_status(f"gizmo size: x{f:.2f} (+/- to scale, Ctrl+0 resets)")

    def act_gizmo_size_reset(self):
        f = self.viewport.gizmo_reset_size()
        self.set_status(f"gizmo size: reset to x{f:.2f} (default = smallest)")

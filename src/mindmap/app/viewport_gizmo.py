"""GizmoMixin — the viewport's transform-gizmo api (keys `w` `e` `r` `q`).

Split out of app/viewport_actions.py (2026-12-19, when bare `q` became pure
selection); composed into Viewport. Everything here drives the Gizmo object
(render/gizmo.py): mode switching, the pure-select visibility gate, the
local⇄world space flip and the +/- size scaling.

Gizmo visibility always obeys BOTH flags: the gizmo shows only while
`select_mode` is on and `pure_select` is off — every recompute site in the
app layer (viewport.py initialize, viewport_actions load paths,
viewport_pick._set_selection) includes `not self.pure_select`.
"""

from __future__ import annotations


class GizmoMixin:
    """Viewport gizmo api; needs self.gizmo/_sel/topics/select_mode/update()."""

    pure_select = False   # class default; Viewport.__init__ owns the flag ('q')
    edit_locked = False   # class default; GAME MODE sets it (app/gamemode.py):
                          # mouse-driven edits (gizmo drag, arrow release) inert

    # ------------------------------------------------------------------ modes
    def toggle_pure_select(self) -> bool:
        """'q' (Maya-style select tool): pure selection mode. Selection, outline
        and every edit key keep working, but the transform gizmo hides — no
        draw, hover or drag. q again shows it; w/e/r also leave the mode via
        gizmo_set_mode. Returns the new pure_select state."""
        self.pure_select = not self.pure_select
        if self.pure_select and getattr(self, "_gizmo_dragging", False):
            self._gizmo_dragging = False      # never drag an invisible gizmo
            self.gizmo.end_drag()
        self.gizmo.hover = None
        self.gizmo.visible = (self.select_mode
                              and self.gizmo.target is not None
                              and not self.pure_select)
        self.update()
        return self.pure_select

    # ------------------------------------------------------------- gizmo api
    def gizmo_set_mode(self, mode: str):
        self.gizmo.enabled = True
        self.pure_select = False          # w/e/r: the gizmo is wanted again
        self.gizmo.set_mode(mode)
        if self._sel.get("obj") is not None:
            target = self._sel.get("adapter") or self._sel["obj"]
            self.gizmo.attach(target)
        elif self.selected_uid is None and self.topics:
            self.selected_uid = self.topics[0]["uid"]
            self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = (self.select_mode
                              and self.gizmo.target is not None
                              and not self.pure_select)
        self.update()
        return self.gizmo.mode

    def gizmo_toggle_space(self) -> str:
        self.gizmo.space = "world" if self.gizmo.space == "local" else "local"
        self.update()
        return self.gizmo.space

    def gizmo_bump_size(self, up: bool) -> float:
        """Shortcut +/- (keymap gizmo_grow / gizmo_shrink, View->Transform menu):
        scale the whole transform gizmo. Returns the new size factor."""
        f = self.gizmo.bump_size(up)
        self.update()
        return f

    def gizmo_reset_size(self) -> float:
        f = self.gizmo.reset_size()
        self.update()
        return f

"""MainWindow popup undo-scoping helpers (moved out of app/window.py 2026-12-23
when the game-wiring mixin pushed the window past its architecture DEBT cap).

The sliding panels (color / text / tone) open ONE viewport undo scope for their
whole lifetime: preview writes land inside the scope, Apply rebases it into a
committed step, Cancel/Esc discards it (the popup's own revert already restored
the pre-open values). The popups (app/color_popup.py, text_popup.py,
tone_popup.py) and the file/load flows call these — semantics unchanged from
the original window.py placement.
"""

from __future__ import annotations


class WindowEditMixin:
    """Mixed into MainWindow; needs self._edit_open + self.viewport."""

    def _open_edit(self):
        """Start a viewport undo scope for a popup lifetime (idempotent, so a
        re-opened popup never double-opens the scope)."""
        if not self._edit_open:
            self.viewport.begin_edit()
            self._edit_open = True

    def _close_edit(self, commit: bool):
        """End the popup's undo scope. ``commit=False`` (Cancel/Esc) discards:
        the popup's own revert already restored the pre-open values."""
        if self._edit_open:
            self.viewport.end_edit(commit=commit)
            self._edit_open = False

    def _rebase_edit(self):
        """Popup Apply: push the recorded step, then re-open the scope at the
        newly baked state so each Apply is its own undo step."""
        if self._edit_open:
            self.viewport.end_edit(commit=True)
            self.viewport.begin_edit()

    # ---------------------------------------------------------------- framing
    def act_frame(self):
        """'f' / Edit ▸ Frame Selection (2026-12-23): fit the selection centred
        in the viewport with the orbit clamps bypassed (app/viewport_frame.py
        FrameMixin). Lives here because window.py sits at its DEBT line cap."""
        target = self.viewport.frame_selection()
        if target is not None:
            self.set_status(f"framed {target} (pose recorded)")

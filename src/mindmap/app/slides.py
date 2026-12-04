"""PanelSlider — the sliding in/out animation for the popup overlays.

Kept Qt-free (it duck-types .x()/.move()/.show()/.hide() on whatever widget it
is handed) so the bookkeeping is unit-testable without a QApplication.

HISTORY: the slide used to live in window.py as a single `self._anim_target`
slot. `_close_popups()` slides the color panel and the text panel back to back,
so the second call overwrote the first and only the text panel ever moved —
the color popup stayed on screen after Apply. Every panel now owns a slot.
"""

from __future__ import annotations


class PanelSlider:
    """Linear `step`-px-per-tick slides, one queue entry per widget.

    A panel whose target x is off-screen-left gets hidden when it arrives:
    it costs repaints otherwise and can swallow clicks near the window edge.
    """

    CLOSED_X = 0          # anything left of this counts as parked off-screen

    def __init__(self, step: int = 24):
        self.step = max(1, int(step))
        self._targets: dict[object, tuple[int, int]] = {}

    # ------------------------------------------------------------------ api
    def go(self, widget, to_x: int, y: int) -> None:
        """Queue `widget` towards (to_x, y); replaces any slide in flight."""
        self._targets[widget] = (int(to_x), int(y))
        if to_x >= self.CLOSED_X:
            widget.show()

    @property
    def busy(self) -> bool:
        return bool(self._targets)

    def step_once(self) -> bool:
        """Advance every queued panel one step; True while any is still moving."""
        for w, (to_x, y) in list(self._targets.items()):
            x = w.x()
            if x == to_x:
                del self._targets[w]
                if to_x < self.CLOSED_X:
                    w.hide()
                continue
            nxt = min(x + self.step, to_x) if to_x > x else max(x - self.step, to_x)
            w.move(nxt, y)
        return bool(self._targets)

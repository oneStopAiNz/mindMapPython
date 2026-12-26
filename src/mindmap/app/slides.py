"""PanelSlider — the sliding in/out animation for the popup overlays.

Kept Qt-free (it duck-types .x()/.move()/.show()/.hide() on whatever widget it
is handed) so the bookkeeping is unit-testable without a QApplication.

HISTORY: the slide used to live in window.py as a single `self._anim_target`
slot. `_close_popups()` slides the color panel and the text panel back to back,
so the second call overwrote the first and only the text panel ever moved —
the color popup stayed on screen after Apply. Every panel now owns a slot.
"""

from __future__ import annotations

# Design geometry per sliding panel, px at the 13px font base (§2 theming):
# (width, height, park distance offscreen-left, open x, open y).
# MainWindow mixes in PanelGeometryMixin so these RESCALE with ui.font_px —
# at the 48px ceiling a fixed 210×330 card would clip its own content.
PANEL_DESIGN = {
    "color": (210, 330, 240, 33, 66),
    "tone": (210, 330, 240, 33, 66),
    "text": (320, 620, 360, 336, 93),
}
PANEL_ATTR = {"color": "color_panel", "tone": "tone_panel", "text": "text_panel"}


class PanelGeometryMixin:
    """Scaled sizes + slide endpoints for the overlay panels (mix into
    MainWindow; needs the *_panel attributes)."""

    def panel_pos(self, name: str, opened: bool) -> tuple[int, int, int, int]:
        """(x, y, w, h) for a panel parked offscreen or slid open, in the
        active theme's scale — CLAMPED to the viewport so a 48px font grows
        the card up to (never past) the screen; the layout absorbs the rest.
        """
        from mindmap.app import theme
        pal = theme.current()
        w, h, park, ox, oy = PANEL_DESIGN[name]
        w, h, ox, oy = pal.px(w), pal.px(h), pal.px(ox), pal.px(oy)
        vp = getattr(self, "viewport", None)
        if vp is not None and vp.width() > 200 and vp.height() > 150:
            w = min(w, vp.width() - 16)
            h = min(h, vp.height() - 16)
            ox = max(4, min(ox, vp.width() - w - 8))
            oy = max(4, min(oy, vp.height() - h - 8))
            park = max(park, w + 8)           # parked = fully off the left edge
        return (ox if opened else -park, oy, w, h)

    def panel_open(self, name: str) -> tuple[int, int]:
        return self.panel_pos(name, True)[:2]

    def panel_parked(self, name: str) -> tuple[int, int]:
        return self.panel_pos(name, False)[:2]

    def apply_panel_metrics(self) -> None:
        """Re-size every panel to the live font scale; a visible panel keeps
        its open position, a hidden one re-parks offscreen (boot + theme
        reload path)."""
        for name, attr in PANEL_ATTR.items():
            panel = getattr(self, attr, None)
            if panel is None:
                continue
            x, y, w, h = self.panel_pos(name, panel.isVisible())
            panel.resize(w, h)
            panel.move(x, y)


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

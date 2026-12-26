"""ImageCanvas — the gallery's zoom/pan/present surface.

A QGraphicsView showing one picture: mouse wheel zooms around the cursor,
left-drag pans (scroll-hand), F/0 fits, 1/+/- scale, double-click forwards to
the gallery window (fullscreen toggle). Kept small and dumb: it knows about
transforms only — filtering, tags and the slideshow live in app/gallery.py.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QPixmap
from PySide6.QtWidgets import QGraphicsPixmapItem, QGraphicsScene, QGraphicsView

from mindmap.app import theme as _theme

ZOOM_STEP = 1.25           # wheel notch / +/- key factor
ZOOM_MIN = 0.02            # 2 % — never let the scale math hit zero
ZOOM_MAX = 24.0
FIT_MARGIN = 16            # px of breathing room around a fitted image


class ImageCanvas(QGraphicsView):
    """Single-image view with smooth zoom + pan; emits zoom_changed(pct)."""

    zoom_changed = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self._item = QGraphicsPixmapItem()
        self._item.setTransformationMode(Qt.SmoothTransformation)
        self._scene.addItem(self._item)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self._sync_canvas_bg()
        self.setFrameShape(QGraphicsView.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setMouseTracking(True)
        self._fit_pending = True
        self.last_percent = 0.0

    def _sync_canvas_bg(self) -> None:
        """Canvas fill = the theme's canvas colour (dark slab under pictures
        even in light mode stays neutral); re-read on theme reload."""
        self.setBackgroundBrush(QBrush(QColor(_theme.current().canvas_bg)))

    def changeEvent(self, e):
        if e.type() == QEvent.Type.PaletteChange:
            self._sync_canvas_bg()
        super().changeEvent(e)

    # ------------------------------------------------------------------ image
    def set_pixmap(self, pm: QPixmap | None) -> None:
        """Show a picture (None clears to the dark background)."""
        self._item.setPixmap(pm if pm is not None else QPixmap())
        self._fit_pending = pm is not None and not pm.isNull()
        if self._fit_pending:
            self.fit()

    def has_image(self) -> bool:
        pm = self._item.pixmap()
        return pm is not None and not pm.isNull()

    def clear(self) -> None:
        self._item.setPixmap(QPixmap())
        self._fit_pending = False

    # ------------------------------------------------------------------ zoom
    def zoom(self, factor: float) -> None:
        if not self.has_image():
            return
        self._apply_scale(self.current_scale() * factor)

    def current_scale(self) -> float:
        return float(self.transform().m11()) or 1.0

    def _apply_scale(self, target: float) -> None:
        """Scale to `target`, clamped; keeps the zoom_changed contract honest."""
        target = max(ZOOM_MIN, min(ZOOM_MAX, target))
        self.resetTransform()
        self.scale(target, target)
        pct = round(target * 100.0, 1)
        if pct != self.last_percent:
            self.last_percent = pct
            self.zoom_changed.emit(pct)

    def fit(self) -> None:
        if not self.has_image():
            return
        r = self.viewport().rect().adjusted(FIT_MARGIN, FIT_MARGIN,
                                            -FIT_MARGIN, -FIT_MARGIN)
        ir = self._item.boundingRect()
        if r.width() <= 0 or r.height() <= 0 or ir.width() <= 0 or ir.height() <= 0:
            return
        self._apply_scale(min(r.width() / ir.width(), r.height() / ir.height()))

    def actual_size(self) -> None:
        self._apply_scale(1.0)

    # ------------------------------------------------------------------ events
    def wheelEvent(self, e):
        if not self.has_image():
            return
        self.zoom(ZOOM_STEP if e.angleDelta().y() > 0 else 1.0 / ZOOM_STEP)
        e.accept()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self._fit_pending:
            # first show / grow while a fresh image waits to be framed
            self._fit_pending = False
            self.fit()

    def mouseDoubleClickEvent(self, e):
        w = self.window()
        toggle = getattr(w, "toggle_fullscreen", None)
        if callable(toggle):
            toggle()
        e.accept()

    def keyPressEvent(self, e):
        """Let navigation keys bubble to the gallery window; handle zoom here."""
        if e.key() in (Qt.Key_Plus, Qt.Key_Equal):
            self.zoom(ZOOM_STEP)
        elif e.key() in (Qt.Key_Minus, Qt.Key_Underscore):
            self.zoom(1.0 / ZOOM_STEP)
        elif e.key() == Qt.Key_0:
            self.fit()
        elif e.key() == Qt.Key_1:
            self.actual_size()
        else:
            super().keyPressEvent(e)

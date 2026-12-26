"""Screen-fit guard — dialogs/overlays that would outgrow the screen overflow
INSIDE it instead of past its edges.

Motivated by the big-font report (2026-12-26): at `ui.font_px` up to 48,
tall dialogs (the Help controls sheet, Trigger/Video-import editors, message
boxes) grow past the display and their OK/Cancel rows become unreachable.
This module gives every top-level dialog a show-time fit:

  * fits as-is  -> untouched (at most a position nudge back on screen);
  * too tall/wide -> its layout is re-hosted ONCE into a transparent
    ``QScrollArea#dialogScroll`` (guarded by a dynamic property, so repeated
    shows never double-wrap), the dialog opens at screen height and the
    content scrolls. The app-wide stylesheet paints the scroller invisible,
    so the dialog looks unchanged apart from the scrollbar.

PySide 6.12 has no QWidget.takeLayout(): the wrap drains the existing layout
item-by-item instead and REUSES it as the outer host — installing a second
layout on the dialog would be refused. QMessageBox/QInputDialog (re)lay
themselves out AFTER Show, so they are fitted one tick late, once their real
size is known; wrapping them early collapses the box to (212, 0).

``ScreenFitFilter`` is installed on the QApplication by ``theme.apply()``.
Standalone windows that manage their own chrome (the gallery: fullscreen
row hide/show) opt into a size/move CLAMP only via the ``_fitClamp`` dynamic
property — never a re-host. ``fit_to_screen(widget, avail=..., wrap=...)`` is
exposed for tests / explicit use.
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QRect, Qt, QTimer
from PySide6.QtWidgets import (QDialog, QFrame, QScrollArea, QVBoxLayout,
                               QWidget)

MARGIN = 28                       # keep this much screen free around a dialog
_FIT_PROP = "_fitScrolled"
_SELF_LAYOUT = ("QMessageBox", "QInputDialog")


def available_rect(widget) -> QRect:
    """The screen area a top-level widget may occupy (taskbar excluded)."""
    scr = widget.screen()
    if scr is None:
        return QRect(0, 0, 1920, 1080)
    return scr.availableGeometry().adjusted(MARGIN, MARGIN, -MARGIN, -MARGIN)


def scroll_wrap(dlg: QDialog) -> bool:
    """Re-host the dialog's layout into a transparent scroll area (one-shot).
    Returns True when the wrap happened, False when already applied or there
    is no layout to move."""
    if dlg.property(_FIT_PROP) or dlg.layout() is None:
        return False
    old = dlg.layout()
    inner = QWidget()
    inner.setObjectName("dialogScrollBody")   # styled opaque (app sheet); an
    lay = QVBoxLayout(inner)                  # anonymous QWidget falls back to native #efefef
    lay.setContentsMargins(old.contentsMargins())
    lay.setSpacing(old.spacing())
    while old.count():
        item = old.takeAt(0)
        if item.widget() is not None:
            item.widget().setParent(inner)
            lay.addItem(item)
        elif item.layout() is not None:
            lay.addLayout(item.layout())      # Qt reparents its widgets on activation
        else:
            lay.addItem(item)
    # reuse the drained (still-installed) layout as the outer host: PySide
    # offers no takeLayout, and QVBoxLayout(dlg) would be refused.
    old.setContentsMargins(0, 0, 0, 0)
    sa = QScrollArea(dlg)
    sa.setObjectName("dialogScroll")          # the app sheet keeps it invisible
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.NoFrame)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    sa.setWidget(inner)
    old.addWidget(sa)
    # the drained content used to pin the dialog's minimum size (Qt promotes
    # it onto the widget once a layout activated); the scroller owns the
    # overflow now, so release that floor to a sane lower bound.
    dm = dlg.minimumSize()
    dlg.setMinimumSize(min(dm.width(), 360), min(dm.height(), 260))
    dlg.setProperty(_FIT_PROP, True)
    return True


def _clamp_self_layout_box(box, avail: QRect) -> bool:
    """QMessageBox/QInputDialog reject layout re-parenting (their custom
    layouts silently drop the moved items). Fit them the supported way: cap
    the tall inner label's height (message labels word-wrap), let the box
    relayout, then size/move-clamp — buttons stay on screen, the label clips
    what no longer fits (callers wanting full content use a real scrollable
    dialog; Help ▸ Mouse && Shortcuts is one)."""
    from PySide6.QtWidgets import QLabel
    budget = max(160, avail.height() - 260)
    capped = False
    for lab in box.findChildren(QLabel):
        if lab.sizeHint().height() > budget:
            lab.setWordWrap(True)
            lab.setMaximumHeight(budget)
            capped = True
    if capped:
        box.adjustSize()
    w = min(box.width(), avail.width())
    h = min(box.height(), avail.height())
    changed = (box.width(), box.height()) != (w, h)
    if changed:
        box.resize(w, h)
    geo = box.frameGeometry()
    dx = dy = 0
    if geo.width() > 0 and geo.height() > 0:
        if geo.right() > avail.right():
            dx = avail.right() - geo.right()
        if geo.bottom() > avail.bottom():
            dy = avail.bottom() - geo.bottom()
        if geo.left() < avail.left():
            dx = avail.left() - geo.left()
        if geo.top() < avail.top():
            dy = avail.top() - geo.top()
    if dx or dy:
        box.move(box.pos().x() + dx, box.pos().y() + dy)
    return changed or bool(dx or dy)


def fit_to_screen(widget: QWidget, avail: QRect | None = None,
                  wrap: bool = True) -> bool:
    """Clamp `widget` into `avail`: scroll-wrap QDialogs whose sizeHint
    overflows, resize to at most the rect, then slide it back fully inside.
    Returns True when anything was changed. `wrap=False` (`_fitClamp`
    gallery-style windows) only size/move-clamps."""
    if not isinstance(widget, QWidget):
        return False
    avail = available_rect(widget) if avail is None else avail
    hint = widget.sizeHint()
    pre = hint
    wrapped = False
    if isinstance(widget, QDialog) and (
            hint.width() > avail.width() or hint.height() > avail.height()):
        if type(widget).__name__ in _SELF_LAYOUT:
            return _clamp_self_layout_box(widget, avail)
        if wrap:
            wrapped = scroll_wrap(widget)
            hint = widget.sizeHint()
    cur = widget.size() if widget.height() > 0 else hint
    if wrapped:
        # a wrapped dialog opens at its full need, capped to the screen —
        # not at the collapsed scroll-area hint (a postage stamp)
        cur = pre
    w = min(max(cur.width(), hint.width()), avail.width())
    h = min(max(cur.height(), hint.height()), avail.height())
    changed = (widget.width(), widget.height()) != (w, h)
    if changed:
        widget.resize(w, h)
    dx = dy = 0
    geo = widget.frameGeometry()
    if geo.width() > 0 and geo.height() > 0:      # valid once mapped
        if geo.right() > avail.right():
            dx = avail.right() - geo.right()
        if geo.bottom() > avail.bottom():
            dy = avail.bottom() - geo.bottom()
        if geo.left() < avail.left():
            dx = avail.left() - geo.left()
        if geo.top() < avail.top():
            dy = avail.top() - geo.top()
    if dx or dy:
        widget.move(widget.pos().x() + dx, widget.pos().y() + dy)
    return wrapped or changed or bool(dx or dy)


def _deferred_fit(widget) -> None:
    """Message/input boxes are fitted AFTER their own showEvent relayout."""
    try:
        if widget.isVisible():
            fit_to_screen(widget)
    except RuntimeError:                          # destroyed in the meantime
        pass


class ScreenFitFilter(QObject):
    """qApp event filter (installed by theme.apply): fit every QDialog —
    wrap + clamp — and size-clamp ``_fitClamp`` windows (the gallery).
    QMessageBox/QInputDialog go one tick late so Qt's own relayout has run.
    Menus/tooltips/docks/main windows are never targets: menus clamp
    themselves, docks scroll internally."""

    def _is_target(self, obj) -> bool:
        from PySide6.QtWidgets import QDockWidget, QMainWindow
        if not (isinstance(obj, QWidget) and obj.isWindow()):
            return False
        if isinstance(obj, (QMainWindow, QDockWidget)):
            return False
        return isinstance(obj, QDialog) or bool(obj.property("_fitClamp"))

    def eventFilter(self, obj, ev):              # noqa: N802 — Qt naming
        if (ev.type() == QEvent.Show and self._is_target(obj)
                and not obj.isFullScreen()):     # never fight a fullscreen
            if type(obj).__name__ in _SELF_LAYOUT and obj.height() <= 0:
                # Qt lays these out during Show; if size isn't computed yet,
                # fit one tick late instead of collapsing the box.
                QTimer.singleShot(0, lambda w=obj: _deferred_fit(w))
            else:
                fit_to_screen(obj, wrap=isinstance(obj, QDialog))
        return False                             # never swallow events

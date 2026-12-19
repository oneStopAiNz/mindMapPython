"""Scene Outliner — tree widget classes, split out of ``app/outliner.py``.

Owns the two QAbstractItemView behaviours the dock depends on: the
shortcut-safe tree (viewport keymap stays alive while the tree holds focus)
and the column-0 glyph delegate. Presentation constants stay in
``outline_data.py``; the panel/dock wiring in ``app/outliner.py``.
"""

from __future__ import annotations

from PySide6.QtCore import QKeyCombination, Qt
from PySide6.QtGui import QIcon, QKeySequence
from PySide6.QtWidgets import QStyledItemDelegate, QTreeWidget

from mindmap.app.outline_data import R_ICON


def _trigger_menu_chord(mw, e) -> bool:
    """Match a pressed Ctrl-combo against the main window's menu QActions and
    trigger the winner. While the outliner FLOATS it is a second window, and
    Qt only delivers WindowShortcut menu actions inside their own window's
    focus scope - so app chords (Ctrl+Z, Ctrl+D, Ctrl+G, ...) are matched
    here against the menu bar, its single source of truth. Docked, the
    shortcut system already consumed the key before this code sees it; a
    NoMatch falls through to the tree untouched."""
    combo = QKeyCombination(e.modifiers(), Qt.Key(int(e.key())))
    for top in mw.menuBar().actions():
        menu = top.menu()
        if menu is None:
            continue
        stack = [menu]
        while stack:
            m = stack.pop()
            for act in m.actions():
                sub = act.menu()
                if sub is not None:
                    stack.append(sub)
                    continue
                sc = act.shortcut()
                if sc.isEmpty() or not act.isEnabled():
                    continue
                if sc.matches(combo) == QKeySequence.SequenceMatch.ExactMatch:
                    act.trigger()
                    return True
    return False


class _GlyphDelegate(QStyledItemDelegate):
    """Centers the family glyph in the dedicated Icon column.

    The icons ride R_ICON, NOT DecorationRole: the windowsvista style under a
    QSS'd tree silently drops the style decoration path (the "no icons at
    all" report), so the delegate paints the pixmap itself after the standard
    background/selection pass. A fixed column keeps the glyph line perfectly
    aligned at any tree depth, and the DPR-aware request stays crisp on
    scaled displays."""

    def paint(self, painter, opt, idx):
        super().paint(painter, opt, idx)
        icon = idx.data(R_ICON)
        if not isinstance(icon, QIcon) or icon.isNull() or opt.widget is None:
            return
        s = 16
        dpr = max(1.0, opt.widget.devicePixelRatioF())
        pm = icon.pixmap(int(s * dpr), int(s * dpr))
        pm.setDevicePixelRatio(dpr)
        r = opt.rect
        painter.drawPixmap(r.x() + max(0, (r.width() - s) // 2),
                           r.y() + max(0, (r.height() - s) // 2), pm)


class _OutlineTree(QTreeWidget):
    """Tree that keeps the viewport's shortcuts alive while it holds focus.

    QAbstractItemView eats single-letter keys for item type-ahead and arrows
    for navigation - exactly the keys the app keymap owns (`w/e/r/s/f/...`).
    Docked, the tree sits inside the main window's focus chain, so a key the
    tree accepts never reaches MainWindow.keyPressEvent. Hand every press to
    the main window FIRST: accepted (a global shortcut fired) means the tree
    stays out of it; ignored means the key is genuinely the tree's own
    navigation (Up/Down/Left/Right/Enter/Esc). Ctrl-chords go through the
    menu-bar matcher (see _trigger_menu_chord) instead.
    """

    def __init__(self, panel):
        super().__init__(panel)
        self._panel = panel

    def keyPressEvent(self, e):
        mw = self._panel.viewport.window()
        if not hasattr(mw, "keymap"):
            return super().keyPressEvent(e)
        if e.modifiers() & Qt.ControlModifier:
            if _trigger_menu_chord(mw, e):
                e.accept()
                return
        else:
            mw.keyPressEvent(e)
            if e.isAccepted():
                return
        super().keyPressEvent(e)

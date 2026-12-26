"""The outliner's dock frame — OutlinerDock, split out of app/outliner.py on
2026-12-25 (the §6.23 Ctrl+K rows pushed that module past the 500-line gate).

Responsibility split follows the file's own history: outline_data.py holds the
presentation data, outline_view.py the tree widgets, this module the dock
host — float/dock transitions, frame hints and the spawn placement. OutlinerDock
is re-exported from ``mindmap.app.outliner``, so every existing
``from mindmap.app.outliner import OutlinerDock`` keeps working (attr_editor
subclasses it, docks.py spawns it).
"""

from __future__ import annotations

from PySide6.QtCore import QEvent, Qt, QTimer
from PySide6.QtWidgets import QApplication, QDockWidget, QWidget

# OUTLINER_QSS styling moved into the app-wide theme sheet (app/theme_qss.py,
# outliner_qss section) on 2026-12-26; the dock keeps its #outlinerDock object
# name so those scoped rules apply — docked AND floated (one app sheet covers
# floating dock windows too).


class OutlinerDock(QDockWidget):
    """Floatable / dockable host window for the outline panel.

    * spawns as its own frameless-free tool window beside the main window;
    * dragging the title bar back over the main window docks it (splitter
      resize), pulling it out floats it again;
    * while floating the frame carries minimize + maximize buttons, and the
      Qt maximize animation snaps it to the current screen.
    """

    def __init__(self, viewport, parent=None):
        # late import: mindmap.app.outliner re-exports THIS class at its tail,
        # so a module-level OutlinePanel import would close a cycle
        from mindmap.app.outliner import OutlinePanel
        super().__init__("Scene Outliner", parent)
        self.setObjectName("outlinerDock")
        self.setFeatures(QDockWidget.DockWidgetClosable
                         | QDockWidget.DockWidgetMovable
                         | QDockWidget.DockWidgetFloatable)
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setMinimumSize(260, 240)
        self._panel = OutlinePanel(viewport, self)
        self.setWidget(self._panel)

    @property
    def panel(self):
        return self._panel

    # ----------------------------------------------------------- dock <-> float
    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.Type.ParentChange:
            QTimer.singleShot(0, self._apply_frame_hints)

    def event(self, e):
        # Qt recreates the platform window on every dock<->float transition
        # (WinIdChange) - ParentChange alone misses the programmatic ones.
        # Show covers the first open. Adjust the frame after it settles.
        if e.type() in (QEvent.Type.Show, QEvent.Type.WinIdChange):
            QTimer.singleShot(0, self._apply_frame_hints)
        return super().event(e)

    def _apply_frame_hints(self, tries: int = 2):
        """Floating: grow minimize/maximize buttons (maximizable dedicated
        window). Docked: strip the hints again - on a child widget they can
        promote it to a window. Qt's own float bookkeeping can rewrite the
        flags a beat AFTER this runs, so the check re-validates a couple of
        queued times; matching bits make each pass a no-op, so it converges."""
        hints = Qt.WindowMaximizeButtonHint | Qt.WindowMinimizeButtonHint
        wanted = hints if self.isFloating() else Qt.WindowType(0)
        if self.windowFlags() & hints != wanted:
            was = self.isVisible()
            flags = self.windowFlags()
            self.setWindowFlags(flags | hints if wanted else flags & ~hints)
            # setWindowFlags recreates the frame and starts hidden
            if was or self.isFloating():
                self.show()
        if tries > 0:
            QTimer.singleShot(0, lambda: self._apply_frame_hints(tries - 1))

    def spawn(self, anchor: QWidget):
        """First open: appear as a separate window hugging the anchor's
        right-hand side (clamped to the screen it lives on)."""
        self.show()
        self.setFloating(True)
        scr = anchor.screen() or QApplication.primaryScreen()
        avail = scr.availableGeometry()
        mg = anchor.frameGeometry()
        w, h = 340, max(320, min(640, avail.height() - 90))
        w = min(w, avail.width() - 16)           # huge fonts: stay on screen
        h = min(h, avail.height() - 16)
        x = (mg.right() - w - 16 if mg.width() >= w + 160
             else min(mg.right() + 10, avail.right() - w - 8))
        y = max(avail.top() + 8, min(mg.top() + 64, avail.bottom() - h - 8))

        def settle():
            # the (un)dock transition restores Qt's remembered dock geometry
            # AFTER spawn returns: finalize the frame hints, then pin place.
            self._apply_frame_hints()
            self.setGeometry(int(x), int(y), w, h)
            self.raise_()

        QTimer.singleShot(0, settle)

"""Shell dock widgets — creation and toggle glue shared by the Scene Outliner
and the Attribute Editor.

Both panels start hidden; the first open FLOATS them beside the main window
(dock's own ``spawn``), later opens restore wherever they were left (docked or
floating). Keeping the loop table-driven means a third dockable panel is one
row here plus a class in its module. MainWindow calls create() during init
and its header buttons / View-menu actions call toggle() — the View-menu
checkmarks ride each dock's own ``toggleViewAction`` (app/menubar.py).
"""

from __future__ import annotations

from PySide6.QtCore import Qt

from mindmap.app.attr_editor import AttributeDock
from mindmap.app.outliner import OutlinerDock

# (dock class, window attribute, docked width, status label)
DOCKS = (
    (OutlinerDock, "outliner", 330, "outliner"),
    (AttributeDock, "attr_editor", 320, "attribute editor"),
)


def create(window) -> None:
    """Add the shell's dockable panels to a MainWindow (hidden until toggled).
    Call BEFORE install_menus: the View menu adopts their toggle actions."""
    for cls, attr, width, _label in DOCKS:
        dock = cls(window.viewport, window)
        window.addDockWidget(Qt.RightDockWidgetArea, dock)
        window.resizeDocks([dock], [width], Qt.Horizontal)
        dock.hide()
        setattr(window, attr, dock)
        setattr(window, f"_{attr}_spawned", False)


def toggle(window, attr: str, label: str) -> None:
    """Header button / View-menu toggle: open → close; reopen keeps the last
    docked/floating place; the very first open spawns it as its own window
    beside the shell (drag its title bar back over the window to dock it)."""
    d = getattr(window, attr)
    if not d.isHidden():                  # isHidden, not isVisible: the
        d.hide()                          # dock may float or sit docked
        window.set_status(f"{label} closed")
        return
    if getattr(window, f"_{attr}_spawned"):
        d.show()
        d.raise_()
        window.set_status(f"{label} opened")
    else:
        setattr(window, f"_{attr}_spawned", True)
        d.spawn(window)
        window.set_status(f"{label} opened — drag its title bar onto the "
                          "window to dock it, or maximize once floated")

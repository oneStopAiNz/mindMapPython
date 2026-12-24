"""Attribute Editor — a dockable inspector for the selected node.

Opens exactly like the Scene Outliner (app/docks.py): the first toggle floats
a dedicated window beside the shell; drag its title bar back over the main
window to dock it. Same minimize/maximize frame while floating.

The body is a SCROLL AREA of attribute groups so future sections (colours,
light, text, notes, …) drop in below TRANSFORMS without crowding the panel.
Today it exposes the three gizmo keys of whatever the gizmo is attached to
(``viewport.gizmo.target``): Position, Rotation (shown in degrees; the scene
stores radians) and Scale. Topics, GLB/splat assets, skyline cubes, zone
rules and link arrows all speak that pos/rot/scale protocol — plain dicts or
the adapters in render/sceneops.py. Writes that the adapter discards are
prevented up front: rot/scale rows go insensitive for link arrows, rot for
zones (§6.20).

Two-way and undo-safe: focusing a field opens a viewport edit scope
(app/history.py) so the whole gesture — arrow spam included — is ONE undo
step; every change writes live to the scene and repaints the viewport. While
the panel is on screen a fast poll mirrors gizmo drags and selection changes
back into the fields (a field under edit is never stomped).

FOCUS-SAFE like the app is viewport-first: the dock opens without taking
window activation (WA_ShowWithoutActivating), labels/scroll containers are
un-focusable, fields are ClickFocus — and while one IS focused, bare letters
and Ctrl-chords route to the main window/menu chain first (the outliner's
keyboard-safe trick, outline_view.py), Enter releases focus back. The form
paints fully dark (#attrBody QSS): the scroll content widget is styled
explicitly, or Qt leaves it native white behind the groups.
"""

from __future__ import annotations

import math

from PySide6.QtWidgets import (
    QDockWidget, QDoubleSpinBox, QApplication, QFormLayout, QGroupBox,
    QHBoxLayout, QLabel, QScrollArea, QVBoxLayout, QWidget,
)
from PySide6.QtCore import Qt, QTimer

from mindmap.app.outline_data import one_line
from mindmap.app.outliner import OutlinerDock
from mindmap.app.outline_view import _trigger_menu_chord

_RAD_DEG = 180.0 / math.pi

# (group title, gizmo key, read-scale, decimals, min, max, step, suffix).
# New attribute groups append here (or extend rebuild/_on_change for scalar
# kinds) — that is the future of this panel.
SECTIONS = (
    ("Position", "pos", 1.0, 3, -1e7, 1e7, 0.5, ""),
    ("Rotation", "rot", _RAD_DEG, 2, -1e6, 1e6, 5.0, "°"),
    ("Scale", "scale", 1.0, 3, -1e5, 1e5, 0.05, ""),
)

# gizmo keys whose writes the selection's target silently discards
READ_ONLY = {"rot": ("link", "zone"), "scale": ("link",)}

ATTR_EDITOR_QSS = """
QDockWidget#attrEditorDock { color: #9db3c8; font-weight: 600; }
QDockWidget#attrEditorDock::title {
    background: #1b1e23; padding: 5px 10px;
    border-bottom: 1px solid #26292f;
}
QDockWidget#attrEditorDock::close-button:hover,
QDockWidget#attrEditorDock::float-button:hover { background: #2f7bff; border-radius: 3px; }
#attrPanel { background: #14161a; }
QScrollArea#attrScroll { background: #14161a; border: none; }
/* QSS is C-comment only. #attrBody is the scroll CONTENT widget: unstyled
   it paints native white behind the groups (the "white panel" report) */
QScrollArea#attrScroll > QWidget { background: #14161a; }
QWidget#attrBody { background: #14161a; }
#attrName { color: #dfe6ee; font-size: 14px; font-weight: 600;
            padding: 8px 10px 0 10px; }
#attrKind { color: #6f7b88; font-size: 11px; padding: 8px 10px 0 4px; }
QGroupBox#attrGroup { color: #9db3c8; font-weight: 600; font-size: 11px;
    border: 1px solid #26292f; border-radius: 6px;
    margin-top: 10px; padding: 8px 8px 6px 8px; background: #171a1f; }
QGroupBox#attrGroup::title { subcontrol-origin: margin; left: 8px;
    padding: 0 4px; background: #14161a; }
QGroupBox#attrGroup QLabel { color: #8b95a3; font-size: 12px; }
#attrPanel QDoubleSpinBox { background: #101318; color: #d7dce2;
    border: 1px solid #26292f; border-radius: 4px; padding: 2px 4px;
    selection-background-color: #24405f; }
#attrPanel QDoubleSpinBox:focus { border: 1px solid #2f7bff; }
#attrPanel QDoubleSpinBox:disabled { color: #55606c; background: #14161a; }
#attrPanel QDoubleSpinBox::up-button, #attrPanel QDoubleSpinBox::down-button {
    width: 16px; background: #1b1e23; border: none; }
#attrPanel QDoubleSpinBox::up-button:hover,
#attrPanel QDoubleSpinBox::down-button:hover { background: #2f7bff; }
#attrPanel QScrollBar:vertical { background: #14161a; width: 8px; }
#attrPanel QScrollBar::handle:vertical { background: #2a3038;
    border-radius: 4px; min-height: 24px; }
#attrPanel QScrollBar::add-line, #attrPanel QScrollBar::sub-line { height: 0; }
#attrFoot { color: #6f7b88; font-size: 11px; padding: 3px 10px 5px 10px; }
"""


class _Spin(QDoubleSpinBox):
    """Spin box that behaves inside a viewport-first app:

    * wheel goes to the scroll area (the stock widget eats wheel events and
      nudges the value while the user scrolls);
    * ClickFocus only — never grabs focus on window activation or Tab sweeps;
    * bare LETTERS and Ctrl-chords are handed to the main window first (the
      same keyboard-safe trick as the outliner tree, outline_view), so
      `w/e/r/...` and menu shortcuts keep firing while a field is focused.
      Digits, arrows, +/-, Backspace and Delete stay with the editor.
    * ``edit_started`` hook: QAbstractSpinBox has no editingStarted signal,
      so focus-in and the first stepBy are what open the edit scope BEFORE
      the first value change (undo snapshot timing)."""

    edit_started = None                      # callable, wired by the panel
    forward_key = None                       # callable(e) -> bool consumed

    def wheelEvent(self, e):
        e.ignore()

    def focusInEvent(self, e):
        if self.edit_started is not None:
            self.edit_started()
        super().focusInEvent(e)

    def stepBy(self, steps):
        if self.edit_started is not None:
            self.edit_started()
        super().stepBy(steps)

    def keyPressEvent(self, e):
        if self.forward_key is not None and self.forward_key(e):
            e.accept()
            return
        super().keyPressEvent(e)


def _read_vals(target, key):
    """The target's [x, y, z] for key, or None when it has no such channel
    (plain dicts via .get, adapters via their get() shim in sceneops.py)."""
    if target is None:
        return None
    try:
        vals = target.get(key)
    except (KeyError, TypeError):
        return None
    if vals is None or len(vals) != 3:
        return None
    return [float(v) for v in vals]


def _describe(vp, sel) -> tuple[str, str]:
    """(name, kind) header pair — the outliner naming rule (assigned text
    wins) for whatever _set_selection currently holds."""
    kind, obj = sel.get("kind"), sel.get("obj")
    if kind == "topic" and isinstance(obj, dict):
        return one_line(obj.get("message")) or f"Topic {sel.get('uid')}", "Topic"
    if kind == "asset" and isinstance(obj, dict):
        name = obj.get("name") or one_line(obj.get("message")) or "Asset"
        fam = "Splat" if obj.get("kind") == "splat" else "GLB"
        state = "" if obj.get("state") == "ready" else f" · {obj.get('state')}"
        return name, fam + state
    if kind == "filler" and sel.get("filler"):
        ci, idx = sel["filler"]
        return f"Cube {int(idx) + 1}", f"Skyline {int(ci) + 1}"
    if kind == "link":
        return "Link arrow", "Link"
    if kind == "zone" and isinstance(obj, dict):
        return one_line(obj.get("name")) or "Zone", "Zone"
    if kind == "plane":
        return "Image Plane", "Camera"
    return "No selection", ""


class AttributePanel(QWidget):
    """Scroll-area form of the selected node's attributes (v1: transforms)."""

    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.setObjectName("attrPanel")
        self.viewport = viewport
        self._updating = False
        self._scope_open = False
        self._target = None
        self._fields: dict[tuple, _Spin] = {}
        self._scale: dict[str, float] = {}
        # the editor never steals the viewport's keyboard: containers stay
        # un-focusable, so clicking chrome/labels leaves focus where it was
        self.setFocusPolicy(Qt.NoFocus)

        self.name_label = QLabel("No selection", self)
        self.name_label.setObjectName("attrName")
        self.kind_label = QLabel("", self)
        self.kind_label.setObjectName("attrKind")

        body = QWidget()
        body.setObjectName("attrBody")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(10, 4, 10, 10)
        bl.setSpacing(6)
        for title, key, scale, dec, lo, hi, step, suffix in SECTIONS:
            self._scale[key] = scale
            grp = QGroupBox(title)
            grp.setObjectName("attrGroup")
            form = QFormLayout(grp)
            form.setContentsMargins(6, 2, 6, 4)
            form.setSpacing(4)
            for i, axis in enumerate("XYZ"):
                s = _Spin(grp)
                s.setFocusPolicy(Qt.ClickFocus)
                s.setRange(lo, hi)
                s.setDecimals(dec)
                s.setSingleStep(step)
                if suffix:
                    s.setSuffix(suffix)
                s.valueChanged.connect(
                    lambda v, k=key, ii=i: self._on_change(k, ii, v))
                s.edit_started = self._open_scope
                s.forward_key = self._forward_key
                s.editingFinished.connect(
                    lambda sp=s: self._edit_done(sp))
                form.addRow(axis, s)
                self._fields[(key, i)] = s
            bl.addWidget(grp)
        bl.addStretch(1)

        self.scroll = QScrollArea(self)
        self.scroll.setObjectName("attrScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setWidget(body)
        self.scroll.setFocusPolicy(Qt.NoFocus)
        self.scroll.viewport().setFocusPolicy(Qt.NoFocus)

        foot = QLabel("drag a gizmo or type here — edits record one undo step",
                      self)
        foot.setObjectName("attrFoot")

        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(self.name_label)
        lay.addWidget(self.kind_label)
        lay.addWidget(self.scroll, 1)
        lay.addWidget(foot)

        sig = getattr(viewport, "selection_changed", None)
        if sig is not None:
            sig.connect(self.rebuild)
        # fast mirror poll: only runs while the panel is on screen
        self._timer = QTimer(self)
        self._timer.setInterval(150)
        self._timer.timeout.connect(self._poll)

    # ---------------------------------------------------------------- lifecycle
    def showEvent(self, e):
        super().showEvent(e)
        self._timer.start()
        self.rebuild()

    def hideEvent(self, e):
        self._timer.stop()
        self._close_scope()
        super().hideEvent(e)

    def _poll(self):
        """Follow gizmo drags, undo restores and scene loads: a swapped or
        gone target rebuilds the form, a live target re-reads its values."""
        vp = self.viewport
        gizmo = getattr(vp, "gizmo", None)
        if getattr(gizmo, "target", None) is not self._target:
            self.rebuild()
        else:
            self._sync_values()

    # ------------------------------------------------------------------ filling
    def rebuild(self):
        self._close_scope()               # a selection change ends any gesture
        vp = self.viewport
        sel = getattr(vp, "_sel", None) or {}
        gizmo = getattr(vp, "gizmo", None)
        self._target = getattr(gizmo, "target", None)
        name, kind = _describe(vp, sel)
        self.name_label.setText(name)
        self.kind_label.setText(kind)
        kind = sel.get("kind")
        self._updating = True
        try:
            for (key, i), s in self._fields.items():
                vals = _read_vals(self._target, key)
                s.setEnabled(vals is not None
                             and kind not in READ_ONLY.get(key, ()))
                if vals is not None:
                    s.setValue(float(vals[i]) * self._scale[key])
                else:
                    s.setValue(0.0)
        finally:
            self._updating = False

    def _sync_values(self):
        target = self._target
        if target is None:
            return
        self._updating = True
        try:
            for (key, i), s in self._fields.items():
                if s.hasFocus():
                    continue              # never stomp what the user types
                vals = _read_vals(target, key)
                if vals is not None:
                    s.setValue(float(vals[i]) * self._scale[key])
        finally:
            self._updating = False

    # ------------------------------------------------------------------ writing
    def _forward_key(self, e) -> bool:
        """Outliner-style keyboard-safe focus: letters and Ctrl-chords typed
        inside a field belong to the APP first (outline_view._OutlineTree uses
        the same chain); digits/arrows/+-/Delete stay with the editor."""
        mw = self.viewport.window()
        if not hasattr(mw, "keymap"):
            return False
        if e.modifiers() & Qt.ControlModifier:
            return _trigger_menu_chord(mw, e)
        if not e.modifiers() and len(e.text()) == 1 and e.text().isalpha():
            mw.keyPressEvent(e)
            return e.isAccepted()
        return False

    def _edit_done(self, spin: _Spin):
        """editingFinished = Enter or focus-out. Close the undo scope, and if
        Enter left the cursor in the field, release focus so bare keys reach
        the viewport again instead of staying behind in the editor."""
        self._close_scope()
        if QApplication.focusWidget() is spin:
            spin.clearFocus()

    def _on_change(self, key: str, i: int, value: float):
        if self._updating:
            return
        target = self._target
        vals = _read_vals(target, key)
        if target is None or vals is None:
            return
        self._open_scope()                # belt: stepBy may skip editingStarted
        vals[i] = float(value) / self._scale[key]
        try:
            target[key] = vals
        except KeyError:
            return
        self.viewport.update()

    def _open_scope(self):
        if self._scope_open or self._target is None:
            return
        self.viewport.begin_edit()
        self._scope_open = True

    def _close_scope(self):
        if not self._scope_open:
            return
        self._scope_open = False
        self.viewport.end_edit(commit=True)


class AttributeDock(OutlinerDock):
    """Host dock for the attribute editor. Inherits the outliner's
    float/dock/spawn frame behaviour (min+max buttons while floating, dock by
    dragging the title bar back); title, panel and stylesheet are its own.
    OutlinerDock.__init__ is deliberately bypassed — it builds the tree."""

    def __init__(self, viewport, parent=None):
        QDockWidget.__init__(self, "Attribute Editor", parent)
        self.setObjectName("attrEditorDock")
        # opening the editor must not yank activation away from the main
        # window: show/raise only — the viewport keeps the keyboard
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setFeatures(QDockWidget.DockWidgetClosable
                         | QDockWidget.DockWidgetMovable
                         | QDockWidget.DockWidgetFloatable)
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.setMinimumSize(280, 260)
        self._panel = AttributePanel(viewport, self)
        self.setWidget(self._panel)
        self.setStyleSheet(ATTR_EDITOR_QSS)

    def keyPressEvent(self, e):
        # floating + activated from its title bar with no field focused:
        # the window would otherwise swallow the app's bare keys
        if self._panel._forward_key(e):
            e.accept()
            return
        super().keyPressEvent(e)

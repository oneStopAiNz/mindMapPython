"""Modal & popup widgets mirroring the web app's UI surfaces.

AddTopicDialog   -> spec §3.3 (Title / Color / Add Light? / Light Intensity 1-10)
ColorPanel       -> spec §3.5 (Light/Text/Box swatch rows + Apply/Cancel)
TextPanel        -> spec §3.4 (textarea, Ctrl+Enter commits; slides in from left)

Deviations (logged): QColorDialog stands in for ngx-color's popover until the
custom picker lands (PLAN D7); the intensity slider is collected but unused,
matching the original (spec §3.3 quirk).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog, QCheckBox, QDialog, QDialogButtonBox, QGridLayout, QLabel,
    QPlainTextEdit, QPushButton, QSlider, QVBoxLayout, QWidget,
)

PANEL_BG = "background: rgba(0,0,0,185); color:#eee; border:1px solid rgba(255,255,255,110);"
BTN_QSS = ("QPushButton{background:#3d5a68;color:white;padding:6px 14px;border:1px solid "
           "#7d9aa8;} QPushButton:hover{background:#4e7183;}")
SWATCH_QSS = "min-width:150px;min-height:34px;border:1px solid #999;"


class AddTopicDialog(QDialog):
    """Field order matches web inputValuesApplied: [title, color, addLight, intensity]."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Topic")
        self.chosen_color = QColor("#FFFFFF")
        lay = QGridLayout(self)
        self.title = QPlainTextEdit("Enter a title for your topic")
        self.title.setFixedHeight(74)
        lay.addWidget(QLabel("Title:"), 0, 0)
        lay.addWidget(self.title, 0, 1)
        self.color_btn = QPushButton()
        self.color_btn.setStyleSheet(SWATCH_QSS)
        self._paint_color()
        self.color_btn.clicked.connect(self._pick_color)
        lay.addWidget(QLabel("Color"), 1, 0)
        lay.addWidget(self.color_btn, 1, 1)
        self.add_light = QCheckBox()
        self.add_light.setChecked(True)
        lay.addWidget(QLabel("Add Light?"), 2, 0)
        lay.addWidget(self.add_light, 2, 1)
        self.intensity = QSlider(Qt.Horizontal)
        self.intensity.setRange(1, 10)
        self.intensity.setValue(10)
        self.intensity_label = QLabel("10")
        self.intensity.valueChanged.connect(lambda v: self.intensity_label.setText(str(v)))
        row = QHBoxLayout_row(self.intensity, self.intensity_label)
        lay.addWidget(QLabel("Light Intensity"), 3, 0)
        lay.addLayout(row, 3, 1)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb, 4, 0, 1, 2)

    def _paint_color(self):
        self.color_btn.setStyleSheet(SWATCH_QSS + f"background:{self.chosen_color.name()};")

    def _pick_color(self):
        c = QColorDialog.getColor(self.chosen_color, self)
        if c.isValid():
            self.chosen_color = c
            self._paint_color()

    def values(self) -> list[dict]:
        """Shaped like the web modal payload: t[0]=title, t[1]=color, t[2]=addLight, t[3]=intensity."""
        return [
            {"value": self.title.toPlainText()},
            {"value": self.chosen_color.name()},          # '#rrggbb'
            {"value": self.add_light.isChecked()},
            {"value": self.intensity.value()},            # collected, deliberately unused
        ]


def QHBoxLayout_row(a, b):
    from PySide6.QtWidgets import QHBoxLayout
    lay = QHBoxLayout()
    lay.addWidget(a, 1)
    lay.addWidget(b)
    return lay


class ColorPanel(QWidget):
    """Sliding left panel: Light / Text / Box rows + Apply/Cancel (spec §3.5)."""

    def __init__(self, on_apply, on_cancel, parent=None):
        super().__init__(parent, Qt.Widget)
        self.on_apply, self.on_cancel = on_apply, on_cancel
        self.current = QColor("#000000")
        self.swatches = {}
        self.setStyleSheet(PANEL_BG)
        lay = QVBoxLayout(self)
        for kind in ("Light", "Text", "Box"):
            lay.addWidget(QLabel(kind))
            btn = QPushButton()
            btn.setStyleSheet(SWATCH_QSS + "background:#ff0000;")
            btn.clicked.connect(lambda _=False, kk=kind: self._pick(kk))
            self.swatches[kind.lower()] = btn
            lay.addWidget(btn)
        row = QHBoxLayout_row(QPushButton("Apply"), QPushButton("Cancel"))
        row.itemAt(0).widget().setStyleSheet(BTN_QSS)
        row.itemAt(1).widget().setStyleSheet(BTN_QSS)
        row.itemAt(0).widget().clicked.connect(lambda: self.on_apply(self.current))
        row.itemAt(1).widget().clicked.connect(self.on_cancel)
        lay.addLayout(row)

    def set_colors(self, color: QColor):
        self.current = QColor(color)
        for btn in self.swatches.values():
            btn.setStyleSheet(SWATCH_QSS + f"background:{color.name()};")

    def _pick(self, kind):
        c = QColorDialog.getColor(self.current, self)
        if c.isValid():
            self.current = c
            btn = self.swatches[kind.lower()]
            btn.setStyleSheet(SWATCH_QSS + f"background:{c.name()};")


class TextPanel(QWidget):
    """Sliding text popup; Ctrl+Enter fires on_commit (spec §3.4)."""

    def __init__(self, on_commit, parent=None):
        super().__init__(parent, Qt.Widget)
        self.on_commit = on_commit
        self.setStyleSheet(PANEL_BG)
        lay = QVBoxLayout(self)
        self.edit = QPlainTextEdit()
        self.edit.setPlaceholderText("Enter text — Ctrl+Enter to commit")
        f = self.edit.font()
        f.setPointSize(18)
        self.edit.setFont(f)
        self.edit.keyPressEvent = self._key
        lay.addWidget(self.edit)
        lay.addWidget(QLabel("Ctrl+Enter = commit · Esc = close (dev affordance)"))

    def _key(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter) and e.modifiers() & Qt.ControlModifier:
            self.on_commit(self.edit.toPlainText())
            return
        if e.key() == Qt.Key_Escape:  # original has no Esc; documented dev affordance
            self.on_commit(None)
            return
        QPlainTextEdit.keyPressEvent(self.edit, e)

    def begin(self, value: str = ""):
        self.edit.setPlainText("")
        self.edit.setFocus()

"""Modal & popup widgets mirroring the web app's UI surfaces.

AddTopicDialog   -> spec §3.3 (Title / Color / Add Light? / Light Intensity 1-10)
ColorPanel       -> spec §3.5 (Light/Text/Box swatch rows + Apply/Cancel)
TextPanel        -> spec §3.4 (textarea, Ctrl+Enter commits; slides in from left)

Deviations (logged): QColorDialog stands in for ngx-color's popover until the
custom picker lands (PLAN D7); the intensity slider is collected but unused,
matching the original (spec §3.3 quirk).

ColorPanel quirk fix (2026-12-05): the rows used to share one `current` colour,
so the last swatch picked won and all three components got painted with it.
Each row now owns its colour and maps to its own *HexColorOverride.
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog, QCheckBox, QDialog, QDialogButtonBox, QGridLayout, QLabel,
    QPlainTextEdit, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from mindmap.io.scene_json import COLOR_KINDS, as_rgb01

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
    """Sliding left panel: Light / Text / Box rows + Apply/Cancel (spec §3.5).

    The three rows are INDEPENDENT colours, mirroring the web's
    handleColor(hex, which): each swatch opens the picker on its own current
    colour, fires on_change(kind, color) for the live material preview, and
    Apply hands the whole {light, text, box} dict over (spec §3.5: Apply writes
    lightHexColorOverride / textHexColorOverride / boxHexColorOverride).
    """

    KINDS = COLOR_KINDS          # ("light", "text", "box")

    def __init__(self, on_apply, on_cancel, on_change=None, parent=None):
        super().__init__(parent, Qt.Widget)
        self.on_apply, self.on_cancel, self.on_change = on_apply, on_cancel, on_change
        self.colors = {kind: QColor("#ff0000") for kind in self.KINDS}
        self.swatches = {}
        self.setStyleSheet(PANEL_BG)
        lay = QVBoxLayout(self)
        for kind in self.KINDS:
            lay.addWidget(QLabel(kind.capitalize()))
            btn = QPushButton()
            btn.clicked.connect(lambda _=False, kk=kind: self._pick(kk))
            self.swatches[kind] = btn
            lay.addWidget(btn)
            self._paint_swatch(kind)
        row = QHBoxLayout_row(QPushButton("Apply"), QPushButton("Cancel"))
        for name, btn in (("apply", row.itemAt(0).widget()),
                          ("cancel", row.itemAt(1).widget())):
            btn.setObjectName(name)          # stable hook for tests/QSS
            btn.setStyleSheet(BTN_QSS)
        row.itemAt(0).widget().clicked.connect(lambda: self.on_apply(self.snapshot()))
        row.itemAt(1).widget().clicked.connect(self.on_cancel)
        lay.addLayout(row)

    # ------------------------------------------------------------------ state
    def _paint_swatch(self, kind):
        self.swatches[kind].setStyleSheet(
            SWATCH_QSS + f"background:{self.colors[kind].name()};")

    def set_colors(self, colors: dict):
        """Load {kind: colour} — rgb01 triples (scene model), '#rrggbb' or
        QColor all work; missing rows keep whatever they hold."""
        for kind in self.KINDS:
            c = colors.get(kind)
            if c is not None:
                self.colors[kind] = QColor.fromRgbF(*as_rgb01(c))
                self._paint_swatch(kind)

    def snapshot(self) -> dict:
        return {kind: QColor(c) for kind, c in self.colors.items()}

    def _pick(self, kind):
        c = QColorDialog.getColor(self.colors[kind], self)
        if not c.isValid():
            return
        self.colors[kind] = c
        self._paint_swatch(kind)
        if self.on_change is not None:
            self.on_change(kind, QColor(c))      # live preview, panel stays open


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

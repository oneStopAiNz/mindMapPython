"""Theme Editor — spawn a live UI to edit the chrome theme.

Help ▸ Theme Editor… opens this dialog. Every control applies to the WHOLE
running app the moment it moves (the one app-wide stylesheet is re-built and
re-polished), so the dialog is its own live preview. Nothing touches the
config file until **Save to config** is clicked; closing without saving
reverts to what is on disk (`ui.*` keys, §2 "Electron-style theming").

Fields (mirroring config/mindmap.json's ui section):
  * theme mode           dark / light radio buttons
  * accent               preset chips + a custom QColorDialog swatch
  * font family          QFontComboBox (ui.font_family)
  * base UI font px      9..48 slider (ui.font_px — the whole-UI scale knob)

The save path is `mindmap.config.config_path()` — the repo's
config/mindmap.json in dev, beside the exe when frozen; unknown sections in
that file (splat…) are preserved verbatim.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
from PySide6.QtWidgets import (QColorDialog, QDialog, QDialogButtonBox,
                               QFontComboBox, QHBoxLayout, QLabel,
                               QPushButton, QRadioButton, QSlider,
                               QVBoxLayout, QWidget)

from mindmap.app import theme
from mindmap.app.theme import UiSpec

# accent presets — a spread that also proves the on-accent ink flip (gold)
PRESET_ACCENTS = ("#2f7bff", "#7c4dff", "#00b894", "#e8590c", "#e64980",
                  "#f5c518", "#343a40")

BTN_FILL_QSS = ("min-width:34px;min-height:22px;border-radius:11px;"
                "border:1px solid rgba(128,128,128,200);background:{c};")


class ThemeEditorDialog(QDialog):
    """Modal live-preview editor for the ui.* config section."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("themeEditorDialog")
        self.setWindowTitle("Theme — live editor")
        self.setMinimumWidth(420)
        self._spec0 = theme.spec()               # what the app boots with
        self._saved = self._spec0                # what config currently says
        self._accent = self._spec0.accent
        self._syncing = False                    # guard: programmatic edits

        lay = QVBoxLayout(self)

        # ---- theme mode ---------------------------------------------------------
        row = QHBoxLayout()
        row.addWidget(QLabel("Theme:"))
        self.dark_btn = QRadioButton("Dark")
        self.light_btn = QRadioButton("Light")
        self.dark_btn.setChecked(self._spec0.mode == "dark")
        self.light_btn.setChecked(self._spec0.mode == "light")
        for b in (self.dark_btn, self.light_btn):
            b.toggled.connect(self._preview)
            row.addWidget(b)
        row.addStretch(1)
        lay.addLayout(row)

        # ---- accent presets + custom swatch --------------------------------------
        row = QHBoxLayout()
        row.addWidget(QLabel("Accent:"))
        self.chips: dict[str, QPushButton] = {}
        for c in PRESET_ACCENTS:
            chip = QPushButton()
            chip.setToolTip(c)
            chip.setCheckable(True)
            chip.setStyleSheet(BTN_FILL_QSS.format(c=c))
            chip.clicked.connect(lambda _=False, cc=c: self._set_accent(cc))
            self.chips[c] = chip
            row.addWidget(chip)
        self.custom_btn = QPushButton("Custom…")
        self.custom_btn.setToolTip("pick any colour")
        self.custom_btn.clicked.connect(self._pick_accent)
        row.addWidget(self.custom_btn)
        row.addStretch(1)
        lay.addLayout(row)

        # ---- font family + size ----------------------------------------------------
        row = QHBoxLayout()
        row.addWidget(QLabel("Font:"))
        self.family = QFontComboBox()
        self.family.setCurrentFont(QFont(self._spec0.font_family or "Sans Serif"))
        self.family.activated.connect(lambda _i=0: self._preview())
        row.addWidget(self.family, 1)
        lay.addLayout(row)

        row = QHBoxLayout()
        row.addWidget(QLabel("UI size:"))
        self.size = QSlider(Qt.Horizontal)
        self.size.setObjectName("themeFontPx")           # stable test/QSS hook
        self.size.setRange(*theme.FONT_PX_RANGE)
        self.size.setValue(self._spec0.font_px)
        self.size.valueChanged.connect(self._size_changed)
        row.addWidget(self.size, 1)
        self.size_label = QLabel(f"{self._spec0.font_px} px")
        row.addWidget(self.size_label)
        lay.addLayout(row)

        # ---- live-preview note + status ------------------------------------------------
        note = QLabel("Changes apply live to the whole app — nothing is written "
                      "until Save.")
        note.setObjectName("formHint")                   # themed by the sheet
        note.setWordWrap(True)
        lay.addWidget(note)
        self.status = QLabel(f"config: {theme.config_path()}")
        self.status.setObjectName("formHint")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)

        # ---- buttons -------------------------------------------------------------------
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        self.save_btn = QPushButton("Save to config")
        self.save_btn.setObjectName("apply")              # accent primary style
        self.save_btn.clicked.connect(self.save)
        revert = QPushButton("Revert")
        revert.setObjectName("cancel")
        revert.clicked.connect(self.revert)
        bb.addButton(self.save_btn, QDialogButtonBox.ActionRole)
        bb.addButton(revert, QDialogButtonBox.ActionRole)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb)

        self._mark_accent()
        self._preview()                     # sync widgets -> active palette

    # ------------------------------------------------------------------ state
    def current_spec(self) -> UiSpec:
        return UiSpec(mode="light" if self.light_btn.isChecked() else "dark",
                      accent=self._accent,
                      font_family=self.family.currentText().strip(),
                      font_px=int(self.size.value()))

    def _set_accent(self, c: str):
        self._accent = QColor(c).name()
        self._mark_accent()
        self._preview()

    def _pick_accent(self):
        col = QColorDialog.getColor(QColor(self._accent), self,
                                    "Accent colour")
        if col.isValid():
            self._set_accent(col.name())

    def _mark_accent(self):
        for c, chip in self.chips.items():
            chip.setChecked(c == self._accent)

    def _size_changed(self, v: int):
        self.size_label.setText(f"{v} px")
        self._preview()

    # ------------------------------------------------------------- live apply
    def _preview(self):
        """Rebuild + re-polish the app-wide sheet from the widget state — the
        dialog restyles itself along with everything else. File untouched."""
        if self._syncing:
            return
        self._syncing = True
        try:
            theme.apply(None, self.current_spec())
        finally:
            self._syncing = False

    def _dirty(self) -> bool:
        return self.current_spec() != self._saved

    # ---------------------------------------------------------------- actions
    def save(self) -> bool:
        try:
            path = theme.save_ui(self.current_spec())
        except ValueError as ex:
            self.status.setText(f"save failed: {ex}")
            return False
        self._saved = self.current_spec()
        self.status.setText(f"saved ui.* to {path}")
        return True

    def revert(self):
        """Back to the config file's truth (env overrides respected, same
        resolution as Help ▸ Reload Theme)."""
        pal = theme.reload()
        spec = theme.spec()
        self._syncing = True
        try:
            self._accent = spec.accent
            self.dark_btn.setChecked(spec.mode == "dark")
            self.light_btn.setChecked(spec.mode == "light")
            if spec.font_family:
                self.family.setCurrentFont(QFont(spec.font_family))
            self.size.setValue(spec.font_px)
            self._mark_accent()
        finally:
            self._syncing = False
        self._saved = spec
        self.status.setText(f"reverted to config ({pal.mode}, {pal.accent}, "
                            f"{pal.font_px}px)")

    def closeEvent(self, e):
        if self._dirty():            # previewed but never saved: restore disk
            self.revert()
        super().closeEvent(e)

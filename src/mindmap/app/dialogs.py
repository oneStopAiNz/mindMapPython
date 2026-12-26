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

import math
from pathlib import Path

from PySide6.QtCore import Qt, QRect, QSignalBlocker
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QColorDialog, QCheckBox, QDialog, QDialogButtonBox, QGridLayout, QLabel,
    QLineEdit, QPlainTextEdit, QPushButton, QSlider, QVBoxLayout, QWidget,
)

from mindmap.entities import (TEXT_OFFSET_LIMIT, TEXT_ROT_LIMIT, TEXT_SIZE_DEFAULT,
                              TEXT_SIZE_MAX, TEXT_SIZE_MIN,
                              compose_text_offset, compose_text_rotation,
                              compose_text_size)
from mindmap.images import normalize_tags
from mindmap.io.scene_json import COLOR_KINDS, as_rgb01
from mindmap.app import theme

# Theming (2026-12-26): the sliding panels and every dialog are styled by the
# ONE application-wide stylesheet (app/theme.py + theme_qss.py) via object
# names — PANEL_BG/BTN_QSS per-widget strings are retired. Only the live
# colour SWATCH keeps an own-widget sheet: its fill tracks the chosen scene
# colour, not the theme (app/theme.swatch_qss).


class AddTopicDialog(QDialog):
    """Field order matches web inputValuesApplied: [title, color, addLight, intensity]."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("addTopicDialog")
        self.setWindowTitle("Add Topic")
        self.chosen_color = QColor("#FFFFFF")
        lay = QGridLayout(self)
        self.title = QPlainTextEdit("Enter a title for your topic")
        self.title.setFixedHeight(74)
        lay.addWidget(QLabel("Title:"), 0, 0)
        lay.addWidget(self.title, 0, 1)
        self.color_btn = QPushButton()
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
        self.color_btn.setStyleSheet(theme.swatch_qss(self.chosen_color.name()))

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


class AssetImportDialog(QDialog):
    """Per-file 'you just dropped a GLB' prompt (Phase 13).

    Mirrors AddTopicDialog's fields so an asset inherits the same text + light
    model as a topic: attach a point light?, add a text label (+ the text), and
    a brightness control for how the Box tint lands on the model. Returns a dict
    the viewport feeds to annotate_asset()."""

    def __init__(self, parent=None, name: str = ""):
        super().__init__(parent)
        self.setObjectName("assetImportDialog")
        self.setWindowTitle(f"Import asset{name and ': ' + name or ''}")
        lay = QGridLayout(self)
        self.add_light = QCheckBox()
        self.add_light.setChecked(True)
        lay.addWidget(QLabel("Add a Light?"), 0, 0)
        lay.addWidget(self.add_light, 0, 1)
        self.add_text = QCheckBox()
        self.text = QPlainTextEdit()
        self.text.setFixedHeight(64)
        self.text.setPlaceholderText("Label shown above the model")
        self.text.setEnabled(False)
        self.add_text.toggled.connect(self.text.setEnabled)
        lay.addWidget(QLabel("Add Text?"), 1, 0)
        lay.addWidget(self.add_text, 1, 1)
        lay.addWidget(QLabel("Text:"), 2, 0)
        lay.addWidget(self.text, 2, 1)
        self.brightness = QSlider(Qt.Horizontal)
        self.brightness.setRange(50, 250)          # 0.5x .. 2.5x
        self.brightness.setValue(100)
        self.brightness_label = QLabel("1.00")
        self.brightness.valueChanged.connect(
            lambda v: self.brightness_label.setText(f"{v / 100.0:.2f}"))
        row = QHBoxLayout_row(self.brightness, self.brightness_label)
        lay.addWidget(QLabel("Brightness"), 3, 0)
        lay.addLayout(row, 3, 1)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb, 4, 0, 1, 2)

    def values(self) -> dict:
        return {
            "has_light": self.add_light.isChecked(),
            "message": self.text.toPlainText() if self.add_text.isChecked() else "",
            "brightness": self.brightness.value() / 100.0,
        }


class ColorPanel(QWidget):
    """Sliding left panel: Light / Text / Box rows + Apply/Cancel (spec §3.5).

    The three rows are INDEPENDENT colours, mirroring the web's
    handleColor(hex, which): each swatch opens the picker on its own current
    colour, fires on_change(kind, color) for the live material preview, and
    Apply hands the whole {light, text, box} dict over (spec §3.5: Apply writes
    lightHexColorOverride / textHexColorOverride / boxHexColorOverride).

    In ASSET mode (``set_mode("asset")``, GLB + splat selections) the Box row
    is hidden entirely — assets have no box; their tone lives in the separate
    Tone popup (``b``, app/tone_popup.py).
    """

    KINDS = COLOR_KINDS          # ("light", "text", "box")

    def __init__(self, on_apply, on_cancel, on_change=None, parent=None):
        super().__init__(parent, Qt.Widget)
        self.setObjectName("colorPanel")      # themed by the app-wide sheet
        self.on_apply, self.on_cancel, self.on_change = on_apply, on_cancel, on_change
        self.colors = {kind: QColor("#ff0000") for kind in self.KINDS}
        self.swatches = {}
        self.asset_mode = False
        lay = QVBoxLayout(self)
        self._box_pair = ()
        for kind in self.KINDS:
            lbl = QLabel(kind.capitalize())
            lay.addWidget(lbl)
            btn = QPushButton()
            btn.clicked.connect(lambda _=False, kk=kind: self._pick(kk))
            self.swatches[kind] = btn
            lay.addWidget(btn)
            self._paint_swatch(kind)
            if kind == "box":
                self._box_pair = (lbl, btn)   # hidden for assets (set_mode)
        self.set_mode("color")
        row = QHBoxLayout_row(QPushButton("Apply"), QPushButton("Cancel"))
        for name, btn in (("apply", row.itemAt(0).widget()),
                          ("cancel", row.itemAt(1).widget())):
            btn.setObjectName(name)          # stable hook for tests/QSS
        row.itemAt(0).widget().clicked.connect(lambda: self.on_apply(self.snapshot()))
        row.itemAt(1).widget().clicked.connect(self.on_cancel)
        lay.addLayout(row)

    # ------------------------------------------------------------------ state
    def _paint_swatch(self, kind):
        self.swatches[kind].setStyleSheet(theme.swatch_qss(self.colors[kind].name()))

    def set_colors(self, colors: dict):
        """Load {kind: colour} — rgb01 triples (scene model), '#rrggbb' or
        QColor all work; missing rows keep whatever they hold."""
        for kind in self.KINDS:
            c = colors.get(kind)
            if c is not None:
                self.colors[kind] = QColor.fromRgbF(*as_rgb01(c))
                self._paint_swatch(kind)

    def set_mode(self, mode):
        """'color' = topic popup (Box swatch shown). 'asset' = GLB/splat
        popup: the Box row is hidden (assets have no box; tone lives in the
        Tone popup)."""
        self.asset_mode = mode == "asset"
        for w in self._box_pair:
            w.setVisible(not self.asset_mode)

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
    """Sliding text popup (spec §3.4) for editing a label's text + transform.

    Two-layer model (topics AND assets share it via ``SceneEntity``):
      * ``_base`` — the BAKED ABSOLUTE transform read from the entity on open.
      * the sliders — a per-drag DELTA starting at neutral (100 % / 0 / 0).
    Each slider value shows the RESULTING absolute (base ∘ delta), and ``on_change``
    previews it live. **Apply** folds the delta into the absolute (size multiplies,
    offset / rotation add), persists it, and resets the sliders to neutral — so you
    can keep adding past the single-sweep caps (e.g. font > 300 %). ``state()``
    always reports the effective absolute that the window writes to the entity.

    Callbacks: ``on_commit(text, state)`` (Ctrl+Enter), ``on_change(state)`` (live
    preview while scrubbing), ``on_apply(state)`` (bake button), ``on_commit(None)``
    (Esc — close without applying)."""

    def __init__(self, on_commit, on_change=None, on_apply=None, parent=None):
        super().__init__(parent, Qt.Widget)
        self.setObjectName("textPanel")       # themed by the app-wide sheet
        self.on_commit = on_commit
        self.on_change = on_change
        self.on_apply = on_apply
        self._loading = False                 # suppress preview while (re)loading
        self._base = {"size": TEXT_SIZE_DEFAULT, "offset": [0.0, 0.0, 0.0],
                      "rotation": [0.0, 0.0, 0.0]}
        lay = QVBoxLayout(self)
        self.edit = QPlainTextEdit()
        self.edit.setPlaceholderText("Enter text — Ctrl+Enter to commit")
        f = self.edit.font()
        f.setPixelSize(theme.current().px(24))   # big label editor, scales with ui.font_px
        self.edit.setFont(f)
        self.edit.keyPressEvent = self._key
        lay.addWidget(self.edit)
        # ---- transform deltas (scene-shared: topics + assets) ------------------
        # one grid row per control: [heading | slider | absolute readout].
        self._labels = {}
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(4)
        self.font = self._add_slider(grid, 0, "font_size", "Font size",
                                     int(TEXT_SIZE_MIN * 100), int(TEXT_SIZE_MAX * 100),
                                     100, step=5, page=25)
        r = int(TEXT_OFFSET_LIMIT)
        self.off_x = self._add_slider(grid, 1, "text_offset_x", "Offset X", -r, r, 0)
        self.off_y = self._add_slider(grid, 2, "text_offset_y", "Offset Y", -r, r, 0)
        self.off_z = self._add_slider(grid, 3, "text_offset_z", "Offset Z", -r, r, 0)
        d = int(TEXT_ROT_LIMIT)
        self.rot_x = self._add_slider(grid, 4, "text_rotation_x", "Rotate X", -d, d, 0)
        self.rot_y = self._add_slider(grid, 5, "text_rotation_y", "Rotate Y", -d, d, 0)
        self.rot_z = self._add_slider(grid, 6, "text_rotation_z", "Rotate Z", -d, d, 0)
        grid.setColumnStretch(1, 1)
        lay.addLayout(grid)
        # ---- bake button + hint ------------------------------------------------
        row = QHBoxLayout_row(QPushButton("Apply"), QLabel("Ctrl+Enter = commit"))
        self.apply_btn = row.itemAt(0).widget()
        self.apply_btn.setObjectName("apply_text")
        self.apply_btn.clicked.connect(self.apply)
        lay.addLayout(row)
        lay.addWidget(QLabel("Apply bakes the sliders into the label · Esc = close"))
        self._refresh_labels()

    def _add_slider(self, grid, row, name, heading, vmin, vmax, vdef, step=1, page=10):
        """One grid row: heading + slider + value readout; drags preview live."""
        grid.addWidget(QLabel(heading), row, 0)
        s = QSlider(Qt.Horizontal)
        s.setObjectName(name)                 # stable hook for tests/QSS
        s.setRange(vmin, vmax)
        s.setSingleStep(step)
        s.setPageStep(page)
        s.setValue(vdef)
        lab = QLabel("")
        lab.setMinimumWidth(46)
        self._labels[name] = (s, lab)
        s.valueChanged.connect(lambda _v=0, _n=name: self._on_slider())
        grid.addWidget(s, row, 1)
        grid.addWidget(lab, row, 2)
        return s

    def _on_slider(self):
        self._refresh_labels()
        if not self._loading and self.on_change is not None:
            self.on_change(self.state())      # live viewport preview (no rebuild)

    # ------------------------------------------------------------------ state
    def state(self) -> dict:
        """Effective ABSOLUTE transform = base baked value with the slider deltas
        folded in — exactly what gets stored on the entity and saved to JSON."""
        size = compose_text_size(self._base["size"], self.font.value() / 100.0)
        off = compose_text_offset(self._base["offset"],
                                  [self.off_x.value(), self.off_y.value(), self.off_z.value()])
        rot = compose_text_rotation(self._base["rotation"],
                                    [math.radians(self.rot_x.value()),
                                     math.radians(self.rot_y.value()),
                                     math.radians(self.rot_z.value())])
        return {"text_size": size, "text_offset": list(off), "text_rotation": list(rot)}

    def _refresh_labels(self):
        """Show the resulting absolute next to each slider (so 'Apply' bakes to it)."""
        st = self.state()
        self._labels["font_size"][1].setText(f"{round(st['text_size'] * 100)}%")
        for nm, v in zip(("text_offset_x", "text_offset_y", "text_offset_z"), st["text_offset"]):
            self._labels[nm][1].setText(str(round(v)))
        for nm, v in zip(("text_rotation_x", "text_rotation_y", "text_rotation_z"), st["text_rotation"]):
            self._labels[nm][1].setText(f"{round(math.degrees(v))}\u00b0")

    def apply(self):
        """Fold the current deltas into the baked absolute, persist, reset sliders."""
        st = self.state()
        if self.on_apply is not None:
            self.on_apply(st)
        self._base = {"size": st["text_size"], "offset": st["text_offset"],
                      "rotation": st["text_rotation"]}
        self._neutralise()

    def _neutralise(self):
        """Return every slider to its no-op position (size 100 %, others 0)."""
        neutral = {self.font: 100, self.off_x: 0, self.off_y: 0, self.off_z: 0,
                   self.rot_x: 0, self.rot_y: 0, self.rot_z: 0}
        for s, v in neutral.items():
            with QSignalBlocker(s):
                s.setValue(v)
        self._refresh_labels()

    def _key(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter) and e.modifiers() & Qt.ControlModifier:
            self.on_commit(self.edit.toPlainText(), self.state())
            return
        if e.key() == Qt.Key_Escape:  # original has no Esc; documented dev affordance
            self.on_commit(None)
            return
        QPlainTextEdit.keyPressEvent(self.edit, e)

    # ------------------------------------------------------------------ helpers
    def font_factor(self) -> float:
        """Current size slider as a delta factor (50..300 % -> 0.5..3.0)."""
        return self.font.value() / 100.0

    def baked(self) -> dict:
        """The current baked absolute (what is stored / was last applied)."""
        return {"size": self._base["size"], "offset": list(self._base["offset"]),
                "rotation": list(self._base["rotation"])}

    def set_deltas(self, size_pct=100, offset=(0, 0, 0), rotation_deg=(0, 0, 0)):
        """Position every delta slider (signals blocked). Test/automation hook."""
        pairs = [(self.font, int(size_pct))] + \
                [(self.off_x, int(offset[0])), (self.off_y, int(offset[1])),
                 (self.off_z, int(offset[2])), (self.rot_x, int(rotation_deg[0])),
                 (self.rot_y, int(rotation_deg[1])), (self.rot_z, int(rotation_deg[2]))]
        self._loading = True
        try:
            for s, v in pairs:
                with QSignalBlocker(s):
                    s.setValue(max(s.minimum(), min(s.maximum(), v)))
        finally:
            self._loading = False
        self._refresh_labels()
        if self.on_change is not None:            # scrubbing = live preview
            self.on_change(self.state())

    def begin(self, value: str = "", text_size: float = TEXT_SIZE_DEFAULT,
              text_offset=(0.0, 0.0, 0.0), text_rotation=(0.0, 0.0, 0.0)):
        # The popup EDITS the label: the stored absolute becomes the base and the
        # sliders open at neutral (a 0 % / 0 / 0 delta), so scrubbing shows the
        # change relative to what is already baked in. Nothing is written yet —
        # no preview fires while loading.
        self._loading = True
        try:
            self._base = {"size": float(text_size),
                          "offset": [float(v) for v in (text_offset or (0.0, 0.0, 0.0))][:3],
                          "rotation": [float(v) for v in (text_rotation or (0.0, 0.0, 0.0))][:3]}
            self.edit.setPlainText(value or "")
            self._neutralise()
        finally:
            self._loading = False
        self.edit.setFocus()
        cur = self.edit.textCursor()
        cur.movePosition(cur.MoveOperation.End)
        self.edit.setTextCursor(cur)


class AttachImagesDialog(QDialog):
    """Tag picker shown while attaching picture files to a topic/asset (`i`).

    One row per chosen file with its own tag line, plus a shared "Tags for
    all" line merged into every row (dedup, comma/semicolon separated). The
    returned mapping keys on the source path strings — the image store then
    copies each file into assets/images/ and records the tags in its
    <uid>.json sidecar (mindmap/images.py)."""

    def __init__(self, parent=None, files=(), known_tags=()):
        super().__init__(parent)
        self.setObjectName("attachImagesDialog")
        self.setWindowTitle(f"Attach {len(files)} image(s) — add tags")
        lay = QGridLayout(self)
        self.common = QLineEdit()
        self.common.setPlaceholderText("tags for all — e.g. reference, character")
        lay.addWidget(QLabel("Tags for all:"), 0, 0)
        lay.addWidget(self.common, 0, 1)
        self.rows = []
        for i, f in enumerate(files, start=1):
            name = QLabel(Path(str(f)).name)
            name.setToolTip(str(f))
            edit = QLineEdit()
            edit.setPlaceholderText("extra tags for this file")
            lay.addWidget(name, i, 0)
            lay.addWidget(edit, i, 1)
            self.rows.append((str(f), edit))
        r = len(files) + 1
        if known_tags:
            hint = QLabel("Library tags: " + ", ".join(list(known_tags)[:14])
                          + ("…" if len(known_tags) > 14 else ""))
            hint.setObjectName("formHint")    # muted colour from the theme sheet
            hint.setWordWrap(True)
            lay.addWidget(hint, r, 0, 1, 2)
            r += 1
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        lay.addWidget(bb, r, 0, 1, 2)

    def file_tags(self) -> dict:
        """{source path: normalised tag list} — common tags + the row's own."""
        base = normalize_tags(self.common.text())
        out = {}
        for path, edit in self.rows:
            out[path] = normalize_tags(base + normalize_tags(edit.text()))
        return out

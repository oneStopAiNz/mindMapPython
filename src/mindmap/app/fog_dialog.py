"""Camera ▸ Fog Settings… — live shaping of the depth fog (2026-12-26).

Modeless sibling of the clipping dialog: every control writes a viewport fog
attribute (app/viewport_view.set_fog_attr), paint fans the values out to the
fog uniforms in render/fog.py, so ALL fog programs (topics, text, links,
ground, GLB, splats) retint/reshape while you drag — no shader rebuild.

Exposed attributes (the scene.json camera_view.fog record):
    color          blend target, was black-only (Vec3 uniform now)
    density        exp2 core (0 = no fog); slider 0..0.02 in 1e-5 steps
    falloff        exponent on (density * distance): 2 = FogExp2 exactly,
                   < 2 softens in early, > 2 keeps objects clear then walls out
    opacity        strength cap of the blend factor (fog never fully covers)
    min_distance   world depth under which fog is fully clear
    max_distance   world depth where fog saturates; 0 = open (no cap)

Like the clip planes these are render settings — never an undo step — but
they persist with the scene via `camera_view`, and Reset restores the spec
defaults (black, density 0.002, falloff 2, opacity 1, window 0..open).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QCheckBox, QColorDialog, QDialog,
                               QDialogButtonBox, QGridLayout, QLabel,
                               QPushButton, QSlider)

from mindmap.render.fog import FOG_DEFAULTS

DENSITY_SCALE = 1e5                   # slider int = density * 1e5
DENSITY_LO, DENSITY_HI = 0, 2000      # 0 .. 0.02
FALLOFF_SCALE = 10.0                  # slider int = exponent * 10
FALLOFF_LO, FALLOFF_HI = 5, 80        # 0.5 .. 8.0
OPACITY_SCALE = 100.0                 # slider int = percent
MIN_LO, MIN_HI = 0, 5000              # world units, whole
MAX_LO, MAX_HI = 0, 20000             # 0 = no cap (open far end)


class FogDialog(QDialog):
    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.setObjectName("fogDialog")     # themed by the app-wide sheet
        self.viewport = viewport
        self.setWindowTitle("Fog settings")
        self.setModal(False)
        self._applying = False
        self._color = [float(c) for c in FOG_DEFAULTS["color"]]
        lay = QGridLayout(self)
        self.enabled = QCheckBox("Fog enabled")
        self.enabled.stateChanged.connect(lambda _s: self._apply())
        lay.addWidget(self.enabled, 0, 0, 1, 3)
        self.color_btn = QPushButton("Fog color")
        self.color_btn.clicked.connect(self._pick_color)
        lay.addWidget(self.color_btn, 1, 0)
        self.color_label = QLabel()
        self.color_label.setMinimumWidth(56)
        lay.addWidget(self.color_label, 1, 1, 1, 2)

        def slider(row: int, label: str, lo: int, hi: int, page: int):
            sl = QSlider(Qt.Horizontal)
            sl.setObjectName(f"fog_{label.split()[0].lower()}")
            sl.setRange(lo, hi)
            sl.setPageStep(page)
            sl.valueChanged.connect(lambda _v: self._apply())
            lab = QLabel()
            lab.setMinimumWidth(56)
            lay.addWidget(QLabel(label), row, 0)
            lay.addWidget(sl, row, 1)
            lay.addWidget(lab, row, 2)
            return sl, lab

        self.density, self.density_label = slider(
            2, "Density", DENSITY_LO, DENSITY_HI, 100)
        self.falloff, self.falloff_label = slider(
            3, "Falloff (exponent)", FALLOFF_LO, FALLOFF_HI, 5)
        self.opacity, self.opacity_label = slider(
            4, "Opacity", 0, int(OPACITY_SCALE), 10)
        self.min_d, self.min_label = slider(5, "Min distance", MIN_LO, MIN_HI, 100)
        self.max_d, self.max_label = slider(6, "Max distance", MAX_LO, MAX_HI, 500)
        hint = QLabel("Fog darkens/fades distant geometry toward its colour.\n"
                      "Falloff 2 = the classic exp2 curve; opacity caps the blend;\n"
                      "the distance window (min / max, 0 = open) shapes where it acts.\n"
                      "All settings save with the scene.")
        hint.setObjectName("formHint")        # muted colour from the theme sheet
        lay.addWidget(hint, 7, 0, 1, 3)
        bb = QDialogButtonBox(QDialogButtonBox.Reset | QDialogButtonBox.Close)
        bb.button(QDialogButtonBox.Reset).clicked.connect(self.reset)
        bb.rejected.connect(self.reject)      # Close just hides (modeless)
        lay.addWidget(bb, 8, 0, 1, 3)
        self.sync()

    # ------------------------------------------------------------------ state
    def sync(self):
        """Load the controls from the viewport's live fog state (signals
        blocked, so a reopen never re-writes what it merely read). Skipped
        while _apply is running: set_fog's menu-sync hook can re-enter here."""
        if self._applying:
            return
        s = self.viewport.fog_settings()
        self._color = [float(c) for c in s["color"]]
        with QSignalBlocker(self.enabled):
            self.enabled.setChecked(bool(s["enabled"]))
        for sl, val in ((self.density, int(round(s["density"] * DENSITY_SCALE))),
                        (self.falloff, int(round(s["falloff"] * FALLOFF_SCALE))),
                        (self.opacity, int(round(s["opacity"] * OPACITY_SCALE))),
                        (self.min_d, int(round(s["min_distance"]))),
                        (self.max_d, int(round(s["max_distance"])))):
            with QSignalBlocker(sl):
                sl.setValue(val)
        self._refresh_labels()

    def reset(self):
        """Back to the spec defaults (the pre-feature look): black fog,
        density 0.002, falloff 2, opacity 1, open distance window."""
        self._applying = True
        try:
            self.enabled.setChecked(True)
            self._color = [float(c) for c in FOG_DEFAULTS["color"]]
            self.density.setValue(int(round(FOG_DEFAULTS["density"] * DENSITY_SCALE)))
            self.falloff.setValue(int(round(FOG_DEFAULTS["falloff"] * FALLOFF_SCALE)))
            self.opacity.setValue(int(round(FOG_DEFAULTS["opacity"] * OPACITY_SCALE)))
            self.min_d.setValue(int(FOG_DEFAULTS["min_distance"]))
            self.max_d.setValue(int(FOG_DEFAULTS["max_distance"]))
        finally:
            self._applying = False
        self._apply()

    # ------------------------------------------------------------------ apply
    def _pick_color(self):
        col = QColorDialog.getColor(
            QColor(*[int(round(c * 255)) for c in self._color]), self,
            "Fog color")
        if not col.isValid():
            return
        self._color = (col.redF(), col.greenF(), col.blueF())
        self._apply()

    def _apply(self):
        if self._applying:
            return
        self._applying = True         # the fog hook may re-enter via _sync_camera_ui
        try:
            vp = self.viewport
            vp.set_fog_attr("fog_color", self._color)
            vp.set_fog_attr("fog_density", self.density.value() / DENSITY_SCALE)
            vp.set_fog_attr("fog_falloff", self.falloff.value() / FALLOFF_SCALE)
            vp.set_fog_attr("fog_opacity", self.opacity.value() / OPACITY_SCALE)
            vp.set_fog_attr("fog_min_distance", float(self.min_d.value()))
            vp.set_fog_attr("fog_max_distance", float(self.max_d.value()))
            vp.set_fog(self.enabled.isChecked())
            self._refresh_labels()
            s = vp.fog_settings()
            vp.on_status(f"fog: {'on' if s['enabled'] else 'off'}"
                         f" · #{''.join(f'{int(round(c * 255 + 0.5)):02x}' for c in s['color'])}"
                         f" · density {s['density']:g} · falloff {s['falloff']:g}"
                         f" · opacity {s['opacity']:g}"
                         f" · window {s['min_distance']:g}..{s['max_distance']:g}")
        finally:
            self._applying = False

    def _refresh_labels(self):
        hexc = "#" + "".join(f"{int(round(c * 255 + 0.5)):02x}" for c in self._color)
        self.color_label.setText(hexc)
        self.color_btn.setStyleSheet(
            f"background-color: {hexc}; color: "
            f"{'#000000' if sum(self._color) > 1.5 else '#ffffff'};")
        self.density_label.setText(f"{self.density.value() / DENSITY_SCALE:g}")
        self.falloff_label.setText(f"{self.falloff.value() / FALLOFF_SCALE:g}")
        self.opacity_label.setText(f"{self.opacity.value()}%")
        self.min_label.setText(f"{self.min_d.value():g}")
        self.max_label.setText("open" if not self.max_d.value()
                               else f"{self.max_d.value():g}")

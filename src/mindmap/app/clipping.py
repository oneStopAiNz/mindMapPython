"""Edit ▸ Camera Clipping Planes… — the render camera's frustum clip dialogs.

Modeless dialog with a near- and a far-plane slider. Every slider tick feeds
Viewport.set_clipping(), so the viewport re-clips LIVE while dragging — and
because the dialog never blocks, the camera can be orbited/dollied in between
to inspect the effect from any pose. Reset restores the CAMERA spec defaults.

Ranges: near 0.1..100.0 (0.1 steps), far 100..10000 world units — near's band
always ends below far's, so the frustum stays sane at every slider combination
(the camera-side clamps in render/camera.py are only the backstop).

Render setting, like Black Fog (§9): never an undo step, not stored in
scene.json; each launch starts from the spec defaults (1.0 / 1000.0).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QGridLayout, QLabel,
                               QSlider)

from mindmap.spec_constants import CAMERA

NEAR_SCALE = 10.0                     # slider int = world units * NEAR_SCALE
NEAR_LO, NEAR_HI = 1, 1000            # 0.1 .. 100.0
FAR_LO, FAR_HI = 100, 10000           # whole world units


class ClippingDialog(QDialog):
    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.setObjectName("clippingDialog")   # themed by the app-wide sheet
        self.viewport = viewport
        self.setWindowTitle("Camera clipping planes")
        self.setModal(False)
        self._applying = False
        lay = QGridLayout(self)
        self.near = QSlider(Qt.Horizontal)
        self.near.setObjectName("clip_near")
        self.near.setRange(NEAR_LO, NEAR_HI)
        self.near.valueChanged.connect(lambda _v: self._apply())
        self.far = QSlider(Qt.Horizontal)
        self.far.setObjectName("clip_far")
        self.far.setRange(FAR_LO, FAR_HI)
        self.far.setPageStep(100)
        self.far.valueChanged.connect(lambda _v: self._apply())
        self.near_label = QLabel()
        self.far_label = QLabel()
        for lab in (self.near_label, self.far_label):
            lab.setMinimumWidth(56)
        lay.addWidget(QLabel("Near plane"), 0, 0)
        lay.addWidget(self.near, 0, 1)
        lay.addWidget(self.near_label, 0, 2)
        lay.addWidget(QLabel("Far plane"), 1, 0)
        lay.addWidget(self.far, 1, 1)
        lay.addWidget(self.far_label, 1, 2)
        hint = QLabel("The viewport re-clips live while you drag; orbit or dolly\n"
                      "in the meantime to inspect the frustum from any pose.")
        hint.setObjectName("formHint")        # muted colour from the theme sheet
        lay.addWidget(hint, 2, 0, 1, 3)
        bb = QDialogButtonBox(QDialogButtonBox.Reset | QDialogButtonBox.Close)
        bb.button(QDialogButtonBox.Reset).clicked.connect(self.reset)
        bb.rejected.connect(self.reject)        # Close just hides (modeless)
        lay.addWidget(bb, 3, 0, 1, 3)
        self.sync()

    # ------------------------------------------------------------------ state
    def sync(self):
        """Load the sliders from the camera's current planes (signals blocked,
        so a reopen never re-writes what it merely read)."""
        with QSignalBlocker(self.near), QSignalBlocker(self.far):
            self.near.setValue(int(round(self.viewport.camera.near * NEAR_SCALE)))
            self.far.setValue(int(round(self.viewport.camera.far)))
        self._refresh_labels(self.viewport.camera.near, self.viewport.camera.far)

    def reset(self):
        """Back to the CAMERA spec defaults (1.0 / 1000.0)."""
        self._applying = True
        try:
            self.near.setValue(int(round(CAMERA.near * NEAR_SCALE)))
            self.far.setValue(int(CAMERA.far))
        finally:
            self._applying = False
        self._apply()

    # ------------------------------------------------------------------ apply
    def _apply(self):
        if self._applying:
            return
        eff = self.viewport.set_clipping(self.near.value() / NEAR_SCALE,
                                         float(self.far.value()))
        self._refresh_labels(*eff)
        self.viewport.on_status(f"clipping: near {eff[0]:g} · far {eff[1]:g}")

    def _refresh_labels(self, near: float, far: float):
        self.near_label.setText(f"{near:g}")
        self.far_label.setText(f"{far:g}")

"""Camera ▸ Camera Clipping Planes… — the render camera's frustum dialogs.

Modeless dialog with a near-, a far-plane and a focal-length slider. Every
slider tick feeds Viewport.set_clipping()/set_focal_length(), so the viewport
re-clips LIVE while dragging — and because the dialog never blocks, the camera
can be orbited/dollied in between to inspect the effect from any pose. Reset
restores the CAMERA spec defaults.

Ranges: near 0.1..100.0 (0.1 steps), far 100..10000 world units — near's band
always ends below far's, so the frustum stays sane at every slider combination
(the camera-side clamps in render/camera.py are only the backstop). Focal
length: 8..140 mm on the 24 mm-tall virtual sensor (render/camera.py's
conversions), ≈ 9.8°..112.6° vertical FOV; the spec default (60°) lands at
20.8 mm.

Render settings, like the fog knobs (§9): never an undo step — but since
2026-12-26 they are PERSISTED with the scene: save_state() writes them into
scene.json's additive `camera_view` record and a load restores them (scenes
without the key start from the spec defaults 1.0 / 1000.0 / 60°).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QGridLayout, QLabel,
                               QSlider)

from mindmap.render.camera import focal_mm_from_fov, fov_from_focal_mm
from mindmap.spec_constants import CAMERA

NEAR_SCALE = 10.0                     # slider int = world units * NEAR_SCALE
NEAR_LO, NEAR_HI = 1, 1000            # 0.1 .. 100.0
FAR_LO, FAR_HI = 100, 10000           # whole world units
FOCAL_SCALE = 10.0                    # slider int = focal mm * FOCAL_SCALE
FOCAL_LO_MM, FOCAL_HI_MM = 8.0, 140.0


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
        self.focal = QSlider(Qt.Horizontal)
        self.focal.setObjectName("clip_focal")
        self.focal.setRange(int(FOCAL_LO_MM * FOCAL_SCALE),
                            int(FOCAL_HI_MM * FOCAL_SCALE))
        self.focal.valueChanged.connect(lambda _v: self._apply())
        self.near_label = QLabel()
        self.far_label = QLabel()
        self.focal_label = QLabel()
        for lab in (self.near_label, self.far_label, self.focal_label):
            lab.setMinimumWidth(56)
        lay.addWidget(QLabel("Near plane"), 0, 0)
        lay.addWidget(self.near, 0, 1)
        lay.addWidget(self.near_label, 0, 2)
        lay.addWidget(QLabel("Far plane"), 1, 0)
        lay.addWidget(self.far, 1, 1)
        lay.addWidget(self.far_label, 1, 2)
        lay.addWidget(QLabel("Focal length"), 2, 0)
        lay.addWidget(self.focal, 2, 1)
        lay.addWidget(self.focal_label, 2, 2)
        hint = QLabel("The viewport re-clips live while you drag; orbit or dolly\n"
                      "in the meantime to inspect the frustum from any pose.\n"
                      "Planes and focal length save with the scene (scene.json).")
        hint.setObjectName("formHint")        # muted colour from the theme sheet
        lay.addWidget(hint, 3, 0, 1, 3)
        bb = QDialogButtonBox(QDialogButtonBox.Reset | QDialogButtonBox.Close)
        bb.button(QDialogButtonBox.Reset).clicked.connect(self.reset)
        bb.rejected.connect(self.reject)        # Close just hides (modeless)
        lay.addWidget(bb, 4, 0, 1, 3)
        self.sync()

    # ------------------------------------------------------------------ state
    def sync(self):
        """Load the sliders from the camera's current planes + focal length
        (signals blocked, so a reopen never re-writes what it merely read)."""
        with QSignalBlocker(self.near), QSignalBlocker(self.far), \
                QSignalBlocker(self.focal):
            self.near.setValue(int(round(self.viewport.camera.near * NEAR_SCALE)))
            self.far.setValue(int(round(self.viewport.camera.far)))
            self.focal.setValue(int(round(focal_mm_from_fov(
                getattr(self.viewport.camera, "fov", CAMERA.fov)) * FOCAL_SCALE)))
        self._refresh_labels(self.viewport.camera.near, self.viewport.camera.far,
                             getattr(self.viewport.camera, "fov", CAMERA.fov))

    def reset(self):
        """Back to the CAMERA spec defaults (near 1.0 · far 1000.0 · fov 60°).
        The focal slider quantises to 0.1 mm, so the exact spec fov is pushed
        to the camera directly after the slider-derived apply."""
        self._applying = True
        try:
            self.near.setValue(int(round(CAMERA.near * NEAR_SCALE)))
            self.far.setValue(int(CAMERA.far))
            self.focal.setValue(int(round(focal_mm_from_fov(CAMERA.fov)
                                          * FOCAL_SCALE)))
        finally:
            self._applying = False
        self._apply()
        fov = self.viewport.set_fov(CAMERA.fov)
        self._refresh_labels(self.viewport.camera.near, self.viewport.camera.far,
                             fov)

    # ------------------------------------------------------------------ apply
    def _apply(self):
        if self._applying:
            return
        eff = self.viewport.set_clipping(self.near.value() / NEAR_SCALE,
                                         float(self.far.value()))
        fov, _mm = self.viewport.set_focal_length(self.focal.value() / FOCAL_SCALE)
        self._refresh_labels(*eff, fov)
        self.viewport.on_status(f"clipping: near {eff[0]:g} · far {eff[1]:g}"
                                f" · focal {fov:g}°")

    def _refresh_labels(self, near: float, far: float, fov: float | None = None):
        self.near_label.setText(f"{near:g}")
        self.far_label.setText(f"{far:g}")
        if fov is not None:
            mm = fov_from_focal_mm(fov)
            self.focal_label.setText(f"{mm:.1f} mm · {fov:g}°")

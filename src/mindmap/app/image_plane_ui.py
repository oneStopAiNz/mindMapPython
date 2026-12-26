"""imagePlane UI glue — File ▸ Load Image Plane… + the opacity manager.

The entity itself (record, paint pass, persistence) lives in
app/image_plane.py; this module owns the two Qt entry points:

  * ``act_load_image_plane`` — pick a PNG (typically an F9 snapshot edited
    with an image model). The pixels become the camera-locked backdrop; the
    record's outliner NAME is the PNG file name. When the PNG still carries
    the MindMapCamera tEXt chunk (un-edited snapshots do), the camera is
    WALKED to the exact capture pose first — so the plane frames identically
    to the snapshot replay.
  * ``act_image_plane`` — manager dialog (one per scene, v1): visibility
    checkbox, live opacity slider, Replace PNG, Remove. Edits write straight
    into the live record inside ONE undo scope (window._open_edit/_close_edit,
    the tone-popup gesture pattern); Cancel reverts uncommitted values, OK
    commits a single undo step, Del / Remove delete through the viewport.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (QCheckBox, QDialog, QFileDialog, QHBoxLayout,
                               QLabel, QPushButton, QSlider, QVBoxLayout)


class ImagePlaneDialog(QDialog):
    """Manager for the scene's single imagePlane record. Live edits mutate the
    dict directly — the window opened the undo scope and reverts on reject."""

    def __init__(self, window):
        super().__init__(window)
        self.setObjectName("imagePlaneDialog")   # themed by the app-wide sheet
        self.win = window
        self.vp = window.viewport
        self.remove_requested = False
        self.setWindowTitle("Image Plane")
        root = QVBoxLayout(self)
        self.head = QLabel()
        root.addWidget(self.head)
        self.file_lab = QLabel()
        self.file_lab.setWordWrap(True)
        self.file_lab.setTextInteractionFlags(Qt.TextSelectableByMouse)
        root.addWidget(self.file_lab)
        self.show_cb = QCheckBox("Show plane")
        self.show_cb.toggled.connect(self._on_visible)
        root.addWidget(self.show_cb)
        row = QHBoxLayout()
        row.addWidget(QLabel("Opacity"))
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setObjectName("planeOpacity")        # stable test/QSS hook
        self.slider.setRange(0, 100)
        self.slider.valueChanged.connect(self._on_opacity)
        self.val = QLabel("50%")
        row.addWidget(self.slider, 1)
        row.addWidget(self.val)
        root.addLayout(row)
        row2 = QHBoxLayout()
        for label, fn in (("Replace PNG…", self._replace),
                          ("Remove plane", self._remove),
                          ("Close", self.accept)):
            b = QPushButton(label)
            b.clicked.connect(fn)
            row2.addWidget(b)
        root.addLayout(row2)
        self._refresh()

    # ------------------------------------------------------------------ helpers
    def _rec(self):
        return getattr(self.vp, "image_plane", None)

    def _refresh(self):
        rec = self._rec()
        if rec is None:
            return
        self.head.setText(f"<b>{rec.get('name') or 'image plane'}</b>"
                          f"  ·  {rec.get('w', 0)}×{rec.get('h', 0)} px")
        self.file_lab.setText(f"file  {Path(self.vp.plane_source(rec))}")
        with QSignalBlocker(self.show_cb):
            self.show_cb.setChecked(bool(rec.get("visible", True)))
        with QSignalBlocker(self.slider):
            self.slider.setValue(round(float(rec.get("opacity", 0.5)) * 100))
        self.val.setText(f"{self.slider.value()}%")

    def _on_visible(self, on):
        rec = self._rec()
        if rec is not None:
            rec["visible"] = bool(on)
            self.vp.update()

    def _on_opacity(self, v):
        self.val.setText(f"{v}%")
        rec = self._rec()
        if rec is not None:
            rec["opacity"] = max(0.0, min(1.0, v / 100.0))
            self.vp.update()

    def _replace(self):
        self.win.act_load_image_plane()       # file dialog + new uid reload
        if self._rec() is None:
            self.reject()                     # the pick failed; nothing to manage
        else:
            self._refresh()

    def _remove(self):
        self.remove_requested = True
        self.accept()


class ImagePlaneUIMixin:
    """MainWindow mixin; needs self.viewport (ImagePlaneMixin + OverlayMixin +
    camera) plus set_status / _open_edit / _close_edit."""

    def act_load_image_plane(self, _checked: bool = False, path: str | None = None):
        """File menu: load a PNG as the scene's image plane (replacing any
        existing one — v1 keeps a single plane). `_checked` absorbs the
        QAction.triggered bool; `path` lets tests/dialogs pre-pick the file."""
        if not isinstance(path, str):
            last = (getattr(self, "_plane_dir", None)
                    or getattr(self.viewport, "scene_dir", "")
                    or str(Path.cwd()))
            path, _ = QFileDialog.getOpenFileName(
                self, "Load image plane", last,
                "Image plane PNG (*.png);;All images "
                "(*.png *.jpg *.jpeg *.bmp *.webp *.tif *.tiff)")
            if not path:
                return
        vp = self.viewport
        rec = vp.add_image_plane(path)
        if rec is None:
            return                                   # add_* reported the reason
        self._plane_dir = str(Path(path).parent)
        msg = (f"image plane '{rec['name']}' loaded — opacity "
               f"{round(float(rec['opacity']) * 100)}% (Edit ▸ Image Plane… "
               "tweaks; Del removes; pickable only in the outliner)")
        # An un-edited F9 snapshot carries MindMapCamera JSON: honour it so the
        # plane frames like the replay (walk = the same glide the video uses).
        meta = None
        try:
            from mindmap.app.snapshot import apply_meta, load_meta
            meta = load_meta(path)
        except Exception:
            meta = None
        if meta:
            from mindmap.app.snapshot import apply_meta
            warns = apply_meta(vp, meta, animate=True)
            if not vp.walk_to_pose(meta):
                apply_meta(vp, meta)               # no tween rig: snap as fallback
            msg += " · camera walked to the snapshot pose"
            if warns:
                msg += " (" + "; ".join(warns) + ")"
        vp._select_at(("plane", rec))               # the outliner row follows
        self.set_status(msg)

    def act_image_plane(self, _checked: bool = False):
        """Edit menu: manager dialog for the plane. With no plane loaded the
        sensible next step is loading one, so this action simply starts there."""
        vp = self.viewport
        if getattr(vp, "image_plane", None) is None:
            return self.act_load_image_plane()
        backup = dict(vp.image_plane)
        self._open_edit()
        dlg = ImagePlaneDialog(self)
        accepted = dlg.exec() == QDialog.Accepted
        if dlg.remove_requested:
            vp.delete_image_plane()
            self._close_edit(True)
            self.set_status("image plane removed")
            return
        rec = vp.image_plane
        if accepted:
            self._close_edit(True)
            if rec is not None:
                self.set_status(f"image plane '{rec.get('name')}' — opacity "
                                f"{round(float(rec.get('opacity', 0.5)) * 100)}%"
                                f" {'shown' if rec.get('visible', True) else 'hidden'}"
                                " (saved with the scene)")
        else:
            if rec is not None:                     # revert the live preview
                rec["opacity"] = backup.get("opacity", 0.5)
                rec["visible"] = backup.get("visible", True)
            self._close_edit(False)
            vp.update()
            self.set_status("image plane changes reverted")

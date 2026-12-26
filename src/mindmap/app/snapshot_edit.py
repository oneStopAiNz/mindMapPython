"""Snapshots ▸ Edit… — the popup that changes a snapshot's video-overlay fades.

F9 embeds ``fade_seconds`` (viewport → video frame 0) and ``fade_out_seconds``
(video → live viewport) into the PNG's MindMapCamera metadata, and a loaded
PNG's own values always win at playback (app/snapshot.py, §6.18). This dialog
edits those two values IN THE FILE: pick a snapshot PNG, set the two durations,
OK rewrites the metadata in place (``snapshot.embed_fades`` — the action side
lives on ``SnapshotMixin`` in app/snapshot.py), and the next F8 replay
dissolves accordingly. A fade-out of 0 cuts back instantly.

Tickling the "also use these as defaults" box stores the pair on the window
(``_snap_fade``), which ``SnapshotMixin.act_snapshot`` then embeds into every
future capture — the UI counterpart of the ``MINDMAP_SNAPSHOT_FADE`` env knob.
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QDialog, QDialogButtonBox,
                               QDoubleSpinBox, QFormLayout, QLabel)

FADE_LO, FADE_HI = 0.05, 120.0     # replay floor (video_overlay) + sane ceiling
FADE_OUT_LO = 0.0                  # 0 = instant cut back to the live scene
DEFAULT_FADE = 3.0                 # documented default for metadata-less edges


class SnapshotFadeDialog(QDialog):
    """Modal fade-in / fade-out editor for one snapshot PNG, prefilled with
    whatever the file currently embeds."""

    def __init__(self, path, meta: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Edit snapshot fades")
        form = QFormLayout(self)
        name = QLabel(Path(str(path)).name)
        name.setTextInteractionFlags(name.textInteractionFlags()
                                     | Qt.TextSelectableByMouse)
        form.addRow("Snapshot", name)
        self.fade_in = QDoubleSpinBox(self)
        self.fade_in.setObjectName("snap_fade_in")
        self.fade_in.setRange(FADE_LO, FADE_HI)
        self.fade_in.setSingleStep(0.25)
        self.fade_in.setDecimals(2)
        self.fade_in.setSuffix(" s")
        try:
            self.fade_in.setValue(float(meta.get("fade_seconds", DEFAULT_FADE)))
        except (TypeError, ValueError):
            self.fade_in.setValue(DEFAULT_FADE)
        self.fade_out = QDoubleSpinBox(self)
        self.fade_out.setObjectName("snap_fade_out")
        self.fade_out.setRange(FADE_OUT_LO, FADE_HI)
        self.fade_out.setSingleStep(0.25)
        self.fade_out.setDecimals(2)
        self.fade_out.setSuffix(" s")
        try:
            self.fade_out.setValue(float(meta.get(
                "fade_out_seconds", self.fade_in.value())))
        except (TypeError, ValueError):
            self.fade_out.setValue(self.fade_in.value())
        form.addRow("Fade-in (viewport → video)", self.fade_in)
        form.addRow("Fade-out (video → scene)", self.fade_out)
        self.remember = QCheckBox(
            "Also use these as the defaults for future F9 snapshots", self)
        form.addRow("", self.remember)
        hint = QLabel("Stored in the PNG's MindMapCamera metadata — the next\n"
                      "F8 replay honours these values. Fade-out 0 = instant cut.")
        hint.setObjectName("formHint")        # muted colour from the theme sheet
        form.addRow(hint)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
                              self)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        form.addRow(bb)

    def values(self) -> tuple[float, float, bool]:
        """(fade_in_seconds, fade_out_seconds, remember_as_default)."""
        return (float(self.fade_in.value()), float(self.fade_out.value()),
                bool(self.remember.isChecked()))

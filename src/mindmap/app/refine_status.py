"""Status-bar line for splat LOD refinement (plan phase 3, task 4).

A permanent, non-modal label: "refining N/M chunks" while bundle blocks are still
waiting for a finer level, empty otherwise. It polls the viewport's counts a few
times a second, so it never blocks painting and never replaces the transient
status messages (those use showMessage and time out).
"""

from __future__ import annotations

from PySide6.QtCore import QObject, QTimer
from PySide6.QtWidgets import QLabel

POLL_MS = 400


class RefineStatus(QObject):
    def __init__(self, window, viewport):
        super().__init__(window)
        self._viewport = viewport
        self._label = QLabel("")
        window.statusBar().addPermanentWidget(self._label)
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.tick)
        self._timer.start(POLL_MS)

    def text_for(self, status) -> str:
        if not status or not status[0]:
            return ""
        return f"refining {status[0]}/{status[1]} chunks"

    def tick(self):
        text = self.text_for(self._viewport.refine_status())
        if text != self._label.text():
            self._label.setText(text)

    def label(self) -> QLabel:
        return self._label

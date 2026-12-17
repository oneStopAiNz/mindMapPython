"""Status-bar line for splat LOD refinement (app/refine_status.py): headless Qt."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QMainWindow

from mindmap.app.refine_status import RefineStatus


class _FakeViewport:
    def __init__(self, status):
        self.status = status

    def refine_status(self):
        return self.status


def test_line_reads_refining_n_of_m_chunks(qapp):
    win = QMainWindow()
    vp = _FakeViewport((3, 10))
    rs = RefineStatus(win, vp)
    rs.tick()
    assert rs.label().text() == "refining 3/10 chunks"


def test_line_is_empty_when_nothing_refines(qapp):
    win = QMainWindow()
    vp = _FakeViewport((3, 10))
    rs = RefineStatus(win, vp)
    rs.tick()
    vp.status = (0, 10)
    rs.tick()
    assert rs.label().text() == ""
    vp.status = None
    rs.tick()
    assert rs.label().text() == ""

"""Diagnose: after load_state, do filler GPU records exist & rebuild?"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QTimer
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtWidgets import QApplication

fmt = QSurfaceFormat()
fmt.setVersion(3, 3)
fmt.setProfile(QSurfaceFormat.CoreProfile)
QSurfaceFormat.setDefaultFormat(fmt)

app = QApplication([])
from mindmap.app.window import MainWindow  # noqa: E402

root = Path(__file__).resolve().parents[1]
win = MainWindow()
win.show()
vp = win.viewport


def report(tag):
    print(f"{tag}: fillers_data={sum(len(c['cubes']) for c in vp.fillers)} "
          f"gpu_keys={sorted(vp._filler_gpu.keys())} "
          f"ns={[vp._filler_gpu[k]['n'] for k in sorted(vp._filler_gpu)]} "
          f"dirty={vp._filler_dirty!r}")


def step():
    report("BOOT ")
    d = json.loads((root / "scene.json").read_text(encoding="utf-8"))
    try:
        vp.load_state(d)                 # safe: internally makeCurrent-wrapped (D24)
    except Exception:
        import traceback
        traceback.print_exc()
    report("LOAD ")
    win.viewport.grab_next(str(root / "tmp" / "diag_fillers.png"),
                           lambda p, ok: (print("shot:", ok), app.exit(0)))


QTimer.singleShot(1000, step)
QTimer.singleShot(15000, lambda: (print("TIMEOUT"), app.exit(9)))
app.exec()

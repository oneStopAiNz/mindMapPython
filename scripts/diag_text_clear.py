"""Diagnose #4: who clears the viewport's _text_cache (triggering full rebuilds)?

Replaces _text_cache with a logging dict and traces every .clear()/.pop() with
a short stack, while opening the scene through the normal staged flow.

Usage: .\\.venv\\Scripts\\python.exe scripts/diag_text_clear.py <scene.json>
"""
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QTimer
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtWidgets import QApplication

fmt = QSurfaceFormat()
fmt.setVersion(3, 3)
fmt.setProfile(QSurfaceFormat.CoreProfile)
QSurfaceFormat.setDefaultFormat(fmt)

app = QApplication(sys.argv[:1])
from mindmap.app.window import MainWindow  # noqa: E402

path = Path(sys.argv[1])
T0 = time.perf_counter()

BUILD_MARK = {"built": 0}
from mindmap.render import textgeom  # noqa: E402
_bt = textgeom.build_text_mesh


def build_wrap(face, message):
    BUILD_MARK["built"] += 1
    return _bt(face, message)


textgeom.build_text_mesh = build_wrap
import mindmap.app.viewport_paint as _vpmod  # noqa: E402
if hasattr(_vpmod, "build_text_mesh"):
    _vpmod.build_text_mesh = build_wrap

win = MainWindow()
vp = win.viewport


class SpyDict(dict):
    def clear(self):
        if self:
            print(f"\n[{(time.perf_counter()-T0)*1000:.0f} ms] TEXT CACHE CLEAR "
                  f"({len(self)} entries, meshes built so far: {BUILD_MARK['built']})",
                  flush=True)
            for ln in traceback.format_stack()[-8:-1]:
                print("   ", ln.strip().splitlines()[0], flush=True)
        super().clear()

    def pop(self, k, *d):
        print(f"[{(time.perf_counter()-T0)*1000:.0f} ms] TEXT CACHE POP {k}",
              flush=True)
        return super().pop(k, *d)


vp._text_cache = SpyDict(vp._text_cache)
win.show()


def run():
    print(f"[{(time.perf_counter()-T0)*1000:.0f} ms] open_scene", flush=True)
    win.open_scene(path, staged=True,
                   on_done=lambda n: print(f"[{(time.perf_counter()-T0)*1000:.0f} ms] "
                                           f"ON_DONE {n}", flush=True))


QTimer.singleShot(1500, run)
QTimer.singleShot(90000, lambda: app.exit(0))
app.exec()
print("meshes built total:", BUILD_MARK["built"], flush=True)

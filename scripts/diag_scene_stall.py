"""Diagnose: does opening a scene keep the UI alive, and does the flow finish?

Traces every SceneLoadFlow callback with timing, counts paintGL calls, flags
any paint slower than 50 ms, and reports event-loop gaps > 60 ms — the exact
symptom profile of the "progress wheel is decorative" freeze (2026-12-22:
every label mesh was built inside ONE paintGL, ~180 ms x labels, twice).

Usage: .\\.venv\\Scripts\\python.exe scripts/diag_scene_stall.py <scene.json>
"""
import sys
import time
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
from mindmap.app.window import MainWindow
from mindmap.app.loading import SceneLoadFlow
from mindmap.app.viewport import Viewport

path = Path(sys.argv[1])
T0 = time.perf_counter()


def ms():
    return (time.perf_counter() - T0) * 1000.0


def log(tag, *a):
    print(f"[{ms():9.1f} ms] {tag} {' '.join(str(x) for x in a)}", flush=True)


for name in ("_read", "_chunk", "_watch", "_done", "_fail"):
    orig = getattr(SceneLoadFlow, name)

    def mk(nm, fn):
        def w(self, *a, **kw):
            t = time.perf_counter()
            r = fn(self, *a, **kw)
            log(f"flow.{nm}", f"took {(time.perf_counter()-t)*1000:.1f} ms")
            return r
        return w

    setattr(SceneLoadFlow, name, mk(name, orig))

paint_count = {"n": 0, "slow": []}
_orig_paint = Viewport.paintGL


def traced_paint(self):
    t = time.perf_counter()
    _orig_paint(self)
    dt = (time.perf_counter() - t) * 1000
    paint_count["n"] += 1
    if dt > 50:
        paint_count["slow"].append((round(t, 1), round(dt, 1)))


Viewport.paintGL = traced_paint

watch_sig = {"sig": None}
_watch_orig = SceneLoadFlow._watch


def traced_watch(self):
    sig = tuple(r["status"] for r in self._vp.asset_load_rows())
    if sig != watch_sig["sig"]:
        watch_sig["sig"] = sig
        log("  watch statuses:", sig)
    _watch_orig(self)


SceneLoadFlow._watch = traced_watch

probe = {"last": None, "gaps": []}


def _probe():
    t = ms()
    if probe["last"] is not None and t - probe["last"] > 60:
        probe["gaps"].append((round(probe["last"], 1), round(t - probe["last"], 1)))
    probe["last"] = t


probe_timer = QTimer()
probe_timer.setInterval(10)
probe_timer.timeout.connect(_probe)

win = MainWindow()
win.show()
log("window shown")

result = {}


def run():
    probe_timer.start()
    log("opening scene (staged)")
    win.open_scene(path, staged=True,
                   on_done=lambda n: result.__setitem__("done", (ms(), n)),
                   on_error=lambda: result.__setitem__("error", ms()))


QTimer.singleShot(1500, run)


def finish():
    probe_timer.stop()
    if "done" in result:
        log(f"RESULT flow finished at +{result['done'][0]:.0f} ms "
            f"({result['done'][1]} topics)")
    elif "error" in result:
        log(f"RESULT flow FAILED at +{result['error']:.0f} ms")
    else:
        log("RESULT never finished (TIMEOUT)")
    paints = paint_count["n"]
    log(f"RESULT paints={paints} slow(>50ms)={len(paint_count['slow'])} "
        f"slowest={max((d for _, d in paint_count['slow']), default=0):.0f} ms")
    log(f"RESULT event-loop gaps >60ms: {len(probe['gaps'])}, "
        f"total {sum(g for _, g in probe['gaps']):.0f} ms")
    for at, g in sorted(probe["gaps"], key=lambda x: -x[1])[:8]:
        log(f"  gap {g:.0f} ms at t=+{at:.0f} ms")
    app.exit(0 if "done" in result else 9)


QTimer.singleShot(30000, finish)
app.exec()

"""Bake-lag probe (plan redesignSplatRender.md §8.3, gate P2.3 sibling).
The attribute bake is view-dependent, so ANY camera change re-sorts before
the draw. The bug class this pins: the FIRST frame at a new pose must already
show the pose's own bake — no half-frame of stale order/texels (the layout-
version incidents of §10). Method: rest frame; jump the camera; grab the
first frame of that pose immediately; settle at the same pose; grab again.
The last two are the same pose, so they must be pixel-identical:
print `LAG mean|d| <x>` — the gate is 0.000.

Self-driven (processEvents only, house rule 8.1a); writes ONLY under
%LOCALAPPDATA%\\Temp\\opencode\\p0 (house rule 0).

    .\\.venv\\Scripts\\python.exe -X utf8 testing\\LodDiagnostics\\probe_lag.py [draw|off]
"""
import os
import sys
import time

MODE = sys.argv[1] if len(sys.argv) > 1 else "draw"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.argv = ["x"]
os.environ["MINDMAP_SPLAT_ATLAS"] = MODE

from PySide6.QtGui import QSurfaceFormat
from PySide6.QtWidgets import QApplication

fmt = QSurfaceFormat()
fmt.setVersion(4, 3)
fmt.setProfile(QSurfaceFormat.CoreProfile)
QSurfaceFormat.setDefaultFormat(fmt)
app = QApplication([])
from mindmap.app.window import MainWindow

win = MainWindow(boot_scene=False)
win.resize(1280, 760)
win.show()
vp = win.viewport
vp.grab()
out = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "opencode", "p0")
os.makedirs(out, exist_ok=True)
win.open_scene("heavySplatsLOD.json", staged=False)
t0 = time.time()
while time.time() - t0 < 400:
    vp.grab()
    app.processEvents()
    a = vp.asset_stats
    if (a.get("lod_refining", 9) <= 1 and a.get("lod_inflight", 9) == 0
            and a.get("lod_prefetch", 9) <= 1 and a.get("lod_switches", 9) == 0
            and a.get("lod_fading", 9) == 0):
        break
print(f"[lag] converged={time.time() - t0 < 400} in {time.time() - t0:.0f}s",
      flush=True)
for _ in range(30):
    vp.grab()
    app.processEvents()

shots = {}


def shot(key):
    done = []
    vp.grab_next(os.path.join(out, f"lag_{key}.png"), lambda p, ok: done.append(ok))
    while not done:
        vp.grab()
        app.processEvents()
    shots[key] = True


az0 = vp.camera.azimuth
shot("rest")
vp.camera.azimuth = az0 + 0.03             # jump: exact-key invalidation
shot("first")                              # first frame AT the new pose
for _ in range(40):                        # settle, same pose
    vp.grab()
    app.processEvents()
shot("settled")
app.quit()

import numpy as np
from PIL import Image

a = np.asarray(Image.open(os.path.join(out, "lag_first.png")), "f4")
b = np.asarray(Image.open(os.path.join(out, "lag_settled.png")), "f4")
d = np.abs(a - b).mean(2) if a.shape == b.shape else None
if d is None:
    print("[lag] SHAPE MISMATCH")
    sys.exit(1)
print(f"[lag] first vs settled: mean|d| {d.mean():.4f}  max {d.max():.0f}  "
      f">16 {float((d > 16).mean()):.6f}", flush=True)
print(f"LAG mean|d| {d.mean():.4f}", flush=True)
sys.exit(0 if d.mean() == 0.0 else 1)

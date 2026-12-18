"""Converged A/B frame-time comparator for the splat paths (plan
redesignSplatRender.md verification). Loads the heavy bundle, waits for true
quiescence (refining/inflight/prefetch/switches all zero), then times still
frames with a FULL GPU drain (ctx.finish) — the honest method; the --perf
averages and pre-converge benches understate/overstate cost (plan 10).

    .\\.venv\\Scripts\\python.exe -X utf8 testing/LodDiagnostics/splat_cmp_paths.py draw
    ...                                                              off | check

Writes %LOCALAPPDATA%\\Temp\\opencode\\p0\\cmp_<mode>.png and prints hist +
stats + p50/p95/max. Reference rows (2026-12-18, RTX 2060, GPU idle):
off conv-static 38.7 ms | draw P1.5c 21.2-29.5 ms | draw P1 fat-era 1663 ms.
"""
import os
import sys
import time

MODE = sys.argv[1] if len(sys.argv) > 1 else "draw"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.argv = ["x"]
os.environ["MINDMAP_SPLAT_ATLAS"] = MODE
os.environ.setdefault("MINDMAP_SPLAT_PROFILE", "1")
os.environ.setdefault("MINDMAP_SPLAT_TIMER", "1")   # honest stage stats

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
ctx = vp.ctx
out = os.path.join(os.environ["LOCALAPPDATA"], "Temp", "opencode", "p0")
os.makedirs(out, exist_ok=True)
win.open_scene("heavySplatsLOD.json", staged=False)
t0 = time.time()
quiescent = False
while time.time() - t0 < 400:
    vp.grab()
    app.processEvents()
    a = vp.asset_stats
    if (a.get("lod_refining", 9) <= 1 and a.get("lod_inflight", 9) == 0
            and a.get("lod_prefetch", 9) <= 1 and a.get("lod_switches", 9) == 0):
        quiescent = True
        break
print(f"[cmp] mode={MODE} converged={quiescent} in {time.time() - t0:.0f}s",
      {k: vp.asset_stats.get(k) for k in
       ("lod_refining", "atlas_ic", "atlas_m", "atlas_rows", "atlas_pressure",
        "perrec_ic")}, flush=True)
print("[cmp] hist", vp.asset_stats.get("lod_hist"), flush=True)
for _ in range(8):
    vp.grab()
    app.processEvents()
costs = []
for _ in range(30):
    t1 = time.perf_counter()
    vp.grab()
    ctx.finish()
    costs.append((time.perf_counter() - t1) * 1000.0)
costs.sort()
a = vp.asset_stats
print(f"[cmp] {MODE} p50={costs[15]:.1f}ms p95={costs[28]:.1f}ms "
      f"max={costs[-1]:.1f}ms blend={a.get('lod_blending')} "
      f"fade={a.get('lod_fading')}", flush=True)
done = []
vp.grab_next(os.path.join(out, f"cmp_{MODE}.png"),
             lambda p, ok: done.append(ok))
for _ in range(60):
    vp.grab()
    app.processEvents()
    if done:
        break
print("[cmp] shot", os.path.join(out, f"cmp_{MODE}.png"), done, flush=True)
app.quit()

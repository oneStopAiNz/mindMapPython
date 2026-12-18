"""Self-driven refinement chain test (plan redesignSplatRender.md, method rule
8.1a). NEVER forces a paint: after the window shows, everything flows through
the app's own update()/paint chain, exactly as with a user. Drag = scripted
camera nudges; then ALL input stops — the pipeline must drain decodes,
uploads, promotions and fades on its own.

PASS: refining/inflight/prefetch reach 0 within ~10 s of the last input.
FAIL (frozen): the counters stop moving — a pending state exists that no code
requests a repaint for (this is how the P1.5c bug hid from forced-paint
loops).

    .\\.venv\\Scripts\\python.exe -X utf8 testing/LodDiagnostics/splat_self_drain.py [mode]

mode = draw|off|check (default draw). Env MINDMAP_SPLAT_* probes work here as
everywhere (see the plan file section 5 P1.5c and Functions.md 7.1a).
"""
import os
import sys
import time

MODE = sys.argv[1] if len(sys.argv) > 1 else "draw"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
sys.argv = ["x"]
os.environ["MINDMAP_SPLAT_ATLAS"] = MODE
os.environ.setdefault("MINDMAP_SPLAT_TIMER", "1")   # honest stage stats

import numpy as np
from PySide6.QtCore import QTimer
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
paints = [0]
_orig_paint = vp.paintGL


def _hook():
    _orig_paint()
    paints[0] += 1


vp.paintGL = _hook
win.open_scene("heavySplatsLOD.json", staged=False)

S = {"phase": "load", "t0": time.time(), "last": paints[0], "log": []}


def tick():
    a = vp.asset_stats
    now = time.time()
    if S["phase"] == "load":
        if (a.get("lod_refining", 9) <= 1 and a.get("lod_inflight", 9) == 0
                and a.get("lod_prefetch", 9) <= 1) or now - S["t0"] > 180:
            print(f"[self] converged at {now - S['t0']:.0f}s "
                  f"(refining {a.get('lod_refining')})", flush=True)
            S["phase"] = "drag"
            S["t0"] = now
        return
    if S["phase"] == "drag":
        if now - S["t0"] < 12:
            vp.camera.azimuth += 0.01        # continuous orbit input
            vp.update()
            return
        print(f"[self] drag done: switch_total {a.get('lod_switch_total')} "
              f"refining {a.get('lod_refining')}", flush=True)
        S["phase"] = "idle"
        S["t0"] = now
        return
    # idle: NO input, NO forced grabs — the chain must keep itself alive
    rate = (paints[0] - S["last"]) / 2.0
    S["last"] = paints[0]
    a = vp.asset_stats
    S["log"].append((round(now - S["t0"], 1), a.get("lod_refining"),
                     a.get("lod_inflight"), a.get("lod_prefetch"),
                     round(rate, 1), a.get("lod_switch_total"),
                     a.get("atlas_pressure")))
    done = (a.get("lod_refining", 9) == 0 and a.get("lod_inflight", 9) == 0
            and a.get("lod_prefetch", 9) == 0)
    if done or now - S["t0"] > 30:
        for row in S["log"][-5:]:
            print(f"  t+{row[0]:5.1f}s refining={row[1]:3d} inflight={row[2]} "
                  f"prefetch={row[3]:3d} paints/s={row[4]:5.1f} "
                  f"sw_total={row[5]} pressure={row[6]}", flush=True)
        print(f"[self] {'DRAINED' if done else 'STUCK'} "
              f"after {now - S['t0']:.1f}s idle", flush=True)
        if not done:
            for bst in vp._splat_bundles.values():
                at = getattr(vp, "_atlas", None)
                for b, lv in bst.prefetch.items():
                    pay = bst.chunks.get((b, lv))
                    sha = pay["sha"] if pay else None
                    print(f"  stuck pf b={b} lv={lv} in_chunks={pay is not None} "
                          f"in_atlas={sha in at.atlas if (at and sha) else '-'} "
                          f"ready={at.ready(sha) if (at and sha) else '-'}",
                          flush=True)
        app.quit()


timer = QTimer()
timer.timeout.connect(tick)
timer.start(50)
sys.exit(app.exec())

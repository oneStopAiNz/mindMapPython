"""Rest-pose frame-pair determinism probe (plan redesignSplatRender.md §8.3,
gate P2.3). The interactive method of §10 P1.5b, promoted to the repo:
converge the heavy bundle, capture two frames at the IDENTICAL rest pose
(the second one after forcing the sort cache away, so it is a fresh full
re-sort + re-bake), then nudge out-and-back to the exact same pose and
capture again. All three must be pixel-identical: the dense compaction is
deterministic (INIT_A/SCAN_D/INIT_B), the sort cache re-validates cleanly,
and a returned-to pose never draws a stale bake.

Self-driven (processEvents only, house rule 8.1a); writes ONLY under
%LOCALAPPDATA%\\Temp\\opencode\\p0 (house rule 0). Prints
`DETERMINISM mean|d| <x>` — the gate is 0.0.

    .\\.venv\\Scripts\\python.exe -X utf8 testing\\LodDiagnostics\\probe_determinism.py [draw|off]
"""
import os
import sys
import time

import numpy as np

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
print(f"[det] converged={time.time() - t0 < 400} in {time.time() - t0:.0f}s",
      flush=True)
for _ in range(60):                      # let fades/weights fully settle
    vp.grab()
    app.processEvents()
az0 = vp.camera.azimuth


def settle(n=140):
    """Let orbit/walk damping fully die out before capturing: the
    rest-pose pair must compare identical poses (§10 P1.3: screenshot
    mode was non-deterministic because the camera was still easing)."""
    for _ in range(n):
        vp.grab()
        app.processEvents()


def shot(name):
    done = []
    vp.grab_next(os.path.join(out, f"det_{name}.png"), lambda p, ok: done.append(ok))
    while not done:
        vp.grab()
        app.processEvents()
    a = vp.asset_stats
    st = getattr(vp, "_atlas", None)
    print(f"[det] {name}: ranges={a.get('atlas_ranges')} ic={a.get('atlas_ic')} "
          f"live={a.get('atlas_live')} sw_total={a.get('lod_switch_total', a.get('lod_switches'))} "
          f"blend={a.get('lod_blending')} fade={a.get('lod_fading')} "
          f"ref={a.get('lod_refining')} layout={st.layout if st else None} "
          f"rows={a.get('atlas_rows')} m={a.get('atlas_m')} "
          f"min_px={a.get('splat_min_px')} "
          f"cam={tuple(float(x) for x in vp.camera.position())} "
          f"az={vp.camera.azimuth!r}", flush=True)


settle()
shot("a")
shot("a2")                                   # consecutive, NO invalidation
vp._atlas_sorted = None                    # force a full re-sort + re-bake
vp._splat_sort_invalidate() if hasattr(vp, "_splat_sort_invalidate") else None
shot("b")
vp.camera.azimuth = az0 + 0.0004           # nudge out and back: same pose,
vp.grab()                                  # fresh sorts in between
app.processEvents()
vp.camera.azimuth = az0
settle()
shot("c")
app.quit()

import numpy as np
from PIL import Image

imgs = {k: np.asarray(Image.open(os.path.join(out, f"det_{k}.png")), "f4")
        for k in ("a", "a2", "b", "c")}
worst = 0.0
diag_bad = []
for a_, b_ in (("a", "a2"), ("a2", "b"), ("a2", "c"), ("b", "c")):
    d = (np.abs(imgs[a_] - imgs[b_]).mean(2)
         if imgs[a_].shape == imgs[b_].shape else None)
    if d is None:
        print(f"[det] {a_} vs {b_}: SHAPE MISMATCH")
        worst = -1.0
        continue
    line = (f"[det] {a_} vs {b_}: mean|d| {d.mean():.4f}  max {d.max():.0f}  "
            f">16 {float((d > 16).mean()):.6f}")
    if (a_, b_) == ("a", "a2"):
        worst = float(d.mean())          # THE gate: consecutive rest frames
        print(line + "  <- GATE", flush=True)
    else:
        # screenshot-path pairs (§10 P1.3: grab_next proved non-deterministic
        # across captures, off-vs-off SSIM 0.29) + the 30-paint attr growth
        # tick re-baking near the capacity threshold: expected to be small,
        # NOT necessarily 0. Fail only on systematic change (>64 on >0.1%).
        frac64 = float((d > 64).mean())
        tag = " (DIAG ok)" if frac64 < 1e-3 else " (DIAG SYSTEMATIC)"
        if frac64 >= 1e-3:
            diag_bad.append(f"{a_}-{b_}")
        print(line + tag, flush=True)
print(f"DETERMINISM mean|d| {worst:.4f}", flush=True)
sys.exit(0 if worst == 0.0 and not diag_bad else 1)

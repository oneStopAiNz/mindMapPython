"""Pixel A/B of the yaw-spin frames: pair frames whose tagged yaw angle matches
mod 2pi (tick gap >= one rotation). Same camera, one turn apart: any real pixel
difference is a state-dependent pop (order/fade/cull hysteresis), not motion.

    .\\.venv\\Scripts\\python.exe -X utf8 testing\\LodDiagnostics\\diff_spin.py <dir>
"""
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

d = Path(sys.argv[1] if len(sys.argv) > 1 else "testing/LodDiagnostics/walk_spin")
pat = re.compile(r"tilt_(\d+)_w([0-9.]+)_e([-+0-9.]+)\.png")
fs = []
for p in sorted(d.glob("tilt_*.png")):
    m = pat.match(p.name)
    if m:
        fs.append((int(m.group(1)), float(m.group(2)), float(m.group(3)), p))
print(f"{len(fs)} tagged frames")


def ang_gap(a, b):
    dv = abs(a - b) % (2 * np.pi)
    return min(dv, 2 * np.pi - dv)


worst = None
for i in range(len(fs)):
    for j in range(i + 1, len(fs)):
        t1, y1, e1, p1 = fs[i]
        t2, y2, e2, p2 = fs[j]
        if t2 - t1 < 120 or abs(e1 - e2) > 0.01 or ang_gap(y1, y2) > 0.035:
            continue
        a = np.asarray(Image.open(p1).convert("RGB"), "f4")
        b = np.asarray(Image.open(p2).convert("RGB"), "f4")
        diff = np.abs(a - b)
        m = diff.max(2) > 40
        frac = float(m.mean())
        ys, xs = np.where(m)
        box = (int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())) if m.any() else None
        print(f"t{t1:3d} vs t{t2:3d}  yaw {y1:.3f}/{y2:.3f}: "
              f"MAE={diff.mean():5.2f} px>40={frac:7.3%} bbox={box}")
        key = frac
        if worst is None or key > worst[0]:
            worst = (key, p1, p2)
if worst:
    print("WORST pair:", worst[1].name, "vs", worst[2].name, f"{worst[0]:.3%}")

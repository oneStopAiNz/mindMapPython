"""Compare HEAD's textgeom.build_text_mesh with the batched rewrite.

Triangle ORDER differs (band-major vs chain-major), so compare the exact
multiset of triangles (3 verts + 3 normals each) bitwise.

Usage: .\\.venv\\Scripts\\python.exe scripts/diag_textgeom_equal.py
"""
import importlib.util
import sys
import time
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))

spec = importlib.util.spec_from_file_location("textgeom_old",
                                              Path(__import__("os").environ["TEMP"]) / "textgeom_old.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
from mindmap.render.textgeom import build_text_mesh as new_build
from mindmap.render.typeface import TypeFace

face = TypeFace(root / "src" / "mindmap" / "data" / "fonts" / "helvetiker_bold.typeface.json")

MSGS = ["T", "Topic 1", "Introduction & Background\nLearning mechanisms", "o",
        "JEPA: world models, energy functions, planning strategies and cognitive systems",
        "a\nb\nc", "Energy-Based Models (EBM) — E(x)  #9", "", "   ", "mixed: 123 !@# ünïcode"]

bad = 0
t_old = t_new = 0.0
for m in MSGS:
    if not m.strip():
        a, b = old.build_text_mesh(face, m), new_build(face, m)
        assert (a is None) == (b is None), m
        continue
    t = time.perf_counter(); a = old.build_text_mesh(face, m); t_old += time.perf_counter() - t
    t = time.perf_counter(); b = new_build(face, m); t_new += time.perf_counter() - t
    ta = np.concatenate([a["position"].reshape(-1, 9), a["normal"].reshape(-1, 9)], axis=1)
    tb = np.concatenate([b["position"].reshape(-1, 9), b["normal"].reshape(-1, 9)], axis=1)
    same = (ta.shape == tb.shape and
            set(map(lambda r: r.tobytes(), ta)) == set(map(lambda r: r.tobytes(), tb)))
    print(("OK  " if same else "DIFF"), f"{len(ta)} tris", repr(m[:40]))
    bad += 0 if same else 1

print(f"\nold total {t_old*1000:.1f} ms   new total {t_new*1000:.1f} ms   "
      f"speedup x{t_old/max(t_new,1e-9):.1f}")
sys.exit(1 if bad else 0)

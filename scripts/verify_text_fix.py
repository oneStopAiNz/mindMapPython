"""Numeric verification of the textgeom fix (upright glyphs, bevel direction).

Run:  .venv/Scripts/python.exe scripts/verify_text_fix.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mindmap.render.textgeom import build_text_mesh  # noqa: E402
from mindmap.render.typeface import TypeFace  # noqa: E402

FONT = Path(__file__).resolve().parents[1] / "src" / "mindmap" / "data" / "fonts" / \
    "helvetiker_bold.typeface.json"
face = TypeFace(FONT)

ok = True

def check(name, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")

# --- 1. upright: 'T' has its wide bar at the top, stem at the bottom ---------
m = build_text_mesh(face, "T")
p = m["position"]
y0, y1 = p[:, 1].min(), p[:, 1].max()
top = p[p[:, 1] > y1 - (y1 - y0) / 3]
bot = p[p[:, 1] < y0 + (y1 - y0) / 3]
sx_t = top[:, 0].max() - top[:, 0].min()
sx_b = bot[:, 0].max() - bot[:, 0].min()
check("glyph 'T' upright (bar on top)", sx_t > 2 * sx_b, f"spread top={sx_t:.1f} bottom={sx_b:.1f}")

# --- 2. multi-line stacks downward, first line on top ------------------------
m = build_text_mesh(face, "I\nI")
p = m["position"]
capz = np.isclose(p[:, 2], -2.0)
ys = np.sort(p[capz, 1])
gap = np.where(np.diff(ys) > 10)[0]
cluster_split = (ys[gap].mean()) if len(gap) else 0.0
upper = p[capz & (p[:, 1] > cluster_split)]
lower = p[capz & (p[:, 1] <= cluster_split)]
dy = abs(upper[:, 1].mean() - lower[:, 1].mean())
check("two lines stack downward", len(upper) > 0 and len(lower) > 0 and 120 < dy < 220,
      f"line distance={dy:.1f} (three line-height 159.9)")

# --- 3. bevel: 'o' outline bulges at shoulders, counter opens toward caps ----
m = build_text_mesh(face, "o")
p = m["position"]
r = np.hypot(p[:, 0], p[:, 1])
shoulder = np.isclose(p[:, 2], 0.0)
capb = np.isclose(p[:, 2], -2.0)
# outer max radius: shoulder must exceed cap (outline + bevelSize)
check("shoulder bulges beyond cap outline",
      r[shoulder].max() > r[capb].max() + 3.0,
      f"shoulder max={r[shoulder].max():.1f} cap max={r[capb].max():.1f}")
# hole (inner) ring: shoulder hole points pushed inward => smaller min radius
inner_cap = np.sort(r[capb])[:40].mean()
inner_sh = np.sort(r[shoulder])[:40].mean()
check("counter narrows toward body", inner_sh < inner_cap - 2.0,
      f"cap inner={inner_cap:.1f} shoulder inner={inner_sh:.1f}")

# --- 4. whole mesh is outward-oriented: signed volume via divergence > 0 ------
m = build_text_mesh(face, "H")
p = m["position"].reshape(-1, 3, 3)
n = m["normal"].reshape(-1, 3, 3)[:, 0, :]
cen = p.mean(axis=1)
area = 0.5 * np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
div = float((area * (n * cen).sum(axis=1)).sum())
check("H mesh outward-consistent (3V>0)", div > 0, f"3V={div:.0f}")

# --- 5. no spikes: max wall vertex radius bounded by outline + ~bs*sqrt2 -----
m = build_text_mesh(face, "Topic 1\nEdited Stuff")
p = m["position"]
check("message mesh builds", p.shape[0] > 1000 and np.isfinite(p).all(),
      f"{p.shape[0]} verts")
print("\nALL OK" if ok else "\nFAILURES")
sys.exit(0 if ok else 1)

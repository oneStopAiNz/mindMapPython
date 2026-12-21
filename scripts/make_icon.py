"""Generate the placeholder app icon: packaging/MindMapApp.ico (+ .png).

A mind-map motif on a dark rounded tile — one glowing hub node with satellite
nodes joined by edges (echoing the app's 3D topic map). Drawn 4x supersampled
with Pillow only (already a runtime dependency), then written as a multi-size
.ico (16..256). Re-run after editing:  python scripts/make_icon.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw

S = 1024           # working canvas (4x the largest ico size)
OUT = Path(__file__).resolve().parents[1] / "packaging" / "MindMapApp.ico"
OUT_PNG = Path(__file__).resolve().parents[1] / "packaging" / "MindMapApp.png"

BG_TOP = (24, 28, 48)
BG_BOT = (14, 16, 30)
HUB = (255, 176, 59)          # warm amber hub, like the app's lit topics
EDGES = [
    (86, 204, 242),           # cyan
    (242, 86, 168),           # magenta
    (126, 231, 135),          # green
    (196, 148, 255),          # violet
    (255, 224, 138),          # pale yellow
]


def _rounded_tile(size: int, radius_ratio: float = 0.22) -> Image.Image:
    """Dark vertical-gradient background with rounded corners (alpha-cut)."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * radius_ratio),
                        fill=(255, 255, 255, 255))
    alpha = img.split()[3]
    grad = Image.new("RGBA", (size, size))
    gd = ImageDraw.Draw(grad)
    for y in range(size):
        t = y / (size - 1)
        c = tuple(round(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT))
        gd.line([(0, y), (size, y)], fill=c + (255,))
    grad.putalpha(alpha)
    return grad


def _glow(canvas: Image.Image, cx: float, cy: float, radius: int,
          color: tuple, alpha_peak: int = 90) -> None:
    """Soft halo: concentric circles with falling-off alpha."""
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 14
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(alpha_peak * (1 - i / steps) ** 2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (a,))
    canvas.alpha_composite(layer)


def _node(canvas: Image.Image, cx: float, cy: float, r: int, color: tuple) -> None:
    d = ImageDraw.Draw(canvas)
    hi = tuple(min(255, c + 70) for c in color)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=(12, 12, 20, 200),
              width=max(2, r // 10))
    # top-left specular dot for a 3D-lit look
    sx, sy = cx - r * 0.35, cy - r * 0.4
    d.ellipse([sx - r * 0.28, sy - r * 0.28, sx + r * 0.28, sy + r * 0.28],
              fill=hi + (230,))


def build(size: int = S) -> Image.Image:
    img = _rounded_tile(size)
    random.seed(7)                       # deterministic layout
    hub = (0.46 * size, 0.54 * size)
    hub_r = int(size * 0.155)

    rng_ang = [0.40, 1.55, 2.55, 3.85, 5.15]          # radians, spread around
    rng_dst = [0.30, 0.26, 0.31, 0.22, 0.27]          # * size
    nodes = []
    for ang, dst in zip(rng_ang, rng_dst):
        cx, cy = hub[0] + math.cos(ang) * size * dst, hub[1] + math.sin(ang) * size * dst
        cx = min(0.92 * size, max(0.08 * size, cx))
        cy = min(0.90 * size, max(0.10 * size, cy))
        nodes.append((cx, cy, int(size * (0.045 + 0.035 * random.random()))))

    d = ImageDraw.Draw(img)
    for (cx, cy, r), color in zip(nodes, EDGES):
        w = max(3, size // 90)
        d.line([hub[0], hub[1], cx, cy], fill=color + (210,), width=w)

    _glow(img, *hub, hub_r, HUB, alpha_peak=110)
    for (cx, cy, r), color in zip(nodes, EDGES):
        _glow(img, cx, cy, r, color, alpha_peak=70)
    _node(img, hub[0], hub[1], hub_r, HUB)
    for (cx, cy, r), color in zip(nodes, EDGES):
        _node(img, cx, cy, r, color)

    # re-draw edges on top as faint bright cores (glow covered them)
    d = ImageDraw.Draw(img)
    for (cx, cy, r), color in zip(nodes, EDGES):
        d.line([hub[0], hub[1], cx, cy], fill=color + (90,), width=max(1, size // 220))
    return img


def main() -> None:
    img = build()
    OUT.parent.mkdir(exist_ok=True)
    png = img.resize((1024, 1024), Image.LANCZOS)
    png.save(OUT_PNG, format="PNG")        # macOS icon source (spec passes it
                                           # to PyInstaller, which makes the .icns)
    ico = img.resize((256, 256), Image.LANCZOS)
    ico.save(OUT, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                                       (64, 64), (128, 128), (256, 256)])
    print(f"[icon] wrote {OUT}")
    print(f"[icon] wrote {OUT_PNG}")


if __name__ == "__main__":
    main()

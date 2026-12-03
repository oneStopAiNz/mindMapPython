"""typeface.json parser (the format three.js FontLoader consumes).

Helvetiker glyph outlines are compact path strings: "m"/"l" absolute commands,
"q"/"b" relative quadratic/cubic curves, coordinate space 1000 units/em,
y-down in the file (we flip to y-up on read, exactly as three does internally,
which is why the app then rotates the mesh by pi about Y to make text read
correctly from -Z).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

EM = 1000.0


def _split_subpaths(o: str):
    toks = o.split()
    i = 0
    subs = []
    while i < len(toks):
        if toks[i] != "m":
            break
        x, y = float(toks[i + 1]), float(toks[i + 2])
        i += 3
        sub: list[tuple[float, float]] = [(x, y)]
        while i < len(toks) and toks[i] != "m":
            c = toks[i]
            if c == "l":
                sub.append((float(toks[i + 1]), float(toks[i + 2])))
                i += 3
            elif c == "q":
                cx, cy = float(toks[i + 1]), float(toks[i + 2])
                x, y = float(toks[i + 3]), float(toks[i + 4])
                sx, sy = sub[-1]
                for k in range(1, 6):
                    t = k / 5.0
                    a = (1 - t) ** 2
                    b = 2 * (1 - t) * t
                    cc = t ** 2
                    sub.append((a * sx + b * cx + cc * x, a * sy + b * cy + cc * y))
                i += 5
            elif c == "b":
                c1x, c1y = float(toks[i + 1]), float(toks[i + 2])
                c2x, c2y = float(toks[i + 3]), float(toks[i + 4])
                x, y = float(toks[i + 5]), float(toks[i + 6])
                sx, sy = sub[-1]
                for k in range(1, 6):
                    t = k / 5.0
                    a = (1 - t) ** 3
                    b = 3 * (1 - t) ** 2 * t
                    cc = 3 * (1 - t) * t * t
                    dd = t ** 3
                    sub.append((a * sx + b * c1x + cc * c2x + dd * x,
                                a * sy + b * c1y + cc * c2y + dd * y))
                i += 7
            else:
                i += 1
        subs.append(sub)
    return subs


class TypeFace:
    def __init__(self, path: str | Path | None = None, data: dict | None = None):
        if data is None:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.glyphs = data["glyphs"]
        self.resolution = float(data.get("resolution", 1000))
        self.line_height = float(data.get("lineHeight", 1160)) / EM
        try:
            self._bb = (data["underlineThickness"], data["underlinePosition"],
                        data["bbox"]["yMin"], data["bbox"]["yMax"])
        except KeyError:
            self._bb = (0.0, 0.0, -0.2, 1.0)

    # ------------------------------------------------------------------ API
    def glyph(self, ch: str) -> dict | None:
        g = self.glyphs.get(ch)
        if g is None:
            # try common fallbacks rather than crash (web app would too)
            g = self.glyphs.get(ord(ch)) or self.glyphs.get(".")
        return g

    def contours(self, ch: str) -> list[list[tuple[float, float]]]:
        """Y-flipped unit-space contours (list of rings, each a point list)."""
        g = self.glyph(ch)
        if not g:
            return []
        out = []
        for sub in _split_subpaths(g.get("o", "")):
            out.append([(x / EM, -y / EM) for x, y in sub])
        return out

    def advance(self, ch: str) -> float:
        g = self.glyph(ch)
        return (g.get("ha", EM) if g else EM * 0.5) / EM

    def metrics(self, text: str) -> tuple[float, float]:
        """(advance_width, line_height) in unit-em space."""
        lines = text.split("\n")
        w = max((sum(self.advance(c) for c in ln) for ln in lines), default=0.0)
        return w, self.line_height

    def is_space(self, ch: str) -> bool:
        g = self.glyph(ch)
        return not g or not g.get("o", "").strip()


def _signed_area(ring):
    s = 0.0
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        s += x0 * y1 - x1 * y0
    return s / 2.0


def classify_rings(contours) -> tuple[list, list]:
    """(outers, holes) via winding + containment (even-odd style nesting)."""
    polys = [c for c in contours if len(c) >= 3]
    areas = [_signed_area(p) for p in polys]
    outers, holes = [], []
    # outer candidates: positive area (CCW) OR uncontained opposite-wound rings
    contained_by = [[] for _ in polys]
    for i, p in enumerate(polys):
        for j, q in enumerate(polys):
            if i == j:
                continue
            if _point_in_poly(p[0], q):
                contained_by[i].append(j)
    for i, p in enumerate(polys):
        depth = len(contained_by[i])
        if depth % 2 == 0:
            outers.append(p)
        else:
            holes.append(p)
    return outers, holes


def _point_in_poly(pt, poly):
    x, y = pt
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-30) + xi):
            inside = True
        j = i
    return inside

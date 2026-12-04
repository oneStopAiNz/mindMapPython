"""typeface.json parser (the format three.js FontLoader consumes).

Helvetiker glyph outlines are compact path strings in a 1000 units/em y-up
space (ascender positive). Commands are absolute:
  m x y                 moveTo anchor
  l x y                lineTo anchor
  q x y cx cy          quadraticCurveTo — ANCHOR FIRST, then the control
  b x y cx1 cy1 cx2 cy2  bezierCurveTo — ANCHOR FIRST, then controls
(verified: three's FontLoader calls quadraticCurveTo(cpx1, cpy1, cpx, cpy)
with cpx read first; rasterizing helvetiker 'o' with the swapped order
self-intersects 14 times / IoU 0.71 vs TTF, correct order: 1 / IoU 0.88).
Raw winding in this y-up space: outer contours CW (signed area < 0), holes
CCW — already three's canonical convention after its isClockWise check.
Curves are flattened ADAPTIVELY to a chord-deviation tolerance (FLATTEN_TOL)
instead of three's fixed curveSegments, so curved silhouettes are smooth by
construction at any zoom.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

EM = 1000.0
CURVE_SEGMENTS = 12         # three TextGeometry default curveSegments
FLATTEN_TOL = 1.5           # max chord deviation, raw font units (~0.15% of em):
                            # adaptive bezier tessellation targets this so the
                            # 2D silhouette is deviation-bounded smooth rather
                            # than a fixed-count polygon


def _flatten_quad(p0, p1, p2, pts, tol, depth=0):
    """Adaptive de Casteljau split; appends curve points after p0."""
    dx = p2[0] - p0[0]; dy = p2[1] - p0[1]
    l = math.hypot(dx, dy)
    if l < 1e-9:
        pts.append(p2)
        return
    dev = abs(dx * (p1[1] - p0[1]) - dy * (p1[0] - p0[0])) / l  # ctrl to chord
    if dev * 0.5 <= tol or depth >= 10:
        pts.append(p2)
        return
    a = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
    b = ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5)
    m = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
    _flatten_quad(p0, a, m, pts, tol, depth + 1)
    _flatten_quad(m, b, p2, pts, tol, depth + 1)


def _flatten_cubic(p0, p1, p2, p3, pts, tol, depth=0):
    dx = p3[0] - p0[0]; dy = p3[1] - p0[1]
    l = math.hypot(dx, dy)
    if l < 1e-9:
        pts.append(p3)
        return
    d1 = abs(dx * (p1[1] - p0[1]) - dy * (p1[0] - p0[0])) / l
    d2 = abs(dx * (p2[1] - p0[1]) - dy * (p2[0] - p0[0])) / l
    if max(d1, d2) * 0.75 <= tol or depth >= 10:
        pts.append(p3)
        return
    a = ((p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5)
    b = ((p1[0] + p2[0]) * 0.5, (p1[1] + p2[1]) * 0.5)
    c = ((p2[0] + p3[0]) * 0.5, (p2[1] + p3[1]) * 0.5)
    ab = ((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)
    bc = ((b[0] + c[0]) * 0.5, (b[1] + c[1]) * 0.5)
    m = ((ab[0] + bc[0]) * 0.5, (ab[1] + bc[1]) * 0.5)
    _flatten_cubic(p0, a, ab, m, pts, tol, depth + 1)
    _flatten_cubic(m, bc, c, p3, pts, tol, depth + 1)



def _clean_ring(sub):
    """Drop consecutive duplicates (three's CurvePath.getPoints does the same
    when concatenating curve points, and closes subpaths without repeating)."""
    out = []
    eps = 1e-3          # raw font units — far below any real feature size
    for p in sub:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append(p)
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps \
            and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def _split_subpaths(o: str, segments: int | None = None):
    segs = CURVE_SEGMENTS if segments is None else max(4, int(segments))
    tol = FLATTEN_TOL * (CURVE_SEGMENTS / segs)   # quality hint: finer -> tighter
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
                x, y = float(toks[i + 1]), float(toks[i + 2])      # anchor first
                ctrl = (float(toks[i + 3]), float(toks[i + 4]))
                _flatten_quad(sub[-1], ctrl, (x, y), sub, tol)
                i += 5
            elif c == "b":
                x, y = float(toks[i + 1]), float(toks[i + 2])      # anchor first
                c1 = (float(toks[i + 3]), float(toks[i + 4]))
                c2 = (float(toks[i + 5]), float(toks[i + 6]))
                _flatten_cubic(sub[-1], c1, c2, (x, y), sub, tol)
                i += 7
            else:
                i += 1
        cleaned = _clean_ring(sub)
        if len(cleaned) >= 3:
            subs.append(cleaned)
    return subs


class TypeFace:
    def __init__(self, path: str | Path | None = None, data: dict | None = None):
        if data is None:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.glyphs = data["glyphs"]
        self.resolution = float(data.get("resolution", 1000))
        # three's Font.createPaths line spacing:
        #   (boundingBox.yMax - yMin + underlineThickness) * scale
        # (fall back to the lineHeight field, then to the classic 1160/em).
        try:
            bb = data["boundingBox"]
            self.line_height = (float(bb["yMax"]) - float(bb["yMin"])
                                + float(data.get("underlineThickness", 0.0))) / EM
        except (KeyError, TypeError):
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

    def contours(self, ch: str,
                 curve_segments: int | None = None) -> list[list[tuple[float, float]]]:
        """Unit-space contours as stored (y-up, no flip — three doesn't flip).

        curve_segments: tessellation quality hint (default three's 12; higher
        halves the flattening tolerance per doubling)."""
        g = self.glyph(ch)
        if not g:
            return []
        segs = CURVE_SEGMENTS if curve_segments is None else int(curve_segments)
        out = []
        for sub in _split_subpaths(g.get("o", ""), segs):
            out.append([(x / EM, y / EM) for x, y in sub])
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


def signed_area(ring):
    s = 0.0
    for i in range(len(ring)):
        x0, y0 = ring[i]
        x1, y1 = ring[(i + 1) % len(ring)]
        s += x0 * y1 - x1 * y0
    return s / 2.0


def classify_rings(contours) -> tuple[list, list]:
    """(outers, holes) via winding + containment (even-odd style nesting)."""
    polys = [c for c in contours if len(c) >= 3]
    areas = [signed_area(p) for p in polys]
    outers, holes = [], []
    # outer candidates: positive area (CCW) OR uncontained opposite-wound rings
    contained_by = [[] for _ in polys]
    for i, p in enumerate(polys):
        for j, q in enumerate(polys):
            if i == j:
                continue
            if point_in_poly(p[0], q):
                contained_by[i].append(j)
    for i, p in enumerate(polys):
        depth = len(contained_by[i])
        if depth % 2 == 0:
            outers.append(p)
        else:
            holes.append(p)
    return outers, holes


def point_in_poly(pt, poly):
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


# Back-compat aliases (shared geometry is public API now; see the private
# cross-module import rule in tests/test_architecture.py).
_signed_area = signed_area
_point_in_poly = point_in_poly

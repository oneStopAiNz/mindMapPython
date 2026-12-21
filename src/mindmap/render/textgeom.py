"""TextGeometry-equivalent: contours -> beveled extrusion with analytic smooth
normals.

Port of three.js ExtrudeGeometry's ring construction for the web app's
parameters (docs/parity-spec.md §2 topic text): font=helvetiker_bold,
size=100 (three default), depth=50, bevelThickness=2, bevelSize=5; the app
later multiplies the MESH by 0.1 and rotates Y by pi (rig per spec §7.9).

Geometry (as three): ring stack bottom -> top = bevelSegments rings with
z=-bt*cos(t*pi/2), offset=bs*sin(t*pi/2); side wall z=0..depth at offset bs;
mirrored top bevel. Offset directions are three's getBevelVec (offset-line
intersection, collinear cases, sqrt(2) spike clamp). Windings normalized to
three's canonical form (outer CW, holes CCW in y-up) so bevel signs are
right for helvetiker data. Multi-line messages stack downward by three's
line-height formula, centered.

Shading (deliberate improvement over the web, and the "elegance" pass):
three's geometry is non-indexed and its computeVertexNormals() therefore
emits flat per-facet normals — the curved side walls and the bevel fillets
read as scalloped bands of facets, which looks jagged. Here every surface
band (wall strip between two consecutive rings) computes its normals
analytically at build time: each ring vertex carries the area-weighted
average of the two adjacent quad normals (CIRCUMFERENTIAL smoothing, so a
light sweeps across the curved walls and fillets as one continuous band),
while vertices are duplicated across band boundaries so the cap rims and
the shoulder edges stay crisp. No welding, no union-find: O(points), fully
vectorized. CONTOUR_SEGMENTS uses adaptive flattening (typeface.py) so the
2D outline is deviation-bounded smooth rather than a fixed-count polygon.
"""

from __future__ import annotations

import math

import numpy as np
from mapbox_earcut import triangulate_float32

from mindmap.render.typeface import (TypeFace, classify_rings, point_in_poly,
                                     signed_area)

SIZE = 100.0           # three TextGeometry default size (web app never overrode it)
HEIGHT = 50.0          # default depth
BEVEL_THICKNESS = 2.0
BEVEL_SIZE = 5.0
BEVEL_SEGMENTS = 3     # three ExtrudeGeometry default; band normals are smoothed anyway


def _bevel_vec(pt, prev, nxt):
    """three.js ExtrudeGeometry.getBevelVec (unit offset, spike-clamped)."""
    v_prev = (pt[0] - prev[0], pt[1] - prev[1])
    v_next = (nxt[0] - pt[0], nxt[1] - pt[1])
    v_prev_lensq = v_prev[0] ** 2 + v_prev[1] ** 2
    collinear0 = v_prev[0] * v_next[1] - v_prev[1] * v_next[0]
    if abs(collinear0) > 2.220446049250313e-16:
        l_prev = math.sqrt(v_prev_lensq)
        l_next = math.sqrt(v_next[0] ** 2 + v_next[1] ** 2)
        ps = (prev[0] - v_prev[1] / l_prev, prev[1] + v_prev[0] / l_prev)
        ns = (nxt[0] - v_next[1] / l_next, nxt[1] + v_next[0] / l_next)
        den = v_prev[0] * v_next[1] - v_prev[1] * v_next[0]
        sf = ((ns[0] - ps[0]) * v_next[1] - (ns[1] - ps[1]) * v_next[0]) / den
        vx = ps[0] + v_prev[0] * sf - pt[0]
        vy = ps[1] + v_prev[1] * sf - pt[1]
        lensq = vx * vx + vy * vy
        if lensq <= 2:
            return (vx, vy)
        shrink = math.sqrt(lensq / 2)
    else:
        EPS = 2.220446049250313e-16
        if v_prev[0] > EPS:
            direction_eq = v_next[0] > EPS
        elif v_prev[0] < -EPS:
            direction_eq = v_next[0] < -EPS
        else:
            direction_eq = math.copysign(1, v_prev[1]) == math.copysign(1, v_next[1])
        if direction_eq:
            vx, vy = -v_prev[1], v_prev[0]
            shrink = math.sqrt(v_prev_lensq)
        else:
            vx, vy = v_prev
            shrink = math.sqrt(v_prev_lensq / 2)
    return (vx / shrink, vy / shrink)


def _ring_movements(ring):
    n = len(ring)
    return [_bevel_vec(ring[i], ring[(i - 1) % n], ring[(i + 1) % n])
            for i in range(n)]


def _offset_ring(ring, movements, amount):
    if amount == 0.0:
        return list(ring)
    return [(p[0] + m[0] * amount, p[1] + m[1] * amount)
            for p, m in zip(ring, movements)]


def _ensure_winding(ring, want_cw: bool):
    """Normalize ring direction (three's canonical: outer CW, hole CCW, y-up)."""
    cw = signed_area(ring) < 0
    return list(reversed(ring)) if cw != want_cw else list(ring)


def _band_chain(rings, zs):
    """Smooth-shaded skin of ONE outline ring across all consecutive levels.

    rings: the same ring (identical point count and winding) offset per bevel
    level, bottom -> top; zs: that level's z. Same math and per-band triangle
    layout as calling _band() on every consecutive pair — each ring vertex
    carries the normalized sum of its two adjacent quad normals (circumferential
    smoothing), bands stay creased at rims — but every numpy op spans the whole
    (levels-1) × points block. A label pays ~40 vectorized calls instead of
    ~500 micro-batches, which is why cold scene paints used to freeze for
    seconds (build_text_mesh was ~180 ms per label, all inside paintGL).

    Returns (position, normal) as (6·n·(L-1), 3) f4, band-major: each band
    emits the [a,b,e] triangles then the [b,c,e] triangles, ring-edge order.
    """
    n = len(rings[0]) if rings else 0
    if len(rings) < 2 or n < 3:
        return np.zeros((0, 3)), np.zeros((0, 3))
    P = np.empty((len(rings), n, 3), "f8")
    P[:, :, :2] = np.asarray(rings, "f8")
    P[:, :, 2] = np.asarray(zs, "f8")[:, None]
    lo, hi = P[:-1], P[1:]
    a = lo                      # vertex i, lower ring
    b = np.roll(lo, 1, axis=1)  # vertex i-1, lower ring
    c = np.roll(hi, 1, axis=1)  # vertex i-1, upper ring
    e = hi                      # vertex i, upper ring
    fn1 = np.cross(b - a, e - a)
    fn2 = np.cross(c - b, e - b)
    fseg = fn1 + fn2
    lf = np.linalg.norm(fseg, axis=2)
    fseg = fseg / np.maximum(lf, 1e-12)[..., None]
    vn = fseg + np.roll(fseg, -1, axis=1)     # segments (i-1,i) and (i,i+1)
    lv = np.linalg.norm(vn, axis=2)
    vi = np.where(lv[..., None] > 1e-12,
                  vn / np.maximum(lv, 1e-12)[..., None], fseg)
    vim = np.roll(vi, 1, axis=1)              # vertex i-1
    pos = np.concatenate([np.stack([a, b, e], axis=2),
                          np.stack([b, c, e], axis=2)], axis=1)
    nor = np.concatenate([np.stack([vi, vim, vi], axis=2),
                          np.stack([vim, vim, vi], axis=2)], axis=1)
    return pos.reshape(-1, 3).astype("f4"), nor.reshape(-1, 3).astype("f4")


class _Glyph:
    """One disconnected glyph component region: outer ring + its holes."""
    __slots__ = ("outer", "holes")

    def __init__(self, outer, holes):
        self.outer = outer
        self.holes = holes


def _glyph_regions(face: TypeFace, line: str, size: float, y0: float) -> list[_Glyph]:
    glyphs: list[_Glyph] = []
    x = 0.0
    for ch in line:
        adv = face.advance(ch) * size
        if not face.is_space(ch):
            outers, holes = classify_rings(face.contours(ch))
            rs = [[(px * size + x, py * size + y0) for px, py in r] for r in outers]
            hs = [[(px * size + x, py * size + y0) for px, py in r] for r in holes]
            per_outer: list[list] = [[] for _ in rs]
            for h in hs:
                owner = None
                for i, r in enumerate(rs):
                    if point_in_poly(h[0], r):
                        owner = i
                        break
                if owner is None and rs:
                    owner = 0
                if owner is not None:
                    per_outer[owner].append(h)
            for i, r in enumerate(rs):
                outer = _ensure_winding(r, want_cw=True)
                inner = [_ensure_winding(hr, want_cw=False)
                         for hr in per_outer[i]]
                glyphs.append(_Glyph(outer, inner))
        x += adv
    return glyphs


def _bevel_levels(bt: float, d: float, bs: float, nseg: int) -> list[tuple[float, float]]:
    """(z, xy-offset) per ring level, bottom -> top; three's loop order."""
    seq: list[tuple[float, float]] = []
    for b in range(nseg):                                   # bottom bevel
        t = b / nseg
        seq.append((-bt * math.cos(t * math.pi / 2),
                    bs * math.sin(t * math.pi / 2)))
    seq.append((0.0, bs))                                   # back shoulder
    seq.append((d, bs))                                     # front shoulder
    for b in range(nseg - 1, -1, -1):                       # top bevel
        t = b / nseg
        seq.append((d + bt * math.cos(t * math.pi / 2),
                    bs * math.sin(t * math.pi / 2)))
    return seq


def build_text_mesh(face: TypeFace, message: str) -> dict | None:
    """{"position": (n,3) f32, "normal": (n,3) f32} in local font units
    (x right, y up, z extrusion, centered x/y), or None when empty."""
    if not message:
        return None
    lines = message.split("\n")
    lh = face.line_height * SIZE
    regions: list[_Glyph] = []
    for li, line in enumerate(lines):
        regions.extend(_glyph_regions(face, line, SIZE, -li * lh))
    if not regions:
        return None

    # center
    allpts = [p for g in regions for p in g.outer]
    cxm = (min(p[0] for p in allpts) + max(p[0] for p in allpts)) / 2
    cym = (min(p[1] for p in allpts) + max(p[1] for p in allpts)) / 2
    for g in regions:
        g.outer = [(x - cxm, y - cym) for x, y in g.outer]
        g.holes = [[(x - cxm, y - cym) for x, y in hr] for hr in g.holes]

    levels = _bevel_levels(BEVEL_THICKNESS, HEIGHT, BEVEL_SIZE, BEVEL_SEGMENTS)

    # per-glyph ring movement vectors, then one ring set per level
    movs = [(_ring_movements(g.outer),
             [_ring_movements(hr) for hr in g.holes]) for g in regions]
    ring_sets = []
    for _, off in levels:
        ring_sets.append([
            _Glyph(_offset_ring(g.outer, mv[0], off),
                   [_offset_ring(hr, m, off) for hr, m in zip(g.holes, mv[1])])
            for g, mv in zip(regions, movs)])

    chunks_p: list[np.ndarray] = []
    chunks_n: list[np.ndarray] = []

    # skin: per ring chain (outer + each hole), all consecutive level bands
    # batched in one _band_chain call (see its docstring for the layout)
    zs = [z for z, _off in levels]
    for gi, g0 in enumerate(ring_sets[0]):
        chains = [[rs[gi].outer for rs in ring_sets]]
        chains += [[rs[gi].holes[hj] for rs in ring_sets]
                   for hj in range(len(g0.holes))]
        for ch in chains:
            p, nr = _band_chain(ch, zs)
            if len(p):
                chunks_p.append(p); chunks_n.append(nr)

    # flat caps on the nominal outline rings (z=-bt, z=depth+bt), crisp ±z
    def cap(level_idx: int):
        z = levels[level_idx][0]
        want_sign = 1.0 if level_idx == len(levels) - 1 else -1.0
        flat = np.array([0.0, 0.0, want_sign], "f4")
        for g in ring_sets[level_idx]:
            rings = [g.outer] + list(g.holes)
            verts: list[float] = []
            for ring in rings:
                for p in ring:
                    verts.extend((p[0], p[1]))
            if len(verts) < 6:
                continue
            ring_ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
            tri = triangulate_float32(np.array(verts, np.float32).reshape(-1, 2),
                                      ring_ends).reshape(-1, 3)
            aa, bb, cc = tri[:, 0], tri[:, 1], tri[:, 2]
            ax = np.take(verts, 2 * aa); ay = np.take(verts, 2 * aa + 1)
            bx = np.take(verts, 2 * bb); by = np.take(verts, 2 * bb + 1)
            cx = np.take(verts, 2 * cc); cy = np.take(verts, 2 * cc + 1)
            areas = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            tri = np.where(areas[:, None] * want_sign < 0, tri[:, ::-1], tri)
            idx = tri.reshape(-1)
            pv = np.column_stack([np.take(verts, 2 * idx),
                                  np.take(verts, 2 * idx + 1),
                                  np.full(len(idx), z)])
            chunks_p.append(pv.astype("f4"))
            chunks_n.append(np.tile(flat, (len(idx), 1)))

    cap(0)
    cap(len(levels) - 1)

    if not chunks_p:
        return None
    pos = np.concatenate(chunks_p, axis=0)
    nor = np.concatenate(chunks_n, axis=0)
    return {"position": pos, "normal": nor}

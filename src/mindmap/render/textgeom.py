"""TextGeometry-equivalent: contours -> triangulated beveled extrusion.

Matches the web app's parameters (docs/parity-spec.md §2 topic text):
font=helvetiker_bold, size=74 (three default, never overridden),
height=50 (default), bevelThickness=2, bevelSize=5, bevelEnabled — all in
raw font units; the app later multiplies the MESH by 0.1 and rotates Y by pi.

Bevel model: flat inset caps at both ends, full-size shoulder rings, straight
wall between — visually equal to three's ExtrudeGeometry at these params.
Triangulation: mapbox_earcut, per glyph component (outer ring + assigned
holes). Multi-line messages stack downward by font lineHeight, centered.
"""

from __future__ import annotations

import numpy as np
from mapbox_earcut import triangulate_float32

from mindmap.render.typeface import TypeFace, classify_rings, _point_in_poly

SIZE = 100.0           # three TextGeometry default size (web app never overrode it)
HEIGHT = 50.0          # default depth
BEVEL_THICKNESS = 2.0
BEVEL_SIZE = 5.0


def _inset(ring, amount, is_outer: bool):
    n = len(ring)
    out = []
    sgn = 1.0 if is_outer else -1.0
    for i in range(n):
        px, py = ring[(i - 1) % n]
        x, y = ring[i]
        nx, ny = ring[(i + 1) % n]
        d1 = (x - px, y - py)
        d2 = (nx - x, ny - y)
        l1 = max((d1[0] ** 2 + d1[1] ** 2) ** 0.5, 1e-9)
        l2 = max((d2[0] ** 2 + d2[1] ** 2) ** 0.5, 1e-9)
        n1 = (-d1[1] / l1, d1[0] / l1)
        n2 = (-d2[1] / l2, d2[0] / l2)
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        bl = max((bx * bx + by * by) ** 0.5, 1e-6)
        bx, by = bx / bl, by / bl
        cos_half = max(bx * n1[0] + by * n1[1], 0.35)
        k = sgn * amount / cos_half
        out.append((x + bx * k, y + by * k))
    return out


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
                    if _point_in_poly(h[0], r):
                        owner = i
                        break
                if owner is None and rs:
                    owner = 0
                if owner is not None:
                    per_outer[owner].append(h)
            for i, r in enumerate(rs):
                glyphs.append(_Glyph(r, per_outer[i]))
        x += adv
    return glyphs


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

    bt, bs, d = BEVEL_THICKNESS, BEVEL_SIZE, HEIGHT
    z_levels = (-bt, 0.0, d, d + bt)

    def inset_regions(amount):
        out = []
        for g in regions:
            out.append(_Glyph(_inset(g.outer, amount, True),
                              [_inset(hr, amount, False) for hr in g.holes]))
        return out

    # level ring sets: inset caps at ±bt, full shoulders at 0 and d
    ring_sets = [inset_regions(bs), regions, regions, inset_regions(bs)]

    positions, normals = [], []

    def tri3(a, b, c):
        ab = np.subtract(b, a)
        ac = np.subtract(c, a)
        n = np.cross(ab, ac)
        ln = np.linalg.norm(n)
        n = n / ln if ln > 1e-9 else np.array([0.0, 0.0, 1.0])
        for v in (a, b, c):
            positions.append(tuple(float(q) for q in v))
            normals.append(tuple(float(q) for q in n))

    # walls
    for lvl in range(3):
        za, zb = z_levels[lvl], z_levels[lvl + 1]
        ra, rb = ring_sets[lvl], ring_sets[lvl + 1]
        for ga, gb in zip(ra, rb):
            for ring_a, ring_b in [(ga.outer, gb.outer)] + list(zip(ga.holes, gb.holes)):
                npts = len(ring_a)
                for i in range(npts):
                    j = (i + 1) % npts
                    a = (ring_a[i][0], ring_a[i][1], za)
                    b = (ring_a[j][0], ring_a[j][1], za)
                    c = (ring_b[j][0], ring_b[j][1], zb)
                    e = (ring_b[i][0], ring_b[i][1], zb)
                    # ensure wall normal points outward of material (consistent order)
                    tri3(a, b, c)
                    tri3(a, c, e)

    # caps: mapbox-earcut normalizes winding regardless of input order, so we
    # feed canonical rings and FORCE the desired triangle winding per cap:
    #   top cap (z=+): CCW in xy  -> normal +z ; bottom cap: CW -> -z
    def cap(level_idx: int):
        z = z_levels[level_idx]
        want_sign = 1.0 if level_idx == len(z_levels) - 1 else -1.0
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
            a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
            ax = np.take(verts, 2 * a); ay = np.take(verts, 2 * a + 1)
            bx = np.take(verts, 2 * b); by = np.take(verts, 2 * b + 1)
            cx = np.take(verts, 2 * c); cy = np.take(verts, 2 * c + 1)
            areas = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
            tri = np.where(areas[:, None] * want_sign < 0, tri[:, ::-1], tri)
            for aa, bb, cc in tri:
                p_a = (verts[2 * aa], verts[2 * aa + 1], z)
                p_b = (verts[2 * bb], verts[2 * bb + 1], z)
                p_c = (verts[2 * cc], verts[2 * cc + 1], z)
                tri3(p_a, p_b, p_c)

    cap(0)
    cap(3)

    if not positions:
        return None
    pos = np.asarray(positions, dtype="f4")
    nor = np.asarray(normals, dtype="f4")
    if pos.shape[0] % 3:
        pos = pos[: -(pos.shape[0] % 3)]
        nor = nor[: -(nor.shape[0] % 3)]
    return {"position": pos, "normal": nor}

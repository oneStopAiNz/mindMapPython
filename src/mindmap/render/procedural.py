"""Procedural preview meshes: unit cube, wireframe box, link curve, arrow cone.

Qt-free companions to render/gizmo.py and render/widget.py. The app-layer
Viewport builds all of its procedural geometry from these helpers (link
curves, selection wireframes, the filler bake, the link arrow heads).
"""

from __future__ import annotations

import math

import numpy as np

from mindmap.spec_constants import TOPIC


def cube_geometry():
    """Unit cube centered at origin, flat normals, 36 verts."""
    faces = [
        ((0, 0, 1), [(1, -1, 1), (1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, 1, 1), (-1, -1, 1)]),
        ((0, 0, -1), [(-1, -1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
        ((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, 1), (1, 1, -1), (-1, 1, -1)]),
        ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
        ((1, 0, 0), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, -1), (1, 1, 1), (1, -1, 1)]),
        ((-1, 0, 0), [(-1, -1, 1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1), (-1, -1, -1), (-1, 1, -1)]),
    ]
    verts, normals = [], []
    for n, tris in faces:
        for v in tris:
            verts.append([c * 0.5 for c in v])
            normals.append(list(n))
    return np.array(verts, "f4"), np.array(normals, "f4")


def box_edges(scale):
    s = np.array(scale) * 0.5 * 1.04
    pts = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
           (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
             (0, 4), (1, 5), (2, 6), (3, 7)]
    out = []
    for a, b in edges:
        out.append([pts[a][i] * s[i] for i in range(3)])
        out.append([pts[b][i] * s[i] for i in range(3)])
    return np.array(out, "f4")


def catmull(p0, p1, p2, n=TOPIC.link_segments):
    """Points along a Catmull-Rom through 3 controls (like three's curve in web app)."""
    p0, p1, p2 = map(lambda p: np.array(p, "f8"), (p0, p1, p2))
    pts = []
    for i in range(n + 1):
        t = i / n
        # quadratic-style interpolation matching the web midpoint curve
        a = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
        pts.append(a)
    return np.array(pts, "f4")


def link_control(pa, pb, helper=None):
    """Middle control fed to catmull(): the link's stored helper (web
    semantics — the QuadraticBezier control, i.e. chord midpoint + raise),
    or that same default when unpinned."""
    if helper is not None:
        return np.array(helper, "f8")
    mid = (np.asarray(pa, "f8") + np.asarray(pb, "f8")) / 2.0
    mid[1] += TOPIC.link_mid_raise
    return mid


def link_anchor(pa, pb, helper=None):
    """World point the arrow sits ON: the curve's exact midpoint
    P(0.5) = (control + chord-midpoint) / 2. The arrow is always snapped to
    the visible line; pinning/dragging it re-derives the control so the curve
    keeps passing through the arrow (link_control inverse: C = 2M - chord-mid).
    """
    ctrl = link_control(pa, pb, helper)
    return (ctrl + (np.asarray(pa, "f8") + np.asarray(pb, "f8")) / 2.0) / 2.0


def anchor_to_control(anchor, pa, pb):
    """Control point whose quadratic curve passes through `anchor` at t=0.5."""
    cm = (np.asarray(pa, "f8") + np.asarray(pb, "f8")) / 2.0
    return 2.0 * np.asarray(anchor, "f8") - cm


def arrow(dirv, origin, size=1.0):
    """Cone along dirv (like the merged cone+cylinder arrow at scale 5)."""
    dirv = np.array(dirv, "f8")
    dirv = dirv / max(np.linalg.norm(dirv), 1e-6)
    up = np.array([0.0, 0.0, 1.0]) if abs(dirv[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = np.cross(up, dirv); x /= np.linalg.norm(x)
    y = np.cross(dirv, x)
    r, h = 1.0 * size, 2.0 * size
    segs = 10
    verts = []
    tip = dirv * h * 1.75
    for i in range(segs):
        a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
        c0 = x * math.cos(a0) * r + y * math.sin(a0) * r
        c1 = x * math.cos(a1) * r + y * math.sin(a1) * r
        verts += [(c0 + dirv * 0.0).tolist(), (c1 + dirv * 0.0).tolist(), tip.tolist()]
    return np.array(verts, "f4") + np.array(origin, "f4")

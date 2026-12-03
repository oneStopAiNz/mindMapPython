"""Camera-frustum culling math — Gribb–Hartmann planes vs AABBs (vectorized).

Pure numpy; no GL, no Qt. Used to toggle GLB asset visibility per frame:
culled nodes cost zero draw calls and (via the GPU cache policy) zero VRAM.
"""

from __future__ import annotations

import numpy as np


def frustum_planes(mvp: np.ndarray) -> np.ndarray:
    """Six planes (a,b,c,d) from a mathematical clip matrix (clip = M @ p).

    Order: left, right, bottom, top, near, far. Inside test: dot(pl, [p,1]) >= 0
    for points; planes normalized by xyz length.
    """
    M = np.asarray(mvp, "f8")
    r0, r1, r2, r3 = M[0], M[1], M[2], M[3]
    pl = np.stack([r3 + r0, r3 - r0, r3 + r1, r3 - r1, r3 + r2, r3 - r2])
    nrm = np.linalg.norm(pl[:, :3], axis=1, keepdims=True)
    nrm = np.where(nrm < 1e-12, 1.0, nrm)
    return pl / nrm


def aabb_visible(centers, halves, planes) -> np.ndarray:
    """Batch AABB test. centers/halves (n,3), planes (6,4).

    Conservative: an AABB crossing a plane counts as visible (no false culls).
    """
    c = np.asarray(centers, "f8")
    h = np.abs(np.asarray(halves, "f8"))
    if len(c) == 0:
        return np.zeros(0, bool)
    d = c @ planes[:, :3].T + planes[:, 3]          # (n,6) signed distances
    ext = h @ np.abs(planes[:, :3]).T               # (n,6) projected radii
    return np.all(d >= -ext, axis=1)


def bounds_from_parts(parts, transform) -> tuple:
    """World AABB (center, half) from part local bounds * node transform."""
    corners = []
    T = np.asarray(transform, "f8")
    for p in parts:
        mn, mx = np.asarray(p["bbox_min"], "f8"), np.asarray(p["bbox_max"], "f8")
        for i in range(8):
            bit = [(i >> k) & 1 for k in range(3)]
            corners.append([mn[k] if bit[k] == 0 else mx[k] for k in range(3)])
    c8 = np.asarray(corners, "f8")
    w = c8 @ T[:3, :3].T + T[:3, 3]
    mn, mx = w.min(axis=0), w.max(axis=0)
    return ((mx + mn) / 2.0, (mx - mn) / 2.0)

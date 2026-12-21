"""LOD selection for SOG LOD bundles: pure-numpy CPU oracle (plan phase 3, task 2).

Per block (or leaf) the TARGET level is the finest level whose splat density,
``count_level / projected_area_px``, is at or below the target density
(``splat.lod_density``). Density falls as the level gets coarser, so this is the
most detail that stays inside the per-pixel target. Blocks that are visible but
too far for any level to meet the target take the coarsest level.

Hysteresis (plan D5): a block keeps its previous target unless
  * it is too dense: density above ``target * HYSTERESIS`` (+25 %), or
  * a finer level now fits under the target (refine at once).
The band is one-sided on purpose: adjacent levels differ by 2x in splat count,
so a symmetric band narrower than 2x would flip-flop between two levels.

Then the global drawn-splat budget (``splat.lod_budget``) is spent NEAREST FIRST:
every visible block starts at its coarsest level, then the nearest blocks are
raised toward their target one level at a time while budget remains. Far blocks
only get what is left. ``near_full`` lifts the nearest blocks to the finest level
regardless of density, still inside the budget.

The projected area is the screen area of the block's bounding sphere
(radius = half-diagonal of its box). The area is an over-estimate when boxes are
loose, which errs toward coarser levels: that costs picture quality, not frame time.

No Qt, no GL: tests drive it directly (tests/unit/test_sog_lod_select.py).
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

#: +25 % above the target before a block coarsens (matches SPLAT_LOD_BAND)
HYSTERESIS = 1.25


@dataclass(frozen=True)
class Selection:
    levels: np.ndarray       # (n,) int64: chosen level per block, -1 = not drawn
    drawn: int               # total splats drawn
    over_budget: bool        # True when even the coarsest levels exceed the budget


def leaf_bounds(index):
    """(n, 3) min and max of every leaf bound, in the bundle's raw frame."""
    mn = np.array([leaf.bound_min for leaf in index.leaves], "f8")
    mx = np.array([leaf.bound_max for leaf in index.leaves], "f8")
    return mn, mx


def level_counts(index) -> np.ndarray:
    """(n, L) int64 splat count of every leaf at every level; -1 where a leaf
    has no slice at that level."""
    out = np.full((len(index.leaves), index.lod_levels), -1, np.int64)
    for i, leaf in enumerate(index.leaves):
        for lod, ref in leaf.refs.items():
            out[i, lod] = ref.count
    return out


def project_area(centers, half, eye, forward, fov_y_deg: float, vp_h: float):
    """Screen area (px^2) of each box's bounding sphere, its view depth and its
    distance from the eye. ``centers``/``half`` are (n, 3) in world space;
    ``forward`` is the unit view direction. Depth <= 0 means behind the eye (the
    area is then meaningless; the caller must treat such boxes as not visible)."""
    centers = np.asarray(centers, "f8")
    radius = np.linalg.norm(np.asarray(half, "f8"), axis=1)
    rel = centers - np.asarray(eye, "f8")
    depth = rel @ np.asarray(forward, "f8")
    dist = np.linalg.norm(rel, axis=1)
    px_per_unit = (vp_h * 0.5) / np.tan(np.radians(fov_y_deg) * 0.5)
    r_px = radius * px_per_unit / np.maximum(depth, 1e-6)
    return np.pi * r_px * r_px, depth, dist


def box_distance(centers, half, eye):
    """Distance from the eye to the nearest point of each axis-aligned box (0 when
    the eye is inside it). Ranks blocks for full resolution: a big block that
    surrounds the camera is near even when its centre is far."""
    rel = np.abs(np.asarray(centers, "f8") - np.asarray(eye, "f8"))
    gap = np.maximum(rel - np.asarray(half, "f8"), 0.0)
    return np.linalg.norm(gap, axis=1)


def select_levels(counts, area_px, dist, visible, target: float, budget: int,
                  prev=None, near_full: int = 0) -> Selection:
    """Choose one level per block (see module doc). ``counts`` is (n, L) from
    ``level_counts``; ``prev`` is the last frame's levels (-1 = not drawn) or None.
    ``near_full``: the nearest this-many visible blocks get the finest level as
    their target, regardless of density (the budget still applies)."""
    counts = np.asarray(counts, np.int64)
    n, n_levels = counts.shape
    rows = np.arange(n)
    area = np.maximum(np.asarray(area_px, "f8"), 1e-6)
    present = counts >= 0
    dens = np.where(present, counts / area[:, None], np.inf)
    valid = present & (dens <= target)
    finest_ok = np.argmax(valid, axis=1)
    coarsest_ok = (n_levels - 1) - np.argmax(present[:, ::-1], axis=1)
    cand = np.where(valid.any(axis=1), finest_ok, coarsest_ok)
    has_any = present.any(axis=1)

    if prev is None:
        lv = cand
    else:
        p = np.asarray(prev, np.int64)
        has_p = (p >= 0) & (p < n_levels)
        pc = np.clip(p, 0, n_levels - 1)
        dens_p = dens[rows, pc]
        move = ~has_p | (dens_p > target * HYSTERESIS) | (cand < pc)
        lv = np.where(move, cand, pc)

    lv = np.where(np.asarray(visible, bool) & has_any, lv, -1).astype(np.int64)
    drawn = np.flatnonzero(lv >= 0)
    dist = np.asarray(dist, "f8")
    nearest = drawn[np.argsort(dist[drawn], kind="stable")]

    target_lv = lv.copy()
    if near_full > 0:
        k = nearest[:near_full]
        target_lv[k] = np.where(present[k, 0], 0, target_lv[k])

    floor = (n_levels - 1) - np.argmax(present[:, ::-1], axis=1)   # coarsest present
    lv[drawn] = floor[drawn]
    remaining = int(budget) - int(counts[drawn, lv[drawn]].sum())
    over = remaining < 0
    if not over:
        for i in nearest:
            while lv[i] > target_lv[i] and counts[i, lv[i] - 1] >= 0:
                gain = int(counts[i, lv[i] - 1] - counts[i, lv[i]])
                if gain > remaining:
                    break
                remaining -= gain
                lv[i] -= 1
    total = int(counts[drawn, lv[drawn]].sum())
    return Selection(lv, total, over)

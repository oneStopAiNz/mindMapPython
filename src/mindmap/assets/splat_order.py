"""Painter's order for splat blocks (plan phase 4): pure numpy, no Qt, no GL.

Splats are drawn with depth TEST on and depth WRITE off, so the draw order of
blocks decides which block shows in front. Sorting blocks by centre distance is
wrong for large blocks. For two axis-aligned boxes that a plane separates, the
order is exact: the box on the eye's side of the plane is nearer, so it is drawn
later. The order is built from those pairwise facts with a topological sort.

Pairs whose boxes overlap on every axis have no such plane. They keep the
far-to-near centre-distance order, and their count is reported so the caller can
see how far the box order is from exact. (Blocks from the same tree are mostly
disjoint, but the robust boxes overlap at their edges.)
"""

from __future__ import annotations

import numpy as np


def separating_order(lo, hi, eye):
    """Draw order (far first) for n boxes with min ``lo`` and max ``hi`` (n, 3),
    seen from ``eye``. Returns ``(order, ambiguous)``: ``order`` is an (n,) index
    array, ``ambiguous`` the number of box pairs with no separating plane."""
    lo = np.asarray(lo, "f8")
    hi = np.asarray(hi, "f8")
    eye = np.asarray(eye, "f8")
    n = len(lo)
    if n == 0:
        return np.zeros(0, np.intp), 0
    centre = (lo + hi) * 0.5
    far = np.linalg.norm(centre - eye, axis=1)

    below = hi[:, None, :] <= lo[None, :, :]          # i entirely below j on axis k
    eye_on_j = eye[None, None, :] >= lo[None, :, :]   # eye past j's near side
    eye_on_j_low = eye[None, None, :] <= hi[None, :, :]
    before = (below & eye_on_j).any(axis=2)           # i nearer-side rule: i far, drawn first
    before |= (below.transpose(1, 0, 2) & eye_on_j_low).any(axis=2)
    np.fill_diagonal(before, False)
    # two planes that disagree (boxes separated along two axes, the eye on
    # opposite sides of each) leave the pair undetermined: drop both edges
    conflict = before & before.T
    before &= ~conflict
    separated = below.any(axis=2) | below.transpose(1, 0, 2).any(axis=2)
    unsure = ~separated | conflict
    np.fill_diagonal(unsure, False)
    ambiguous = int(np.count_nonzero(np.triu(unsure, 1)))

    indeg = before.sum(axis=0).astype(np.int64)
    done = np.zeros(n, bool)
    order = []
    while not done.all():
        ready = np.flatnonzero(~done & (indeg == 0))
        if ready.size == 0:                            # a cycle of overlapping boxes
            ready = np.flatnonzero(~done)[:1]
        ready = ready[np.argsort(-far[ready], kind="stable")]   # far first within a layer
        order.extend(ready.tolist())
        done[ready] = True
        indeg -= before[ready].sum(axis=0).astype(np.int64)
    return np.asarray(order, np.intp), ambiguous

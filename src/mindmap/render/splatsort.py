"""Splat draw-order sorting (splat plan M2 CPU path / M4 interface).

3DGS blending is back-to-front: every splat's view-space depth must be
sorted and the index list uploaded as the per-instance order buffer of
render/splatgpu.SplatGpu. This module owns the KEY SEMANTICS (depth from
``sort_depths``, far-first uint32 order) shared by the numpy sorter here and
the GL 4.3 compute radix sorter added in M4 — tests assert the compute
output against this oracle.

CPU path cost profile (dev machine): ~15 ms @ 1M splats, ~90 ms @ 5M.
That is why the viewport re-sorts only on camera movement (resort_needed)
and M4 replaces this with a per-frame GPU sort for big captures.
"""

from __future__ import annotations

import numpy as np


def sort_depths(centers, model, view) -> np.ndarray:
    """Positive view-space depth of every splat after the node transform.

    centers (n,3) f4 payload-local; model/view (4,4) mathematical matrices
    (clip = P @ V @ M @ p convention, camera looks along -z_view, so
    depth = -(row2 of view) dot world).
    """
    c = np.asarray(centers, "f8")
    m = np.asarray(model, "f8")
    v = np.asarray(view, "f8")
    w = c @ m[:3, :3].T + m[:3, 3]
    d = -(w @ v[2, :3] + v[2, 3])
    return np.where(np.isfinite(d), d, -1.0)


def sort_order(depths) -> np.ndarray:
    """Far-first uint32 index permutation.

    Quantized to uint16 over the [0, max] range (a splat behind the camera
    clamps to 0 and lands last — drawn last but vertex-culled anyway) then
    counting-sorted via numpy's radix-backed stable argsort: buckets make it
    ~5x faster than an f64 argsort and the quantization error (sub-mm at
    scene scale) is invisible because overlapping splats differ by far more.
    """
    d = np.maximum(np.asarray(depths, "f8"), 0.0)
    hi = float(d.max()) if d.size else 0.0
    if hi <= 0.0:
        return np.arange(d.size, dtype="u4")
    key = np.clip(d * (65535.0 / hi), 0, 65535).astype("u2")
    order = np.argsort(key, kind="stable")[::-1]
    return np.ascontiguousarray(order, dtype="u4")


def resort_needed(vp_now, vp_prev, rtol=1e-4, atol=1e-3) -> bool:
    """Cheap gate: re-sort only when the viewProj actually changed.

    Comparing the full matrix (not just a direction dot) also catches zoom
    and dolly moves, where bucket depths change even under a fixed gaze.
    """
    if vp_prev is None:
        return True
    return bool(not np.allclose(np.asarray(vp_now, "f8"),
                                np.asarray(vp_prev, "f8"),
                                rtol=rtol, atol=atol))

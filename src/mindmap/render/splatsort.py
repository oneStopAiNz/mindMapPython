"""Splat draw-order sorting (splat plan M2 CPU path / M4 interface).

3DGS blending is back-to-front: every splat's view-space depth must be
sorted and the index list uploaded as the per-instance order buffer of
render/splatgpu.SplatGpu. This module owns the KEY SEMANTICS (depth from
``sort_depths``, far-first uint32 order) shared by the numpy sorter here and
the GL 4.3 compute radix sorter added in M4 — tests assert the compute
output against this oracle.

M6 adds the per-frame VISIBILITY test (``visible_mask``): splats behind the
near plane, outside the frustum (their own screen radius allowed for), fainter
than the alpha cut or smaller than a half pixel never reach the blender. Both
sorters drop them from the permutation and leave CULL_SLOT in the tail, so the
vertex program can reject the instance before touching a texture. That is what
makes a 5M capture orbit at frame rate: at a typical viewpoint about half of a
capture is behind the viewer, and those instances stop costing anything.

CPU path cost profile (dev machine): ~15 ms @ 1M splats, ~90 ms @ 5M.
That is why the viewport re-sorts only on camera movement (resort_needed)
and M4 replaces this with a per-frame GPU sort for big captures.
"""

from __future__ import annotations

import numpy as np

#: order-buffer slot written for a splat the camera cannot see. Read back by
#: the vertex program as the signed value -1 (see VERT_SPLAT's first line).
CULL_SLOT = 0xFFFFFFFF


def draw_command(n_instances: int) -> bytes:
    """DrawArraysIndirect record for a TRIANGLE_STRIP quad: count=4 vertices,
    instanceCount=n_instances, first=0, baseInstance=0."""
    return np.array([4, n_instances, 0, 0], "u4").tobytes()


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


def visible_mask(centers, alpha, scale, model, view, mvp, focal_px,
                 viewport_px, alpha_cut=0.008, near=0.05, max_radius=512.0,
                 min_px=0.5, margin=1.0, pad_px=0.0):
    """Bool mask of the splats this camera can actually see — the numpy twin of
    the compute sorter's prep pass, and its test oracle.

    A splat survives when it is in front of `near`, its alpha is at or above
    `alpha_cut`, its own projected radius (2.6 sigma, capped at `max_radius`
    exactly like the quad) still overlaps the frustum, and it covers at least
    `min_px` on screen. The off-axis test expands the clip box by that radius,
    so a big soft splat whose centre sits past the edge but which still covers
    the frame survives: the mask never culls what the eye could notice.

    centers/alpha/scale are payload arrays; model/view/mvp are the same
    mathematical matrices the draw pass uses (clip = mvp @ model @ local)."""
    c = np.asarray(centers, "f8")
    n = len(c)
    if n == 0:
        return np.zeros(0, bool)
    m = np.asarray(model, "f8")
    v = np.asarray(view, "f8")
    vp = np.asarray(mvp, "f8")
    w = c @ m[:3, :3].T + m[:3, 3]
    depth = -(w @ v[2, :3] + v[2, 3])
    clip = w @ vp[:3, :3].T + vp[:3, 3]
    a = np.asarray(alpha, "f8")
    keep = np.isfinite(depth) & (depth > near) & (a >= alpha_cut)
    if not keep.any():
        return np.zeros(n, bool)
    s = np.asarray(scale, "f8")
    col = np.linalg.norm(m[:3, :3], axis=0)             # per-axis world scale
    smax = np.maximum.reduce([s[:, 0] * col[0], s[:, 1] * col[1],
                              s[:, 2] * col[2]])
    focal = float(np.max(focal_px))
    rpx = np.minimum(2.6 * smax * focal / np.maximum(depth, 1e-6),
                     float(max_radius))
    keep &= rpx >= float(min_px)
    # perspective: clip.w == view depth; margin in clip units = 2*rpx/vw * w
    m = float(margin) * rpx + float(pad_px)     # pad_px: stale-sort slack
    mx = depth + 2.0 * m * depth / float(viewport_px[0])
    my = depth + 2.0 * m * depth / float(viewport_px[1])
    keep &= (np.abs(clip[:, 0]) <= mx) & (np.abs(clip[:, 1]) <= my)
    return keep


def sort_order(depths, keep=None) -> np.ndarray:
    """Far-first uint32 index permutation.

    Quantized to uint16 over the [0, max] range (a splat behind the camera
    clamps to 0 and lands last — drawn last but vertex-culled anyway) then
    counting-sorted via numpy's radix-backed stable argsort: buckets make it
    ~5x faster than an f64 argsort and the quantization error (sub-mm at
    scene scale) is invisible because overlapping splats differ by far more.

    With a `keep` mask (visible_mask) only the surviving splats are sorted and
    the rest of the buffer is filled with CULL_SLOT, mirroring the GPU sorter:
    the draw keeps its fixed instance count, the culled ones cost one integer
    compare in the vertex program.
    """
    d = np.asarray(depths, "f8")
    n = d.size
    idx = np.arange(n) if keep is None else np.flatnonzero(np.asarray(keep))
    out = np.full(n, CULL_SLOT, dtype="u4")
    if idx.size == 0:
        return out
    dk = np.maximum(d[idx], 0.0)
    hi = float(dk.max())
    if hi <= 0.0:
        order = idx
    else:
        key = np.clip(dk * (65535.0 / hi), 0, 65535).astype("u2")
        order = idx[np.argsort(key, kind="stable")[::-1]]
    out[:order.size] = order
    return out


def kept_count(order) -> int:
    """How many leading slots of a sort_order() result are real splats."""
    o = np.asarray(order)
    return int(np.count_nonzero(o != CULL_SLOT))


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


def view_resort_needed(view_now, view_prev, depth_scale, angle_deg=1.0,
                       pos_frac=0.01) -> bool:
    """Hysteresis gate for the draw order: re-sort only when the eye has turned
    more than `angle_deg` or moved more than `pos_frac` of `depth_scale` (the
    eye-to-node distance) since the last sort. Depth order only depends on the
    view direction and eye position, so a small orbit step keeps a valid
    order; the cull is padded by the viewport to cover the stale angle."""
    if view_prev is None:
        return True
    a = np.asarray(view_now, "f8")
    b = np.asarray(view_prev, "f8")
    fa, fb = -a[2, :3], -b[2, :3]
    cosang = float(np.dot(fa, fb) / max(np.linalg.norm(fa) * np.linalg.norm(fb),
                                        1e-12))
    if np.degrees(np.arccos(np.clip(cosang, -1.0, 1.0))) > angle_deg:
        return True
    eye_a = -(a[:3, :3].T @ a[:3, 3])
    eye_b = -(b[:3, :3].T @ b[:3, 3])
    return bool(np.linalg.norm(eye_a - eye_b) > pos_frac * max(depth_scale, 1e-6))

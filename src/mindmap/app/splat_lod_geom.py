"""Bundle geometry helpers (split from viewport_splat_refine, module-size rule).

Pure functions mapping a bundle's per-block boxes into the world, and the
per-block LOD/visibility/ranking inputs the refine pass consumes every paint:

    block_boxes          robust (p1-p99) boxes, pivot-shifted, in world space
    block_cull_boxes     PADDED cull boxes (hard bbox + 3 sigma splat reach)
    block_distances      eye distance to each block's true (rotated) box face
    block_priority       centre-of-view x projected-area decode/upload rank
    view_forward         unit view direction out of the look_at matrix
    _ready               per-record GPU residency probe (classic path)

Re-exported through ``viewport_splat_refine`` so every existing import site
(diag boxes, ring overlay, tests, sweep harness) keeps working unchanged.
"""

from __future__ import annotations

import math

import numpy as np

from mindmap.assets.sog_lod_select import box_distance, project_area


def block_boxes(st, model):
    """World centres and half-sizes of every block, from its robust box (the
    coarse record's p1-p99 bounds, pivot-shifted), the same box its draw node
    uses. The tree bounds are far looser (leaf boxes hold many more splats than
    their share of any block) and would over-select and over-cull."""
    A, t = model[:3, :3], model[:3, 3]
    c = (st.box_mn + st.box_mx) * 0.5
    h = (st.box_mx - st.box_mn) * 0.5
    return c @ A.T + t, h @ np.abs(A).T


def block_cull_boxes(st, model):
    """World centres/half-sizes of the PADDED cull boxes (record hard bbox +
    3 sigma splat reach, built in ``viewport_splat_bundle._bundle_shift``).
    Frustum visibility must use these, not the robust boxes: on the coarse
    levels most splats paint outside their p1-p99 centre box, so a box-cull
    there popped whole chunks at the screen edge while their content was still
    on screen (probe on the heavy bundle: 78-100 % of an L6 block's splats
    reach past its robust box). LOD choice stays on the robust box so the
    detail selection does not drift."""
    A, t = model[:3, :3], model[:3, 3]
    mn = st.cull_mn if st.cull_mn is not None else st.box_mn
    mx = st.cull_mx if st.cull_mx is not None else st.box_mx
    c = (mn + mx) * 0.5
    h = (mx - mn) * 0.5
    return c @ A.T + t, h @ np.abs(A).T


def block_distances(st, model, eye):
    """World distance from the eye to each block's true (rotated) box, measured
    in the block's own frame. The world AABB from ``block_boxes`` encloses a
    rotated block and reads up to ~25 % closer than the block at tilted poses,
    which moved blocks to finer levels early. The parent scale is uniform, so
    the local distance times the scale is the exact world distance."""
    A, t = model[:3, :3], model[:3, 3]
    s = float(np.linalg.norm(A[:, 0]))
    R = A / s
    eye_local = (np.asarray(eye, "f8") - t) @ R / s
    c = (st.box_mn + st.box_mx) * 0.5
    h = (st.box_mx - st.box_mn) * 0.5
    return s * box_distance(c, h, eye_local)


def block_priority(centers, halves, eye, fwd, fov_deg: float, vh: float):
    """(n,) decode/upload rank for wanted records: what fills the CENTRE of the
    frame first, what only grazes the screen edge or sits behind the eye last.
    Face distance alone misleads here: the blocks whose box surrounds the eye all
    score 0 whether they are in view or not, so at scene open the six in-flight
    decodes filled up with off-screen shells while the chunk ahead stayed coarse.
    Priority = projected screen area x a Gaussian falloff off the view axis
    (behind the eye the angle exceeds the fov and the factor collapses to ~0)."""
    area, _depth, _d = project_area(centers, halves, eye, fwd, fov_deg, vh)
    area = np.minimum(area, vh * vh * 2.0)    # no block covers more than the screen
    rel = np.asarray(centers, "f8") - np.asarray(eye, "f8")
    fwd = np.asarray(fwd, "f8")
    t = rel @ fwd
    lat = np.linalg.norm(rel - t[:, None] * fwd, axis=1)
    ang = np.where(t > 0.0, np.arctan2(lat, np.maximum(t, 1e-9)), np.pi / 2)
    ang = ang / math.radians(fov_deg)          # 0 = dead centre, >= ~0.5 = off view
    center = np.exp(-(3.0 * ang) ** 2)         # behind the eye: half-turn away
    return np.maximum(area, 1.0) * center


def view_forward(view):
    """Unit view direction: ``look_at`` stores the BACK axis in row 2."""
    fwd = -np.asarray(view, "f8")[2, :3]
    n = float(np.linalg.norm(fwd))
    return fwd / n if n > 1e-9 else fwd


def _ready(gpu, sha) -> bool:
    """Per-record residency (the classic path); atlas draw mode answers this
    through ``SplatAtlasMixin.chunk_ready`` instead."""
    e = gpu.entries.get(sha)
    return e is not None and e["rec"] is not None and bool(getattr(e["rec"], "ready", False))

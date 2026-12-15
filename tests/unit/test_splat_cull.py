"""M6 visibility-cull tests: the numpy oracle's semantics, and the compute
sorter's agreement with it (plus the barrier that makes it repeatable).

The cull is what keeps a multi-million splat capture orbitable: splats behind
the near plane, outside the frustum (their own screen radius allowed for),
below the alpha cut or sub-pixel are dropped from the order buffer, and the
tail is filled with CULL_SLOT so VERT_SPLAT rejects the instance before it
touches a texture.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytest.importorskip("moderngl")

from mindmap.render.matrix import look_at, perspective, trs
from mindmap.render.splatsort import (CULL_SLOT, sort_depths, sort_order,
                                      visible_mask)

CAM = np.array([0.0, 0.0, 10.0])
TARGET = np.zeros(3)
VIEW = look_at(CAM, TARGET)
PROJ = perspective(60.0, 16 / 9, 1.0, 1000.0)
MVP = PROJ @ VIEW
FOCAL = (400.0, 400.0)
VPX = (1600, 900)
MODEL = np.eye(4, dtype="f4")


def _mask(centers, alpha=None, scale=None, **kw):
    n = len(centers)
    alpha = np.broadcast_to(np.asarray(alpha if alpha is not None else 1.0,
                                        "f4"), (n,))
    scale = np.broadcast_to(np.asarray(scale if scale is not None else 0.02,
                                        "f4"), (n, 3))
    opts = dict(alpha_cut=0.008, near=0.05, max_radius=120.0, min_px=0.35,
                margin=2.0)
    opts.update(kw)
    return visible_mask(centers.astype("f4"), alpha, scale, MODEL, VIEW, MVP,
                        FOCAL, VPX, **opts)


def test_behind_camera_and_off_axis_are_dropped():
    z_in_front = np.array([[0.0, 0.0, 5.0]])          # depth 5
    z_behind = np.array([[0.0, 0.0, 20.0]])           # depth -10
    far_right = np.array([[9000.0, 0.0, 5.0]])        # depth 5, way off axis
    assert _mask(z_in_front)[0]
    assert not _mask(z_behind)[0]
    assert not _mask(far_right)[0]


def test_alpha_cut_and_near_plane_match_the_vertex_shader():
    faint = np.array([[0.0, 0.0, 5.0]])
    assert not _mask(faint, alpha=[0.007])[0]        # below the VS cut
    assert _mask(faint, alpha=[0.02])[0]
    at_eye = np.array([[0.0, 0.0, 9.99]])            # depth 0.01 < near 0.05
    assert not _mask(at_eye)[0]


def test_big_splat_just_outside_the_frame_is_kept():
    """The margin must cover the quad, not just the centre: a wide splat whose
    centre sits just past the edge still paints inside the viewport.
    (At depth 5 the view half-width is ~5.1 units, so x=6 is just outside.)"""
    edge = np.array([[6.0, 0.0, 5.0]])
    assert not _mask(edge, scale=[0.002] * 3)[0]      # 0.4 px: nothing to see
    assert _mask(edge, scale=[0.6] * 3)[0]            # radius-capped, overlaps
    # ... and one far enough out is dropped even when huge
    assert not _mask(np.array([[40.0, 0.0, 5.0]]), scale=[0.6] * 3)[0]


def test_subpixel_splats_are_dropped_and_the_knob_is_a_gate():
    tiny = np.array([[0.0, 0.0, 5.0]])               # 2.6*0.001*400/5 = 0.2 px
    assert not _mask(tiny, scale=[0.001] * 3, min_px=0.35)[0]
    assert _mask(tiny, scale=[0.001] * 3, min_px=0.0)[0]


def test_sort_order_packs_survivors_and_pads_the_tail():
    rng = np.random.default_rng(2)
    centers = rng.uniform(-4, 4, (400, 3))
    centers[:, 2] += 6.0                             # all in front of the eye
    keep = np.zeros(400, bool)
    keep[::3] = True                                 # 134 survivors
    order = sort_order(sort_depths(centers, MODEL, VIEW), keep)
    assert order.dtype == "u4" and len(order) == 400
    head = order[:keep.sum()]
    assert np.all(order[keep.sum():] == CULL_SLOT)
    assert sorted(head.tolist()) == sorted(np.flatnonzero(keep).tolist())
    d = sort_depths(centers, MODEL, VIEW)[head]
    tol = (d.max() - d.min()) / 1023.0 + 1e-3
    assert np.all(np.diff(d) <= tol), "head is not far-first"


def test_sort_order_without_a_mask_is_the_old_full_permutation():
    rng = np.random.default_rng(4)
    centers = rng.uniform(-3, 3, (300, 3)).astype("f4")
    order = sort_order(sort_depths(centers, MODEL, VIEW))
    assert sorted(order.tolist()) == list(range(300))


# ------------------------------------------------------------------ GPU side
def _ctx430():
    moderngl = pytest.importorskip("moderngl")
    try:
        ctx = moderngl.create_standalone_context(require=430)
    except Exception:
        pytest.skip("no GL 4.3 compute context available")
    from mindmap.render.splatsort_gpu import GpuSplatSorter
    if not GpuSplatSorter.supported(ctx):
        pytest.skip("driver reports < 4.3")
    return ctx


def _payload(rng, n):
    """A cloud that straddles the camera: in front, behind, far off-axis."""
    c = np.empty((n, 3), "f4")
    g = n // 4
    c[:g] = rng.uniform([-8, -8, -30], [8, 8, -2], (g, 3))
    c[g:2 * g, :2] = rng.uniform(-8, 8, (g, 2))
    c[g:2 * g, 2] = rng.uniform(4, 16, g)             # behind the eye
    c[2 * g:3 * g, 0] = rng.uniform(60, 400, g)       # off to the side
    c[2 * g:3 * g, 1] = rng.uniform(-20, 20, g)
    c[2 * g:3 * g, 2] = rng.uniform(-30, -2, g)
    c[3 * g:] = rng.uniform([-3, -3, -8], [3, 3, -2], (n - 3 * g, 3))
    c += np.array([0.0, 0.0, 10.0], "f4")
    q = np.zeros((n, 4), "f2")
    q[:, 0] = 1.0
    return {"n": n, "center": c, "quat": q, "sh": None, "has_sh": False,
            "color": rng.uniform(0, 1, (n, 3)).astype("f2"),
            "alpha": rng.uniform(0.02, 1.0, n).astype("f4"),
            "scale": np.exp(rng.uniform(-6, -2, (n, 3))).astype("f2")}


@pytest.mark.gpu
def test_gpu_cull_matches_the_numpy_oracle():
    moderngl = pytest.importorskip("moderngl")
    ctx = _ctx430()
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT
    from mindmap.render.splatgpu import SplatGpu
    from mindmap.render.splatsort_gpu import GpuSplatSorter

    pl = _payload(np.random.default_rng(9), 20000)
    rec = SplatGpu(ctx, ctx.program(vertex_shader=VERT_SPLAT,
                                    fragment_shader=FRAG_SPLAT), pl)
    gs = GpuSplatSorter(ctx)
    n = pl["n"]
    dst = ctx.buffer(np.zeros(n, "u4").tobytes())
    cull = {"mvp": MVP @ MODEL, "shape_tex": rec.tex_shape,
            "w_shape": rec.w_shape, "viewport": VPX, "focal": FOCAL,
            "near": 0.05, "alpha_cut": 0.008, "max_radius": 120.0,
            "min_px": 0.35, "margin": 2.0}
    gs.sort_into(n, rec.tex_core, rec.w_core, MODEL, VIEW, dst, cull)
    got = np.frombuffer(dst.read(), "u4", count=n).copy()
    keep = visible_mask(pl["center"], pl["alpha"], pl["scale"], MODEL, VIEW,
                        MVP, FOCAL, VPX, alpha_cut=0.008, near=0.05,
                        max_radius=120.0, min_px=0.35, margin=2.0)
    m = int(keep.sum())
    assert 0 < m < n, "the fixture must exercise both sides of the test"
    assert int((got != CULL_SLOT).sum()) == m
    assert set(got[:m].tolist()) == set(np.flatnonzero(keep).tolist())
    assert np.all(got[m:] == CULL_SLOT)
    d = sort_depths(pl["center"], MODEL, VIEW)[got[:m]]
    tol = (d.max() - d.min()) / 1023.0 + 1e-3
    assert np.all(np.diff(d) <= tol)
    rec.release()
    gs.release()
    dst.release()
    ctx.release()


@pytest.mark.gpu
def test_gpu_cull_is_repeatable_without_a_cpu_sync():
    """Regression for the dispatch barrier: without glMemoryBarrier the scan
    read a half-written histogram and the scatter silently lost a third of the
    splats — and it only showed up from the SECOND sort onwards."""
    import moderngl
    ctx = _ctx430()
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT
    from mindmap.render.splatgpu import SplatGpu
    from mindmap.render.splatsort_gpu import GpuSplatSorter

    pl = _payload(np.random.default_rng(1), 30000)
    rec = SplatGpu(ctx, ctx.program(vertex_shader=VERT_SPLAT,
                                    fragment_shader=FRAG_SPLAT), pl)
    gs = GpuSplatSorter(ctx)
    n = pl["n"]
    dst = ctx.buffer(np.zeros(n, "u4").tobytes())
    no_cull = dict(cull=None)
    cull = {"mvp": MVP @ MODEL, "shape_tex": rec.tex_shape,
            "w_shape": rec.w_shape, "viewport": VPX, "focal": FOCAL,
            "near": 0.05, "alpha_cut": 0.008, "max_radius": 120.0,
            "min_px": 0.35, "margin": 2.0}
    for trial in range(12):
        gs.sort_into(n, rec.tex_core, rec.w_core, MODEL, VIEW, dst, **no_cull)
        full = np.frombuffer(dst.read(), "u4", count=n).copy()
        assert sorted(full.tolist()) == list(range(n)), f"trial {trial}"
        gs.sort_into(n, rec.tex_core, rec.w_core, MODEL, VIEW, dst, cull)
        got = np.frombuffer(dst.read(), "u4", count=n).copy()
        m = int((got != CULL_SLOT).sum())
        assert len(np.unique(got[:m])) == m, f"cull trial {trial} lost splats"
        assert np.all(got[m:] == CULL_SLOT)
    rec.release()
    gs.release()
    dst.release()
    ctx.release()

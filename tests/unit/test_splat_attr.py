"""F3 attribute pre-pass tests: the compute prep dispatch's packed draw
attributes must agree with the numpy oracle (render/splatattr.attr_cpu), and
the slim VERT_SPLAT_ATTR must rasterise the same picture as the fat VERT_SPLAT
whose maths it replaces. Plus the F1 KeptRing readback contract.

All GPU gates run only on a GL 4.3 context (the pre-pass is compute); the
ring's semantics (one-sort-stale survivor count) are pinned against the
visible_mask oracle from test_splat_cull.py's fixtures.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytestmark = pytest.mark.gpu
pytest.importorskip("moderngl")

from mindmap.render.matrix import look_at, perspective, trs
from mindmap.render.splatattr import TEX_ATTR
from mindmap.render.splatsort import CULL_SLOT, visible_mask

EYE = np.array([0.0, 2.0, 9.0])
VIEW = look_at(EYE, np.array([0.0, 0.0, 0.0]))
PROJ = perspective(60.0, 16 / 9, 1.0, 100.0)
MVP = PROJ @ VIEW
# the pre-pass and the draw MUST agree on focal/viewport (conic scales with
# focal, the ndc offset with viewport) — same constants everywhere here.
FOCAL = (300.0, 300.0)
VPX = (640, 480)
MODEL = trs(position=(0.3, -0.2, 0.5), rotation_euler=(0.1, 0.4, 0.2),
            scale=(1.3, 1.1, 0.9))
MAXR = 120.0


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


def _payload(rng, n, with_sh=True):
    c = rng.uniform(-4, 4, (n, 3)).astype("f4")
    q = rng.normal(size=(n, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    return {"n": n, "has_sh": bool(with_sh), "center": c, "quat": q.astype("f2"),
            "scale": np.exp(rng.uniform(-6, -3, (n, 3))).astype("f2"),
            "color": rng.uniform(-0.5, 1.5, (n, 3)).astype("f2"),
            "alpha": rng.uniform(0.02, 1.0, n).astype("f4"),
            "sh": (rng.uniform(-1, 1, (n, 45)).astype("f2") if with_sh
                   else None)}


def _params(rec, ctx, model=MODEL, with_sh=True):
    """cull+attr bundle exactly as viewport_splats.splat_cull_params builds it."""
    M = np.asarray(model, "f8")
    it = np.transpose(np.linalg.inv(M[:3, :3])).astype("f4")
    attr = rec.ensure_attr()
    return {"mvp": MVP @ M, "shape_tex": rec.tex_shape, "w_shape": rec.w_shape,
            "viewport": VPX, "focal": FOCAL, "near": 0.05, "alpha_cut": 0.008,
            "max_radius": MAXR, "min_px": 0.35, "margin": 2.0,
            "attr": attr, "w_attr": rec.w_attr,
            "model": np.asarray(model, "f4"), "model_it": it,
            "sh_tex": rec.tex_sh, "w_sh": rec.w_sh, "has_sh": with_sh,
            "cam_pos": tuple(float(v) for v in EYE)}


@pytest.fixture()
def sorted_attr():
    """One 6k-splat capture sorted with the attr pre-pass; yields the record,
    sorter, raw attr rows (n,4,4) and the numpy oracle for comparison."""
    moderngl = pytest.importorskip("moderngl")
    ctx = _ctx430()
    from mindmap.app.shaders import FRAG_SPLAT, VERT_SPLAT, VERT_SPLAT_ATTR
    from mindmap.render.splatgpu import SplatGpu
    from mindmap.render.splatsort_gpu import GpuSplatSorter

    rng = np.random.default_rng(11)
    pl = _payload(rng, 6000)
    prog = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    pa = ctx.program(vertex_shader=VERT_SPLAT_ATTR, fragment_shader=FRAG_SPLAT)
    pa["u_tex_attr"].value = 0
    rec = SplatGpu(ctx, prog, pl, prog_attr=pa)
    gs = GpuSplatSorter(ctx)
    params = _params(rec, ctx)
    gs.sort_into(pl["n"], rec.tex_core, rec.w_core, MODEL, VIEW,
                 rec.buf_order, params)
    ctx.finish()
    raw = np.frombuffer(rec.tex_attr.read(), "f4")
    from mindmap.render.splatattr import unpack_rows
    texels = raw.reshape(rec.rows_attr, rec.w_attr, 4).reshape(-1, 4)
    attrs = unpack_rows(texels[:pl["n"] * TEX_ATTR].reshape(pl["n"], 2, 4))
    order = np.frombuffer(rec.buf_order.read(), "u4", count=pl["n"])
    yield ctx, rec, gs, params, attrs, order, pl
    rec.release()
    gs.release()
    ctx.release()


def test_attr_texture_matches_the_numpy_oracle(sorted_attr):
    from mindmap.render.splatattr import attr_cpu

    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    assert ctx.error == "GL_NO_ERROR"
    a_cpu, keep = attr_cpu(pl, MODEL, VIEW, MVP, FOCAL, VPX, EYE,
                           max_radius=MAXR)
    kept = int((order != CULL_SLOT).sum())
    assert 0 < kept == int(keep.sum())          # same survivor set
    m = kept
    assert np.all(order[m:] == CULL_SLOT)       # tail is sentinel
    idx = np.flatnonzero(keep)
    for k in (0, 1, 3):
        g = attrs[idx, k].astype("f8")
        c = a_cpu[idx, k].astype("f8")
        # conic entries scale like 1/det -> compare with a generous relative
        # band; positions/colours/fog are the visually meaningful fields.
        assert np.allclose(g, c, rtol=2e-2, atol=2e-2), (
            f"attr texel {k}: worst |d| = {np.abs(g - c).max()}")
    # row 2 is (e1, e2, theta, 0): the quad SHAPE — the two eigen-offset
    # magnitudes — is what the raster depends on. The EIGEN DIRECTION is
    # ill-conditioned for near-circular splats (e1 ~ e2: an f32/f64 ULP
    # swaps which branch picks the axis), and in the angle form that shows
    # up as theta drift — physically irrelevant (the same ellipse), so the
    # oracle check stays on the magnitudes, as the vector form's hypot
    # check was.
    g2 = attrs[idx, 2].astype("f8")
    c2 = a_cpu[idx, 2].astype("f8")
    assert np.allclose(g2[:, :2], c2[:, :2], rtol=2e-2, atol=2e-2), (
        f"quad radii differ: worst |d| = {np.abs(g2[:, :2] - c2[:, :2]).max()}")


def test_kept_slots_and_sentinels_agree_with_the_pack(sorted_attr):
    """Word t1.y carries (conic c | alpha) as an f16 pair: alpha must equal
    the core texture's alpha channel quantized to half — the one attr field
    with an independent source."""
    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    from mindmap.render.splatattr import _h16
    head = order[order != CULL_SLOT]
    alpha_gpu = attrs[head, 1, 3]
    assert np.allclose(alpha_gpu, _h16(pl["alpha"][head].astype("f4")),
                       rtol=0, atol=0), "alpha must land on its GPU f16 quantum"


def test_attr_render_matches_the_fat_vertex_program(sorted_attr):
    """The whole point of F3: same pixels, cheaper vertex stage. Both draws
    hit identical FBOs (single colour + depth attachment, like the RT)."""
    import moderngl
    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    n = pl["n"]

    def render(slim):
        col = ctx.texture((640, 480), 4)
        dep = ctx.depth_texture((640, 480))
        fbo = ctx.framebuffer(color_attachments=[col], depth_attachment=dep)
        fbo.use()
        ctx.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST)
        rec.draw(VIEW, MVP, MODEL, (640, 480), (300.0, 300.0), EYE,
                 max_radius=MAXR, attr=slim)
        arr = np.frombuffer(col.read(), np.uint8).reshape(480, 640, 4)
        fbo.release()
        col.release()
        dep.release()
        return arr

    fat = render(False)
    rec._attr_valid = True
    slim = render(True)
    assert ctx.error == "GL_NO_ERROR"
    d = np.abs(fat.astype("f8") - slim.astype("f8"))
    # SH-3 colours blend over 16 texels of half-f data; a handful of boundary
    # pixels may flip a quantum, the cloud may not change shape.
    assert float(d.mean()) < 1.5, f"mean |diff| {d.mean()}"
    assert int((d.max(axis=2) > 16).sum()) < 640 * 480 // 50, \
        "too many pixels moved between the fat and the slim program"


def test_slim_depth_matches_fat_at_opaque_boundary(sorted_attr):
    """Composite-boundary regression (user report 2026-12-19): the packed
    attr row must carry z_ndc as FULL f32. With an f16 depth the splat-vs-
    occluder depth test flips over tens of world units, and the seam with
    GLB geometry shimmered while moving. Method: write an opaque plane at
    the median splat ndc.z, composite the splats over it with DEPTH_TEST on
    via fat and slim, and demand the same occlusion winners."""
    import moderngl
    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    zq = float(np.median(attrs[:, 0, 2][attrs[:, 0, 2] != 0.0]))

    quad = ctx.program(
        vertex_shader="""#version 330
in vec2 in_p;
void main() { gl_Position = vec4(in_p * 0.9, %s, 1.0); }""" % ("%.7f" % zq),
        fragment_shader="""#version 330
out vec4 fragC;
void main() { fragC = vec4(1.0, 1.0, 1.0, 1.0); }""")
    vbo = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
    qvao = ctx.simple_vertex_array(quad, vbo, "in_p")

    def comp(slim):
        col = ctx.texture((640, 480), 4)
        dep = ctx.depth_texture((640, 480))
        fbo = ctx.framebuffer(color_attachments=[col], depth_attachment=dep)
        fbo.use()
        ctx.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST)
        ctx.disable(moderngl.BLEND)        # default depth func is LESS
        qvao.render(moderngl.TRIANGLE_STRIP)
        rec._attr_valid = True if slim else False
        rec.draw(VIEW, MVP, MODEL, (640, 480), (300.0, 300.0), EYE,
                 max_radius=MAXR, attr=slim)
        arr = np.frombuffer(col.read(), np.uint8).reshape(480, 640, 4)
        fbo.release()
        col.release()
        dep.release()
        return arr

    fat = comp(False)
    slim = comp(True)
    assert ctx.error == "GL_NO_ERROR"
    # occluded = pure white quad pixel survived the splat composite
    occ_f = (fat[..., 0] >= 250) & (fat[..., 3] >= 250)
    occ_s = (slim[..., 0] >= 250) & (slim[..., 3] >= 250)
    flips = int((occ_f != occ_s).sum())
    covered = int(occ_f.sum() + (~occ_f & (fat[..., 3] > 0)).sum())
    assert flips < max(64, covered // 400), (
        f"composite-boundary flips: {flips} px of {covered} "
        "(packed z_ndc must stay f32 — see splatattr PREP_ATTR_BODY)")


def test_garbage_attr_rows_never_rasterize(sorted_attr):
    """TDR safety net (2026-12-19): an attr row holding garbage bits — what
    uninitialized or stale texture memory yields, e.g. half-pair (inf,inf)
    for the quad radii — must draw NOTHING, not a screen-filling quad.
    A single such quad cascading across survivors is the fill-rate hang
    that produced the driver resets; this test pins the vertex reject."""
    import moderngl
    from mindmap.render.splatsort import draw_command
    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    data = np.frombuffer(rec.tex_attr.read(), "f4").reshape(-1, 4).copy()
    inf = np.inf
    for i in range(64):                       # t1 words: (a,b,c,alpha) halves
        data[i * 2 + 1] = [inf, inf, inf, 0.0]  # -> inf radii / garbage unpack
    rec.tex_attr.write(np.ascontiguousarray(data).tobytes())
    rec.buf_order.write(np.arange(64, dtype="u4").tobytes())
    rec.buf_cmd.write(draw_command(64))
    rec._attr_valid = True
    col = ctx.texture((640, 480), 4)
    dep = ctx.depth_texture((640, 480))
    fbo = ctx.framebuffer(color_attachments=[col], depth_attachment=dep)
    fbo.use()
    ctx.clear(0.0, 0.0, 0.0, 0.0)
    ctx.enable(moderngl.DEPTH_TEST)
    rec.draw(VIEW, MVP, MODEL, (640, 480), (300.0, 300.0), EYE,
             max_radius=MAXR, attr=True)
    arr = np.frombuffer(col.read(), np.uint8).reshape(480, 640, 4)
    fbo.release()
    col.release()
    dep.release()
    assert ctx.error == "GL_NO_ERROR"
    assert int(arr.max()) == 0, (
        f"garbage attr rows rasterized (max byte {arr.max()}) — the vertex-"
        " shader non-finite/huge-extent guard must reject them")


def test_ensure_attr_zero_fills_and_survives_failed_growth():
    """ensure_attr (2026-12-19 TDR guard): (a) a fresh/grown attr texture is
    zero-filled, so a stale row index reads (0,0,0,0) -> invisible degenerate
    quad, never uninitialized garbage; (b) a growth whose allocation FAILS
    keeps the previous texture usable (allocate-before-release)."""
    moderngl = pytest.importorskip("moderngl")
    try:
        ctx = moderngl.create_standalone_context(require=430)
    except Exception:
        pytest.skip("no GL 4.3 compute context available")
    from mindmap.render.splatatlas_gpu import SplatAtlasGpu
    atlas = SplatAtlasGpu(ctx, capacity=4096, sh_degree=1)
    tex = atlas.ensure_attr(600)
    assert tex is not None and atlas.attr_rows == 600
    raw = np.frombuffer(ctx.framebuffer(
        color_attachments=[atlas.tex_attr]).read(components=4, dtype="f4"),
        "f4")
    assert not raw.any(), "fresh attr texture not zero-filled"
    old = atlas.tex_attr
    big = atlas.ensure_attr(1_500_000_000)   # 48 GB: allocation must fail
    assert big is old, "failed growth must keep the previous texture"
    assert atlas.attr_rows == 600 and atlas.attr_err
    grew = atlas.ensure_attr(100_000)
    assert grew is not None and grew is not old and atlas.attr_rows == 100_000
    raw2 = np.frombuffer(ctx.framebuffer(
        color_attachments=[grew]).read(components=4, dtype="f4"), "f4")
    assert not raw2.any(), "grown attr texture not zero-filled"
    atlas.release()
    ctx.release()


def test_indirect_count_is_the_sort_survivor_count(sorted_attr):
    """Step 1 contract: the scan pass writes the survivor count into the draw
    command's instanceCount (GPU-side, no readback), and a static camera
    reproduces it exactly."""
    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    n = pl["n"]
    m_now = int((order != CULL_SLOT).sum())

    def instance_count():
        return int(np.frombuffer(rec.buf_cmd.read(), "u4", count=4)[1])

    gs.sort_into(n, rec.tex_core, rec.w_core, MODEL, VIEW, rec.buf_order,
                 params, indirect=rec.buf_cmd)
    assert instance_count() == m_now
    gs.sort_into(n, rec.tex_core, rec.w_core, MODEL, VIEW, rec.buf_order,
                 params, indirect=rec.buf_cmd)
    assert instance_count() == m_now, "static camera: counts must be stable"


def test_min_px_gate_changes_the_survivor_count(sorted_attr):
    """F2 sanity at the sorter level: the min_px knob is the prep shader's
    u_min_px — raising it must shrink the head, verified against the oracle."""
    ctx, rec, gs, params, attrs, order, pl = sorted_attr
    from mindmap.render.splatsort import sort_depths, sort_order
    n = pl["n"]
    tight = dict(params, min_px=4.0)
    gs.sort_into(n, rec.tex_core, rec.w_core, MODEL, VIEW, rec.buf_order,
                 tight)
    got = np.frombuffer(rec.buf_order.read(), "u4", count=n)
    m = int((got != CULL_SLOT).sum())
    expect = visible_mask(pl["center"], pl["alpha"], pl["scale"], MODEL, VIEW,
                          MVP, FOCAL, VPX, alpha_cut=0.008, near=0.05,
                          max_radius=MAXR, min_px=4.0, margin=2.0)
    assert m == int(expect.sum())
    assert m < int((order != CULL_SLOT).sum()), "tighter gate must drop splats"

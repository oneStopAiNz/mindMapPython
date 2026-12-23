"""P6 stochastic renderer GPU gates (experimental, opt-in).

- compact_only (sort-free compaction) keeps the SAME survivor set/count as the
  full dense sort, writes the identity order, and bakes the attr rows;
- the stochastic programs compile and a render accumulates coverage into history
  without GL errors (the convergence-vs-sorted SSIM gate is a manual/probe step,
  plan P6.2).
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytestmark = pytest.mark.gpu
pytest.importorskip("moderngl")

from mindmap.render.splatattr import TEX_ATTR
from tests.unit.test_splat_sort_dense import _ctx430, _setup, _read_ic


def test_compact_only_matches_dense_survivors_and_identity_order():
    ctx = _ctx430()
    from mindmap.render.splatsort import draw_command
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 5000
    pl, core, shape, model, view, mvp, cull = _setup(ctx, n)
    rows = 8192
    attr = ctx.texture((16, rows * TEX_ATTR // 16), 4, dtype="f4")
    live = ctx.buffer(np.full(-(-n // 32), 0xFFFFFFFF, "u4").tobytes())
    dst = ctx.buffer(reserve=n * 4)
    cmd = ctx.buffer(draw_command(0))
    gs = GpuDenseSorter(ctx)
    gs.sort_dense(n, core, n, model, view, dst, cull, indirect=cmd,
                  live=live, attr_tex=attr, w_attr=16, rows=rows)
    m_sorted = _read_ic(ctx, cmd)
    gs.compact_only(n, core, n, model, view, dst, cull, indirect=cmd,
                    live=live, attr_tex=attr, w_attr=16, rows=rows, capacity=n)
    m_compact = _read_ic(ctx, cmd)
    assert m_compact == m_sorted == n, "sort-free count must equal the dense sort"
    order = np.frombuffer(dst.read(), "u4", count=m_compact)
    assert np.array_equal(order, np.arange(m_compact)), "order must be identity"
    assert ctx.error == "GL_NO_ERROR"
    gs.release()
    ctx.release()


def test_stochastic_programs_compile_and_render_accumulates():
    ctx = _ctx430()
    import moderngl
    from mindmap.render.splatstoch import StochRenderer
    from mindmap.render.splatshaders import VERT_SPLAT, FRAG_SPLAT, VERT_SPLAT_ATTR
    from mindmap.render.splatgpu import SplatGpu
    from mindmap.render.splatsort_dense import GpuDenseSorter
    from mindmap.render.splatsort import draw_command
    from tests.unit.test_splat_attr import _payload, _params, MODEL, VIEW, MVP, FOCAL, VPX, EYE

    rng = np.random.default_rng(7)
    pl = _payload(rng, 3000)
    prog = ctx.program(vertex_shader=VERT_SPLAT, fragment_shader=FRAG_SPLAT)
    pa = ctx.program(vertex_shader=VERT_SPLAT_ATTR, fragment_shader=FRAG_SPLAT)
    pa["u_tex_attr"].value = 0
    rec = SplatGpu(ctx, prog, pl, prog_attr=pa)
    gs = GpuDenseSorter(ctx)
    params = _params(rec, ctx)
    attr = rec.ensure_attr()
    live = ctx.buffer(np.full(-(-pl["n"] // 32), 0xFFFFFFFF, "u4").tobytes())
    gs.compact_only(pl["n"], rec.tex_core, rec.w_core, MODEL, VIEW, rec.buf_order,
                    params, indirect=rec.buf_cmd, live=live, attr_tex=attr,
                    w_attr=rec.w_attr, rows=rec.rows_attr, capacity=pl["n"])

    # minimal scene RT (colour + coverage + depth), like viewport_postfx
    w, h = 640, 480
    rt_tex = ctx.texture((w, h), 4)
    cov_tex = ctx.texture((w, h), 1, dtype="f1")
    depth_tex = ctx.depth_texture((w, h))
    rt_fbo = ctx.framebuffer(color_attachments=[rt_tex, cov_tex],
                             depth_attachment=depth_tex)
    rt_fbo.use()
    ctx.clear(0.1, 0.1, 0.1, 1.0, depth=1.0)

    # build an AtlasDraw-like object exposing corners/buf_order/buf_cmd/fade_uniform
    from mindmap.render.splatatlas_gpu import AtlasDraw
    draw = AtlasDraw(ctx, prog, pl["n"], prog_attr=pa)
    # reuse the record's order/cmd buffers for the draw object
    draw.buf_order = rec.buf_order
    draw.buf_cmd = rec.buf_cmd

    class _VP:
        fog_enabled = True
        _rt_tex = rt_tex
        _rt_fbo = rt_fbo
        _rt_depth_tex = depth_tex
        asset_stats = {}

    sr = StochRenderer(ctx, rest_samples=16, move_samples=4)
    for _ in range(8):
        sr.render(_VP(), draw, rec, VIEW, MVP, MODEL, w, h, FOCAL[0], EYE,
                  True, (1.0, 1.0, 1.0, 1.0), [])
    assert ctx.error == "GL_NO_ERROR"
    hist = np.frombuffer(sr.hist_fbo.read(components=4, dtype="f4"), "f4")
    assert hist.any(), "history accumulated no coverage"
    sr.release()
    rec.release()
    gs.release()
    ctx.release()
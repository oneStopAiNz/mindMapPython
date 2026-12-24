"""Dense survivor-sort chain (P1.5/P2, redesignSplatRender.md) on GL 4.3.

The dense contract, checked against numpy oracles:
- the gather count lands in the indirect command's instanceCount;
- the order buffer [0, m) is a permutation of the claimed attribute rows;
- walking the order and reading each row's z_ndc (word t0.z, exact f32,
  monotonic in view depth) yields far-first depths equal to the CPU
  oracle's ordering;
- attribute rows carry the baked clip data for SURVIVORS (rows are dense:
  exactly [0, m) claimed, no gaps);
- survivors beyond `rows` capacity are dropped, count stays exact.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytestmark = pytest.mark.gpu
pytest.importorskip("moderngl")

from mindmap.render.splatattr import TEX_ATTR, unpack_rows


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


def _setup(ctx, n, seed=5):
    """Core/shape textures + a permissive cull bundle (nothing culled)."""
    from mindmap.render.matrix import look_at, perspective, trs
    from mindmap.render.splatpack import pack_shape
    rng = np.random.default_rng(seed)
    centers = rng.uniform(-2.0, 2.0, (n, 3)).astype("f4")
    packed = np.zeros((n, 4), "f4")
    packed[:, :3] = centers
    packed[:, 3] = 1.0
    core = ctx.texture((n, 1), 4, dtype="f4")
    core.write(packed.tobytes())
    pl = {"n": n, "has_sh": False, "center": centers, "alpha": packed[:, 3],
          "quat": np.tile(np.array([1, 0, 0, 0], "f2"), (n, 1)),
          "scale": np.exp(rng.uniform(-4, -2, (n, 3))).astype("f2"),
          "color": rng.uniform(0, 1, (n, 3)).astype("f2")}
    sh_bytes = pack_shape(pl).reshape(-1, 4)
    shape = ctx.texture((len(sh_bytes), 1), 4, dtype="f2")
    shape.write(np.ascontiguousarray(sh_bytes).tobytes())
    model = trs(position=(0.3, 0.1, 0.2), rotation_euler=(0.1, 0.4, 0.2),
                scale=(1.5, 1.5, 1.5))
    view = look_at(np.array([2.0, 3.0, 9.0]), np.zeros(3))
    proj = perspective(60.0, 1.6, 0.05, 200.0)
    mvp = proj @ view @ model               # the production bundle: mvp @ M
    A = np.asarray(model, "f8")[:3, :3]
    it = np.transpose(np.linalg.inv(A)).astype("f4")
    cull = {"mvp": mvp, "shape_tex": shape, "w_shape": len(sh_bytes),
            "viewport": (1280, 760), "focal": (900.0, 900.0),
            "near": 0.05, "alpha_cut": 0.008,
            "max_radius": 512.0, "min_px": 0.0,      # keep everything
            "margin": 40.0, "pad_px": 20000.0,        # frustum wide open
            "sh_stride": 1, "sh_degree": 0,
            "model": np.asarray(model, "f4"), "model_it": it,
            "sh_tex": core, "w_sh": n, "has_sh": False,
            "cam_pos": (2.0, 3.0, 9.0)}
    return pl, core, shape, model, view, mvp, cull


def _read_ic(ctx, cmd):
    return int(np.frombuffer(cmd.read(size=4, offset=4), "u4")[0])


def test_dense_order_is_far_first_permutation_of_rows():
    ctx = _ctx430()
    from mindmap.render.matrix import look_at, perspective
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 6000
    pl, core, shape, model, view, mvp, cull = _setup(ctx, n)
    rows = 8192
    attr = ctx.texture((16, rows * TEX_ATTR // 16), 4, dtype="f4")
    dst = ctx.buffer(reserve=n * 4)
    live = ctx.buffer(np.full(-(-n // 32), 0xFFFFFFFF, "u4").tobytes())
    from mindmap.render.splatsort import draw_command
    cmd = ctx.buffer(draw_command(0))
    gs = GpuDenseSorter(ctx)
    gs.sort_dense(n, core, n, model, view, dst, cull, indirect=cmd,
                  live=live, attr_tex=attr, w_attr=16, rows=rows)
    m = _read_ic(ctx, cmd)
    assert m == n, f"count {m} != {n} (nothing should be culled)"
    order = np.frombuffer(dst.read(), "u4", count=m)
    assert sorted(order.tolist()) == list(range(m)), "rows not a permutation"
    # depths via the baked z_ndc (exact f32 in t0.z, monotonic in view depth)
    fbo = ctx.framebuffer(color_attachments=[attr])
    dec = unpack_rows(np.frombuffer(fbo.read(components=4, dtype="f4"),
                                    "f4").reshape(-1, 2, 4))
    fbo.release()
    d = dec[order, 0, 2].astype("f8")
    assert np.all(np.diff(d) <= 1e-3), "order not far-first by baked depth"
    # oracle cross-check: the drawn z-sequence IS the far-first ordering of
    # the CPU-projected depths (P2.2: 0 order violations over the survivor set)
    cp = np.concatenate([np.asarray(pl["center"], "f8"),
                         np.ones((n, 1), "f8")], 1) @ np.asarray(mvp, "f8").T
    z = cp[:, 2] / cp[:, 3]
    assert np.allclose(d, np.sort(z)[::-1], atol=2e-3), \
        "drawn depth order violates the CPU oracle"
    gs.release()
    ctx.release()


def test_dense_drops_overflow_rows_and_keeps_count_exact():
    ctx = _ctx430()
    from mindmap.render.matrix import look_at  # noqa: F401
    from mindmap.render.splatsort import draw_command
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 5000
    pl, core, shape, model, view, mvp, cull = _setup(ctx, n, seed=9)
    rows = 1000                              # way too few: cap at rows
    attr = ctx.texture((16, rows * TEX_ATTR // 16), 4, dtype="f4")
    dst = ctx.buffer(reserve=n * 4)
    live = ctx.buffer(np.full(-(-n // 32), 0xFFFFFFFF, "u4").tobytes())
    cmd = ctx.buffer(draw_command(0))
    gs = GpuDenseSorter(ctx)
    gs.sort_dense(n, core, n, model, view, dst, cull, indirect=cmd,
                  live=live, attr_tex=attr, w_attr=16, rows=rows)
    m = _read_ic(ctx, cmd)
    assert m == rows, f"capped count {m} != {rows}"
    order = np.frombuffer(dst.read(), "u4", count=m)
    assert sorted(order.tolist()) == list(range(rows))
    gs.release()
    ctx.release()


def test_dense_gather_is_deterministic_and_stable_on_ties():
    """Visual stability contract: two identical sorts must draw the SAME
    splats in the SAME depth order (the sequence of baked depths through the
    order buffer), so the blend of coplanar splats cannot flicker frame to
    frame. Attribute ROW numbers may permute (the claim atomic is arrival
    order), but row content travels with the row — the depth sequence must
    be identical."""
    ctx = _ctx430()
    from mindmap.render.splatsort import draw_command
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 4096
    pl, core, shape, model, view, mvp, cull = _setup(ctx, n, seed=13)
    # force exact depth ties: collapse centers onto shared view-plane depths
    cen = np.asarray(pl["center"], "f4")
    cen[:, 2] = np.round(cen[:, 2] * 8.0) / 8.0
    packed = np.zeros((n, 4), "f4")
    packed[:, :3] = cen
    packed[:, 3] = 1.0
    core.write(packed.tobytes())
    gs = GpuDenseSorter(ctx)
    dst = ctx.buffer(reserve=n * 4)
    live = ctx.buffer(np.full(n // 32, 0xFFFFFFFF, "u4").tobytes())
    cmd = ctx.buffer(draw_command(0))
    attr = ctx.texture((16, n * TEX_ATTR // 16), 4, dtype="f4")
    fbo = ctx.framebuffer(color_attachments=[attr])
    seqs = []
    for _ in range(3):
        gs.sort_dense(n, core, n, model, view, dst, cull, indirect=cmd,
                      live=live, attr_tex=attr, w_attr=16, rows=n)
        order = np.frombuffer(dst.read(), "u4", count=n)
        dec = unpack_rows(np.frombuffer(fbo.read(components=4, dtype="f4"),
                                        "f4").reshape(-1, 2, 4))
        seqs.append(dec[order, 0, 2].astype("f8"))   # drawn depth sequence
    d = seqs[0]
    assert np.all(np.diff(d) <= 1e-4), "not far-first"
    assert np.allclose(seqs[0], seqs[1], atol=1e-9) and \
        np.allclose(seqs[1], seqs[2], atol=1e-9), \
        "drawn depth sequence changed between identical sorts (flicker)"
    fbo.release()
    gs.release()
    ctx.release()


def test_dense_legacy_api_still_works():
    """The subclass must not disturb the per-record path: run_numpy (legacy
    chain) keeps producing the far-first permutation over splat indices."""
    ctx = _ctx430()
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 4000
    pl, core, shape, model, view, mvp, cull = _setup(ctx, n, seed=11)
    gs = GpuDenseSorter(ctx)
    gpu = gs.run_numpy(np.asarray(pl["center"], "f4"), model, view,
                       core_tex=core, w_core=n)
    assert sorted(gpu.tolist()) == list(range(n))
    from mindmap.render.splatsort import sort_depths
    d = sort_depths(np.asarray(pl["center"], "f8"), model, view)[gpu]
    span = float(d.max() - d.min())
    assert np.all(np.diff(d) <= span / 1023.0 + 1e-4)
    gs.release()
    ctx.release()


def test_dense_windowed_sort_matches_full_span():
    """P2a: dispatching [base, base+n) must equal the old 0..span dispatch —
    same survivor count, same far-first drawn-depth sequence — and a window
    that EXCLUDES the previous window must not inherit its stale depth tags
    (tags outside the window are never read, so a narrower live set counts
    exactly its own survivors)."""
    ctx = _ctx430()
    from mindmap.render.splatsort import draw_command
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 12288
    pl, core, shape, model, view, mvp, cull = _setup(ctx, n, seed=21)
    rows = n
    gs = GpuDenseSorter(ctx)
    dst = ctx.buffer(reserve=n * 4)
    cmd = ctx.buffer(draw_command(0))
    attr = ctx.texture((16, rows * TEX_ATTR // 16), 4, dtype="f4")
    fbo = ctx.framebuffer(color_attachments=[attr])

    def live_buf(ranges):
        arr = np.zeros(n // 32, "u4")
        for s, e in ranges:
            for w in range(s // 32, -(-e // 32)):
                lo, hi = max(s, w * 32) % 32, min(e, (w + 1) * 32) % 32 or 32
                arr[w] |= np.uint32(((1 << hi) - (1 << lo)) & 0xFFFFFFFF)
        return ctx.buffer(arr.tobytes())

    def run(sort_n, base, live, tag, most=None):
        kw = {"base": base} if base else {}
        if most is not None:
            kw["most"] = most
        gs.sort_dense(sort_n, core, n, model, view, dst, cull, indirect=cmd,
                      live=live, attr_tex=attr, w_attr=16, rows=rows, **kw)
        m = _read_ic(ctx, cmd)
        order = np.frombuffer(dst.read(), "u4", count=m)
        dec = unpack_rows(np.frombuffer(fbo.read(components=4, dtype="f4"),
                                        "f4").reshape(-1, 2, 4))
        seq = dec[order].astype("f8")          # drawn attribute sequence
        d = seq[:, 0, 2]
        assert sorted(order.tolist()) == list(range(m)), f"{tag}: rows"
        assert np.all(np.diff(d) <= 1e-3), f"{tag}: not far-first"
        return m, d, seq

    ranges = [(1024, 3072), (5000, 6144), (8192, 9216)]
    live = live_buf(ranges)
    m_full, d_full, s_full = run(n, 0, live, "full-span")
    assert m_full == sum(e - s for s, e in ranges), "full-span count wrong"
    # windowed over the same live set: aligned [1024, 9216)
    m_win, d_win, s_win = run(9216 - 1024, 1024, live, "windowed")
    assert m_win == m_full, f"windowed count {m_win} != {m_full}"
    assert np.array_equal(s_win, s_full), \
        "windowed sort drew different attributes/order (ordering broke)"
    # sizing the radix passes by the live splats, not the gaps between them,
    # must draw exactly the same thing
    m_cap, _d, s_cap = run(9216 - 1024, 1024, live, "bounded", most=m_full)
    assert m_cap == m_full and np.array_equal(s_cap, s_full), \
        "bounding the passes by live splats changed the drawn order"
    # stale-tag guard: a live set entirely ABOVE the previous window —
    # old tags live below base and must never be counted or gathered
    live2 = live_buf([(10240, 10752), (11264, 11776)])
    m2, _d2, _s2 = run(11776 - 10240, 10240, live2, "shifted-window")
    assert m2 == 1024, f"stale tags leaked into the shifted window: {m2}"
    fbo.release()
    gs.release()
    ctx.release()


def test_cross_fade_weight_follows_the_slot_not_the_row():
    """Rows are claimed in arbitrary order, so a weight looked up by row dimmed
    unrelated splats, a different set after every sort: the shimmer on moving
    heavy captures. Baked in the prep pass it must land on its slot range."""
    ctx = _ctx430()
    from mindmap.render.splatsort import draw_command
    from mindmap.render.splatsort_dense import GpuDenseSorter
    n = 8192
    _pl, core, _shape, model, view, _mvp, cull = _setup(ctx, n, seed=33)
    gs = GpuDenseSorter(ctx)
    dst = ctx.buffer(reserve=n * 4)
    live = ctx.buffer(np.full(n // 32, 0xFFFFFFFF, "u4").tobytes())
    cmd = ctx.buffer(draw_command(0))
    attr = ctx.texture((16, n * TEX_ATTR // 16), 4, dtype="f4")
    fbo = ctx.framebuffer(color_attachments=[attr])

    def alpha_by_slot(fades):
        gs.sort_dense(n, core, n, model, view, dst, dict(cull, fades=fades),
                      indirect=cmd, live=live, attr_tex=attr, w_attr=16, rows=n)
        raw = np.frombuffer(fbo.read(components=4, dtype="f4"), "u4")
        words = raw.reshape(-1, 8)[:, 5]              # packHalf(conic c, alpha)
        alpha = (words >> 16).astype("u2").view("f2").astype("f4")
        row_of = np.frombuffer(gs.buf_rk.read(n * 4), "u4")
        return alpha[row_of], _read_ic(ctx, cmd)

    a, m = alpha_by_slot([])
    assert m == n and np.allclose(a, 1.0)
    a, m = alpha_by_slot([(1024, 2048, 0.25), (5000, 6000, 0.5)])
    want = np.ones(n, "f4")
    want[1024:2048], want[5000:6000] = 0.25, 0.5
    assert m == n and np.allclose(a, want, atol=1e-3)
    _a, m = alpha_by_slot([(0, 4096, 0.0)])
    assert m == n - 4096, "a fully faded range must not be drawn at all"
    fbo.release()
    gs.release()
    ctx.release()

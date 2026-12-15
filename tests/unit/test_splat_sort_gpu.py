"""GPU compute splat-sorter tests (splat plan M4): correctness against the
CPU oracle on a 4.3 standalone context; skipped where compute is unavailable.

The gate is the RENDERING contract, not index equality: the order must be a
permutation whose view depths are non-increasing up to bucket width
(scene extent / 1023 — far below splat size, so visually irrelevant)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

pytestmark = pytest.mark.gpu
pytest.importorskip("moderngl")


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


def _depths(centers, model, view):
    from mindmap.render.splatsort import sort_depths
    return sort_depths(centers, model, view)


def test_supported_probe():
    import moderngl
    ctx = _ctx430()
    from mindmap.render.splatsort_gpu import GpuSplatSorter
    assert GpuSplatSorter.supported(ctx) is True
    ctx_33 = moderngl.create_standalone_context()
    assert GpuSplatSorter.supported(ctx_33) is False   # default standalone is 3.3
    ctx.release()
    ctx_33.release()


def test_gpu_sort_matches_cpu_oracle_semantics():
    ctx = _ctx430()
    from mindmap.render.matrix import look_at, trs
    from mindmap.render.splatsort import sort_order
    from mindmap.render.splatsort_gpu import GpuSplatSorter
    rng = np.random.default_rng(7)
    centers = rng.uniform(-3.0, 3.0, (50_000, 3)).astype("f4")
    model = trs(position=(1.0, 2.0, 3.0), rotation_euler=(0, 0.5, 0),
                scale=(2, 2, 2))
    view = look_at(np.array([6.0, 4.0, 14.0]), np.array([0.0, 0.0, 0.0]))
    d = _depths(centers, model, view)
    cpu = sort_order(d)
    gs = GpuSplatSorter(ctx)
    gpu = gs.run_numpy(centers, model, view)
    assert sorted(gpu.tolist()) == list(range(len(centers))), "not a permutation"
    dg = d[gpu]
    span = float(d.max() - d.min())
    tol = span / 1023.0 + 1e-4                      # one bucket width
    assert np.all(np.diff(dg) <= tol), \
        f"not far-first within bucket tolerance: {np.max(np.diff(dg))} > {tol}"
    # endpoints and the depth histogram must agree with the oracle
    assert np.allclose(np.sort(dg), np.sort(d[cpu]))
    assert dg[0] >= d.max() - 2 * tol and dg[-1] <= d.min() + 2 * tol
    gs.release()
    ctx.release()


def test_gpu_sort_sort_into_vbo():
    """The zero-readback render path: sort_into writes the permutation into
    an arbitrary destination buffer (the instance order VBO stand-in)."""
    ctx = _ctx430()
    import moderngl
    from mindmap.render.matrix import look_at
    from mindmap.render.splatsort_gpu import GpuSplatSorter
    rng = np.random.default_rng(3)
    n = 9000
    centers = rng.uniform(-2, 2, (n, 3)).astype("f4")
    packed = np.zeros((n, 4), "f4")
    packed[:, :3] = centers
    packed[:, 3] = 1.0
    tex = ctx.texture((n, 1), 4, dtype="f4")
    tex.write(packed.tobytes())
    model = np.eye(4, dtype="f4")
    view = look_at(np.array([0.0, 0.0, 10.0]), np.zeros(3))
    gs = GpuSplatSorter(ctx)
    dst = ctx.buffer(np.zeros(n, "u4").tobytes())          # like buf_order
    gs.sort_into(n, tex, n, model, view, dst)
    got = np.frombuffer(dst.read(), "u4", count=n).copy()
    d = _depths(centers, model, view)
    assert sorted(got.tolist()) == list(range(n))
    step = np.diff(d[got])
    assert step.max() <= (d.max() - d.min()) / 1023.0 + 1e-4
    gs.release()
    tex.release()
    dst.release()
    ctx.release()


def test_gpu_sort_is_deterministic_and_index_ordered_within_bucket():
    """Deterministic GPU sort (splatsort_passes): the same input gives the same
    permutation on every run, and splats sharing a depth bucket come out in
    ascending index order (all-identical centres = one bucket, several groups)."""
    ctx = _ctx430()
    from mindmap.render.matrix import look_at
    from mindmap.render.splatsort_gpu import GpuSplatSorter
    n = 20_000                                       # 3 groups of 8192
    centers = np.zeros((n, 3), "f4")
    model = np.eye(4, dtype="f4")
    view = look_at(np.array([0.0, 0.0, 10.0]), np.zeros(3))
    gs = GpuSplatSorter(ctx)
    one = gs.run_numpy(centers, model, view)
    assert np.array_equal(one, np.arange(n, dtype="u4"))
    rng = np.random.default_rng(11)
    mixed = rng.uniform(-3, 3, (n, 3)).astype("f4")
    a = gs.run_numpy(mixed, model, view)
    b = gs.run_numpy(mixed, model, view)
    assert np.array_equal(a, b), "same input must give the same order"
    gs.release()
    ctx.release()


def test_gpu_sort_is_exact_depth_order():
    """Exact radix sort (splatsort_passes): the permutation is in depth order
    with no quantization, so splats on flat walls/ground never swap on bucket
    edges. Tolerance is float32 rounding only (not a bucket width)."""
    ctx = _ctx430()
    from mindmap.render.matrix import look_at, trs
    from mindmap.render.splatsort import sort_depths
    from mindmap.render.splatsort_gpu import GpuSplatSorter
    rng = np.random.default_rng(21)
    n = 40_000                                       # 5 groups of 8192
    centers = np.zeros((n, 3), "f4")
    centers[:, 0] = rng.uniform(-300, 300, n)
    centers[:, 2] = rng.uniform(-300, 300, n)
    centers[:, 1] = rng.normal(0, 0.5, n)
    model = trs(position=(0.0, 0.0, 0.0), rotation_euler=(0, 0, 0), scale=(1, 1, 1))
    view = look_at(np.array([300.0, 40.0, 300.0]), np.zeros(3))
    d = np.maximum(sort_depths(centers, model, view), 0.0)
    gs = GpuSplatSorter(ctx)
    gpu = gs.run_numpy(centers, model, view)
    assert sorted(gpu.tolist()) == list(range(n))
    assert np.all(np.diff(d[gpu]) <= 1e-3), "not exact far-first depth order"
    gs.release()
    ctx.release()

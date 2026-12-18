"""render/gputimer.py â€” GL_TIME_ELAPSED query pairs (P2d, redesignSplatRender).

The stats must be HONEST GPU-side times: a bracketed spin dispatch measures
real elapsed time (not CPU submission), results collect without blocking in
stream order, and every method degrades to a silent no-op when the ring is
busy or the entry points are unavailable.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["MINDMAP_SPLAT_TIMER"] = "1"    # the timer is opt-in in the app

import pytest

pytestmark = pytest.mark.gpu
pytest.importorskip("moderngl")

_SPIN = """#version 430
layout(local_size_x = 256) in;
layout(std430, binding = 0) buffer O { uint o[]; } buf;
uniform uint iters;
void main() {
    uint t = gl_GlobalInvocationID.x;
    for (uint k = 0u; k < iters; k++)
        buf.o[t] = buf.o[t] + k;               // memory-dependent: survives
}
"""


def _ctx430():
    moderngl = pytest.importorskip("moderngl")
    try:
        ctx = moderngl.create_standalone_context(require=430)
    except Exception:
        pytest.skip("no GL 4.3 compute context available")
    return ctx


def _spin(ctx, groups, iters):
    reserve = max(int(groups), 16) * 256       # one word per thread, room to
    buf = ctx.buffer(reserve=reserve * 4)      # re-run wider inside the test
    buf.bind_to_storage_buffer(binding=0)
    cs = ctx.compute_shader(source=_SPIN)
    cs["iters"].value = iters
    cs.run(groups)
    return buf, cs


def test_gpu_timer_measures_gpu_elapsed_not_submission():
    ctx = _ctx430()
    from mindmap.render.gputimer import GpuTimer
    t = GpuTimer(ctx)
    if not t.enabled:
        pytest.skip("query entry points unavailable on this driver")
    buf, cs = _spin(ctx, 64, 150000)           # ~15 ms of GPU work (RTX 2060)
    ctx.finish()                                # shader compiled + warm
    assert t.begin("long")
    assert not t.begin("nested")                # one active pair per context
    cs.run(64)
    t.end()
    t.poll()                                    # non-blocking: may be empty
    ctx.finish()
    got = t.poll()
    assert len(got) == 1 and got[0][0] == "long"
    ms = got[0][1]
    assert ms > 1.0, f"spin chain measured {ms} ms (submission-side illusion?)"
    buf.release()
    cs.release()
    t.release()
    ctx.release()


def test_gpu_timer_collects_in_stream_order():
    ctx = _ctx430()
    from mindmap.render.gputimer import GpuTimer, stage
    t = GpuTimer(ctx, depth=4)
    if not t.enabled:
        pytest.skip("query entry points unavailable on this driver")
    buf, cs = _spin(ctx, 8, 1)
    with stage(t, "a"):
        cs.run(8)
    with stage(t, "b"):
        cs.run(16)
    with stage(None, "none"):                   # must be a clean no-op
        pass
    ctx.finish()
    keys = [k for k, _ms in t.poll()]
    assert keys == ["a", "b"], f"stream order broken: {keys}"
    buf.release()
    cs.release()
    t.release()
    ctx.release()


def test_gpu_timer_ring_full_drops_samples():
    """No pair may start while `depth` results are uncollected: an
    over-budgeted begin must return False (the block still runs, untimed)."""
    ctx = _ctx430()
    from mindmap.render.gputimer import GpuTimer
    t = GpuTimer(ctx, depth=2)
    if not t.enabled:
        pytest.skip("query entry points unavailable on this driver")
    buf, cs = _spin(ctx, 4, 1)
    cs.run(4)
    ctx.finish()
    assert t.begin("x0")
    t.end()
    assert t.begin("x1")
    t.end()
    assert not t.begin("x2")                    # ring drained only by poll()
    ctx.finish()
    out = t.poll()
    assert [k for k, _ in out] == ["x0", "x1"]
    assert t.begin("x2")                        # space again after collection
    t.end()
    ctx.finish()
    assert [k for k, _ in t.poll()] == ["x2"]
    buf.release()
    cs.release()
    t.release()
    ctx.release()


def test_gpu_timer_disabled_never_raises():
    """Without a usable loader every call is a no-op and poll stays empty."""
    ctx = _ctx430()
    from mindmap.render import gputimer
    saved = gputimer._fns, gputimer._probed
    try:
        gputimer._fns, gputimer._probed = None, True
        t = gputimer.GpuTimer(ctx)
        assert not t.enabled
        assert not t.begin("k")
        t.end()
        assert t.poll() == []
        t.release()
    finally:
        gputimer._fns, gputimer._probed = saved
    ctx.release()

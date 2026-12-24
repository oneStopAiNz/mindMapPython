"""Several splat assets in one scene share ONE depth order (a camera capture
standing inside a LOD bundle scene used to be painted over by the scenery)."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from tests.unit.test_splat_atlas_mode import FakeCtx, _payload


# ------------------------------------------------------------ GPU: the sort
def _bake(gs, ctx, n, core, view, jobs, **kw):
    from mindmap.render.splatattr import TEX_ATTR, unpack_rows
    from mindmap.render.splatsort import draw_command
    attr = ctx.texture((16, 8192 * TEX_ATTR // 16), 4, dtype="f4")
    dst, cmd = ctx.buffer(reserve=n * 4), ctx.buffer(draw_command(0))
    head = jobs[0]
    gs.sort_dense(n, core, n, head["model"], view, dst, head["cull"], indirect=cmd,
                  live=head["live"], attr_tex=attr, w_attr=16, rows=8192,
                  extra=jobs[1:], **kw)
    m = int(np.frombuffer(cmd.read(size=4, offset=4), "u4")[0])
    order = np.frombuffer(dst.read(), "u4", count=m)
    fbo = ctx.framebuffer(color_attachments=[attr])
    rows = unpack_rows(np.frombuffer(fbo.read(components=4, dtype="f4"),
                                     "f4").reshape(-1, 2, 4))
    return m, rows[order]


def _two_assets(ctx, n=4096):
    """One atlas, two assets with their own transform, slots interleaved in
    blocks of 512 so neither range set is contiguous."""
    from mindmap.render.matrix import perspective, trs
    from mindmap.render.splatlive import LiveMask
    from tests.unit.test_splat_sort_dense import _setup
    pl, core, _shape, m0, view, _mvp, cull = _setup(ctx, n)
    m1 = trs(position=(-0.5, 0.4, 1.0), rotation_euler=(0.7, -0.3, 0.1),
             scale=(0.8, 0.8, 0.8))
    proj = perspective(60.0, 1.6, 0.05, 200.0)
    jobs = []
    for k, m in enumerate((m0, m1)):
        ranges = [(s, 512) for s in range(k * 512, n, 1024)]
        mask = LiveMask(ctx, n)
        mask.set(ranges)
        it = np.linalg.inv(np.asarray(m, "f8")[:3, :3]).T.astype("f4")
        jobs.append({"n": n - k * 512, "base": k * 512, "model": m, "live": mask.buf,
                     "cull": {**cull, "mvp": proj @ view @ m, "model": m,
                              "model_it": it}})
    owner = (np.arange(n) // 512) % 2
    c = np.concatenate([pl["center"], np.ones((n, 1))], 1).astype("f8")
    ndc = np.empty((n, 3))
    for k, m in enumerate((m0, m1)):
        cp = c @ np.asarray(proj @ view @ m, "f8").T
        ndc[owner == k] = (cp[:, :3] / cp[:, 3:4])[owner == k]
    return core, view, jobs, owner, ndc


@pytest.mark.gpu
def test_two_assets_come_out_in_one_far_first_order():
    from mindmap.render.splatsort_dense import GpuDenseSorter
    from tests.unit.test_splat_sort_dense import _ctx430
    ctx = _ctx430()
    core, view, jobs, owner, ndc = _two_assets(ctx)
    z = ndc[:, 2]
    gs = GpuDenseSorter(ctx)
    for _ in range(2):                        # the second run starts from used tags
        m, drawn = _bake(gs, ctx, len(z), core, view, jobs, most=len(z))
        assert m == len(z)                    # no asset wipes the other's splats
        assert np.allclose(drawn[:, 0, 2], np.sort(z)[::-1], atol=2e-3)
    # the assets really interleave in depth, or the test proves nothing
    assert np.abs(np.diff(owner[np.argsort(-z)])).sum() > 500
    # one asset gone: its old tags must not survive in the next sort
    m, _ = _bake(gs, ctx, len(z), core, view, jobs[:1])
    assert m == len(z) // 2
    gs.release()
    ctx.release()


@pytest.mark.gpu
def test_tone_is_baked_per_asset():
    from mindmap.render.splatsort_dense import GpuDenseSorter
    from tests.unit.test_splat_sort_dense import _ctx430
    ctx = _ctx430()
    core, view, jobs, owner, ndc = _two_assets(ctx)
    gs = GpuDenseSorter(ctx)
    _m, plain = _bake(gs, ctx, len(ndc), core, view, jobs)
    br, ga, co, sa = tone = (1.4, 1.3, 0.9, 0.5)
    jobs[1]["cull"]["tone"] = tone
    _m, toned = _bake(gs, ctx, len(ndc), core, view, jobs)
    assert np.array_equal(plain[:, 0, :3], toned[:, 0, :3])        # same order
    gap = np.abs(plain[:, None, 0, :3] - ndc[None].astype("f4")).sum(-1)
    assert gap.min(1).max() < 1e-3
    who = owner[gap.argmin(1)]                 # splat found by screen position
    assert np.allclose(toned[who == 0, 3, :3], plain[who == 0, 3, :3], atol=1e-6)
    c = np.maximum((plain[who == 1, 3, :3] * br - 0.5) * co + 0.5, 0.0) ** (1 / ga)
    grey = (c @ np.array([0.2126, 0.7152, 0.0722]))[:, None]
    want = np.maximum(grey + (c - grey) * sa, 0.0)      # FRAG_SPLAT's chain
    assert np.allclose(toned[who == 1, 3, :3], want, atol=6e-3)
    gs.release()
    ctx.release()


# ----------------------------------------------------------- residency (no GL)
class _Cache:
    def __init__(self):
        self.entries, self.dropped = {}, []

    def drop(self, sha):
        self.dropped.append(sha)


def _vp(monkeypatch, sizes, capacity=1000):
    from mindmap.app.viewport_splat_atlas import SplatAtlasMixin
    from mindmap.render import splatatlas_gpu as gpu
    monkeypatch.setattr(gpu, "vram_slots", lambda *a, **k: None)
    vp = type("VP", (SplatAtlasMixin,), {})()
    vp._atlas_active, vp._gpu_sorter = "draw", object()
    vp.asset_stats, vp._splat_bundles, vp._splat_gpu = {}, {}, _Cache()
    vp._splat_payloads = {f"s{i}": {**_payload(n), "sha": f"s{i}"}
                          for i, n in enumerate(sizes)}
    vp.asset_nodes = [{"kind": "splat", "file": f"{i}.ply", "sha": f"s{i}",
                       "uid": f"u{i}", "visible": True} for i in range(len(sizes))]
    vp._atlas = gpu.SplatAtlasGpu(FakeCtx(), capacity=capacity, sh_degree=0)
    return vp


def test_a_lone_capture_keeps_its_private_record(monkeypatch):
    vp = _vp(monkeypatch, [50])
    vp._atlas_mirror(vp.asset_nodes, 1)
    assert not vp._atlas_owns(vp.asset_nodes[0]) and vp._atlas.atlas.used() == 0


def test_two_captures_share_the_atlas(monkeypatch):
    vp = _vp(monkeypatch, [50, 60])
    vp._atlas_mirror(vp.asset_nodes, 1)
    assert vp._atlas.reserved == 110 and vp.atlas_settled()
    assert all(vp._atlas_owns(n) and vp._atlas_takes(n) for n in vp.asset_nodes)
    assert sorted(vp._splat_gpu.dropped) == ["s0", "s1"]       # no second GPU copy
    vp._atlas_mirror(vp.asset_nodes[:1], 2)                    # the other was hidden
    assert not vp._atlas_owns(vp.asset_nodes[0])


def test_two_copies_of_one_file_get_their_own_slots(monkeypatch):
    vp = _vp(monkeypatch, [50, 50])
    vp.asset_nodes[1]["sha"] = "s0"
    vp._atlas_mirror(vp.asset_nodes, 1)
    assert vp._atlas.atlas.used() == 100


def test_a_drawable_private_record_draws_until_the_atlas_copy_is_done(monkeypatch):
    vp = _vp(monkeypatch, [50, 60])
    rec = type("R", (), {"ready": True})()
    vp._splat_gpu.entries["s0"] = {"resident": True, "rec": rec}
    monkeypatch.setattr(vp._atlas, "upload", lambda *a: 0)     # nothing arrives
    vp._atlas_mirror(vp.asset_nodes, 1)
    assert not vp._atlas_owns(vp.asset_nodes[0]) and not vp.atlas_settled()
    assert vp._atlas_owns(vp.asset_nodes[1])                   # never had one


def test_a_giant_capture_does_not_push_out_the_small_ones(monkeypatch):
    vp = _vp(monkeypatch, [5000, 50, 60])
    vp._atlas_mirror(vp.asset_nodes, 1)
    assert [vp._atlas_owns(n) for n in vp.asset_nodes] == [False, True, True]


def test_make_room_frees_the_cheapest_window():
    from mindmap.assets.splat_atlas import SlotAtlas
    a = SlotAtlas(100)
    for key, n in (("pin", 10), ("big", 40), ("s1", 10), ("s2", 10), ("now", 10)):
        a.alloc(key, n, 0)
    a.pin("pin")
    a.touch("now", 5)                                 # 20 slots free at the end
    assert a.make_room(30, 5)
    assert a.alloc("new", 30, 5) and "now" in a and "pin" in a
    assert not a.make_room(95, 5)                     # impossible: nothing is freed
    assert "now" in a and "new" in a


def test_overlapping_groups_are_drawn_in_separate_passes():
    from types import SimpleNamespace as NS
    from mindmap.app.viewport_splat_atlas_draw import disjoint_passes
    a, b, c = NS(ranges=[(0, 5)]), NS(ranges=[(0, 5), (5, 5)]), NS(ranges=[(10, 5)])
    assert disjoint_passes([a, b, c]) == [[a, c], [b]]


def test_captures_take_their_share_out_of_the_lod_ceiling():
    from mindmap.app.splat_lod_control import CEILING_MAX, ceiling
    assert ceiling(10_000_000, 20_000_000, 2_000_000) == 4_800_000
    assert ceiling(10 ** 9, 20_000_000, 10 ** 6) == CEILING_MAX - 10 ** 6

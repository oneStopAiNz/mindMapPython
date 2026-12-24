"""Residency safety of the LOD bundle atlas (app/splat_residency.py): the faults
of the 2026-12-23 flight capture, reproduced on the REAL slot allocator with a
fake GL context. Counts per block: L0 = 100, L1 = 50, L2 (coarsest) = 10.
"""

import numpy as np
import pytest

from tests.unit.test_splat_atlas_mode import FakeCtx, _payload

COUNTS = (100, 50, 10)


def _rig(n, capacity, drawn, monkeypatch, budget=10 ** 6):
    from mindmap.app.viewport_splat_atlas import SplatAtlasMixin
    from mindmap.app.viewport_splat_bundle import SplatBundleMixin, _Bundle
    from mindmap.app.viewport_splat_refine import SplatRefineMixin
    from mindmap.render import splatatlas_gpu as gpu
    monkeypatch.setattr(gpu, "vram_slots", lambda *a, **k: None)
    # fake paints take microseconds: a wall-clock fade would outlive the test
    monkeypatch.setattr("mindmap.app.viewport_splat_refine.FADE_SECONDS", 0.0)
    monkeypatch.setattr("mindmap.app.viewport_splat_bundle.FADE_SECONDS", 0.0)

    class Blocks:
        pass
    blocks = Blocks()
    blocks.n, blocks.counts = n, np.tile(np.array(COUNTS), (n, 1))
    st = _Bundle("b", "b", None, blocks, 2, 0)
    st.summary, st.budget = {"seat_min_y": 0.0}, budget
    st.drawn[:] = drawn
    st.visible = np.ones(n, bool)
    st.prio = np.arange(n, dtype="f8")              # the last block matters most

    class VP(SplatRefineMixin, SplatAtlasMixin, SplatBundleMixin):
        splat_lod_cpu_bytes = 1 << 40
        splat_sh_degree = 0
        requested = ()

        def _bundle_request(self, st, b, lv):
            self.requested += ((b, lv),)

        def update(self):
            pass

    vp = VP()
    vp._atlas_active = "draw"
    vp.asset_stats = {}
    vp._splat_payloads = {}
    vp._splat_bundles = {"b": st}
    vp.asset_nodes = [{"kind": "splat", "file": "b", "uid": "u", "transform": {
        "position": [0, 0, 0], "rotation": [0, 0, 0], "scale": [1, 1, 1]}}]
    vp._atlas = gpu.SplatAtlasGpu(FakeCtx(), capacity=capacity, sh_degree=0)
    for b in range(n):
        for lv, c in enumerate(COUNTS):
            p = {**_payload(c), "sha": f"{b}:{lv}", "bytes_cpu": 1}
            p["robust_min"] = p["cull_mn"] = np.full(3, -1.0)
            p["robust_max"] = p["cull_mx"] = np.full(3, 1.0)
            st.chunks[(b, lv)] = vp._splat_payloads[p["sha"]] = p
            st.cpu_bytes[(b, lv)] = 1
    return vp, st


def _paint(vp, st, want, frame):
    """One paint's worth of the prune -> refine -> nodes -> mirror sequence."""
    vp._bundle_prune_gpu(st, frame)
    vp._refine_stage_b(st, np.asarray(want), np.zeros(st.blocks.n), frame)
    nodes = vp._bundle_draw_nodes()
    vp._atlas_mirror(nodes, frame)
    return [n for n in nodes if n["_role"] == "draw"]


def _holes(vp, st):
    return [b for b in np.flatnonzero(st.visible)
            if not vp.chunk_ready(st.chunks[(b, int(st.drawn[b]))]["sha"])]


def test_a_full_atlas_can_always_coarsen(monkeypatch):
    """Fault 1: everything drawn at L0 fills the atlas, the fit wants L1. The
    replacements used to be refused while tight, so nothing ever changed."""
    vp, st = _rig(9, 1000, 0, monkeypatch)
    for f in range(4):
        _paint(vp, st, [0] * 9, f)
    assert not _holes(vp, st) and vp._atlas.pressure() > 0.92
    for f in range(4, 60):
        _paint(vp, st, [1] * 9, f)
        assert not _holes(vp, st)
        if f == 4:                                  # only as many as needed
            assert 0 < sum(st.drawn == 2) < 9
    assert list(st.drawn) == [1] * 9
    assert not vp._atlas_tight


def test_the_drawn_count_obeys_the_budget_not_just_the_wanted_one(monkeypatch):
    """Fault 2: with no replacement decoded yet, over-budget blocks fall to a
    resident level at once, the least important first."""
    vp, st = _rig(8, 4000, 0, monkeypatch, budget=800)
    for f in range(4):
        _paint(vp, st, [0] * 8, f)
    st.budget = 400
    for b in range(8):
        del st.chunks[(b, 1)]                       # L1 is not decoded yet
    _paint(vp, st, [1] * 8, 5)
    total = sum(COUNTS[lv] for lv in st.drawn)
    assert total <= 400 * 1.1
    assert st.drawn[7] == 0 and st.drawn[0] == 2    # priority order
    assert not _holes(vp, st)


def test_an_evicted_drawn_record_falls_back_instead_of_vanishing(monkeypatch):
    """Fault 3: the block draws its best resident level, and refines again."""
    vp, st = _rig(3, 4000, 0, monkeypatch)
    for f in range(4):
        _paint(vp, st, [0] * 3, f)
    vp._atlas.atlas.free("1:0")
    vp._atlas._rec.pop("1:0")
    drawn = _paint(vp, st, [0] * 3, 5)
    assert len(drawn) == 3 and not _holes(vp, st) and st.drawn[1] == 2
    for f in range(6, 10):
        _paint(vp, st, [0] * 3, f)
    assert list(st.drawn) == [0, 0, 0]


def test_coarse_records_are_pinned(monkeypatch):
    vp, st = _rig(4, 1000, 0, monkeypatch)
    for f in range(200):
        _paint(vp, st, [0] * 4, f)
    assert all(vp._atlas.ready(f"{b}:2") for b in range(4))
    assert vp._atlas.age_out(10 ** 6, 1) > 0
    assert all(vp._atlas.ready(f"{b}:2") for b in range(4))


def test_offscreen_fine_records_are_released_only_when_space_runs_short(monkeypatch):
    for capacity, kept in ((4000, True), (600, False)):
        vp, st = _rig(5, capacity, 0, monkeypatch)
        for f in range(4):
            _paint(vp, st, [0] * 5, f)
        st.visible[:4] = False
        for f in range(4, 80):
            _paint(vp, st, [-1] * 4 + [0], f)
        assert bool(st.drawn[0] == 0) is kept
        assert st.drawn[4] == 0                     # the visible one never pays


def test_best_resident_prefers_coarser_then_finer():
    from mindmap.app.splat_residency import best_resident
    assert best_resident(1, [True, True, True]) == 1
    assert best_resident(1, [True, False, True]) == 2
    assert best_resident(1, [True, False, False]) == 0
    assert best_resident(1, [False] * 3) is None


@pytest.mark.parametrize("n", [1, 3])
def test_pinned_ranges_survive_a_full_allocator(n):
    from mindmap.assets.splat_atlas import SlotAtlas
    a = SlotAtlas(10 * n)
    for i in range(n):
        a.alloc(i, 10, 0)
        a.pin(i)
    assert a.alloc("x", 5, 99) is None
    assert all(i in a for i in range(n))


def test_a_level_switch_never_lets_the_background_through():
    """Fault 6: two layers of a 0.99-alpha surface, at every point of the fade."""
    from mindmap.app.viewport_splat_bundle import opaque_cross_fade
    for t in np.linspace(0, 1, 41):
        out, new = opaque_cross_fade(float(t))
        assert 1 - (1 - 0.99 * out) * (1 - 0.99 * new) >= 0.99 - 1e-9
    assert opaque_cross_fade(0.0) == (1.0, 0.0) and opaque_cross_fade(1.0) == (0.0, 1.0)

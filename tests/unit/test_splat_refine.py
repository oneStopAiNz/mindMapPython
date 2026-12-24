"""SOG LOD blocks (Option A) and Stage B refinement in the viewport (phase 3).

Blocks: pure numpy, built from a synthetic index and the tiny fixture.
Refinement: headless (no GL). A fake GPU record stands in for "ready on the
GPU", so the switch-only-when-ready rule and the prefetch-only path are tested
without a paint pass. The real paint pass is checked with --perf / --screenshot.
"""

import json
import os
import shutil
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.assets import sog_lod_blocks as blk
from mindmap.assets.sog_lod_tree import load_lod_index, parse_lod_meta
from mindmap.render.matrix import look_at, perspective

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny"


def _synthetic(n_leaves, per_leaf=10):
    leaves = []
    for i in range(n_leaves):
        x = float(i)
        leaves.append({"bound": {"min": [x, 0, 0], "max": [x + 0.5, 1, 1]},
                       "lods": {"0": {"file": i % 3, "offset": i * per_leaf, "count": per_leaf},
                                "1": {"file": (i + 1) % 3, "offset": i * 4, "count": 4}}})
    meta = {"version": 1, "lodLevels": 2, "counts": [per_leaf * n_leaves, 4 * n_leaves],
            "filenames": ["a/meta.json", "b/meta.json", "c/meta.json"],
            "tree": {"children": leaves}}
    return parse_lod_meta(json.dumps(meta), "synthetic/lod-meta.json")


# ------------------------------------------------------------ blocks
def test_blocks_group_consecutive_leaves_up_to_the_target():
    index = _synthetic(600)
    b = blk.build_blocks(index, target=256)
    assert b.size == 3 and b.n == 200
    assert len(index.leaves) == 600


def test_block_counts_and_refs_add_up_to_the_index():
    index = _synthetic(600)
    b = blk.build_blocks(index)
    for lod in range(index.lod_levels):
        assert b.counts[:, lod].sum() == index.counts[lod]
        refs = [r for k, v in b.refs.items() if k[1] == lod for r in v]
        assert sum(r.count for r in refs) == index.counts[lod]


def test_block_bounds_contain_every_member_leaf():
    index = _synthetic(50)
    b = blk.build_blocks(index, target=8)
    for i, leaf in enumerate(index.leaves):
        k = i // b.size
        assert np.all(b.mn[k] <= np.asarray(leaf.bound_min) + 1e-9)
        assert np.all(b.mx[k] >= np.asarray(leaf.bound_max) - 1e-9)


def test_fixture_has_one_block_per_leaf_with_matching_counts(tmp_path):
    index = load_lod_index(FIX / "lod-meta.json")
    b = blk.build_blocks(index)
    assert b.n == 2
    for i, leaf in enumerate(index.leaves):
        assert b.counts[i, 0] == leaf.refs[0].count
        assert b.counts[i, 1] == leaf.refs[1].count


def test_missing_level_is_marked_minus_one():
    lo = {"version": 1, "lodLevels": 2, "counts": [10, 0], "filenames": ["a/meta.json"],
          "tree": {"children": [{"bound": {"min": [0, 0, 0], "max": [1, 1, 1]},
                                 "lods": {"0": {"file": 0, "offset": 0, "count": 10}}}]}}
    b = blk.build_blocks(parse_lod_meta(json.dumps(lo), "x/lod-meta.json"))
    assert b.counts[0, 1] == -1 and b.counts[0, 0] == 10


# ------------------------------------------------------------ viewport Stage B
@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    v.splat_lod_bundles = True
    v.resize(800, 600)
    return v


@pytest.fixture()
def bundle(tmp_path):
    root = tmp_path / "bundle"
    shutil.copytree(FIX / "0_0", root / "0_0")
    shutil.copytree(FIX / "0_0", root / "1_0")
    lod = json.loads((FIX / "lod-meta.json").read_text(encoding="utf-8"))
    lod["filenames"] = ["0_0/meta.json", "1_0/meta.json"]
    leaf_b = lod["tree"]["children"][1]["lods"]
    leaf_b["0"]["file"], leaf_b["1"]["file"] = 1, 1
    leaf_b["1"]["offset"] = 1300
    (root / "lod-meta.json").write_text(json.dumps(lod), encoding="utf-8")
    return root / "lod-meta.json"


class _Rec:
    def __init__(self, ready):
        self.ready = ready


def _ready_state(vp, sha, ready):
    vp._splat_gpu.entries[sha] = {"bytes": 0, "last_seen": 0, "resident": True,
                                  "rec": _Rec(ready)}


def _drive(vp, until, timeout=30.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        vp._splat_pump(ms=None)
        vp._bundle_poll()
        if until():
            return True
        time.sleep(0.005)
    return False


def _open(vp, bundle):
    vp.set_assets([{"file": str(bundle), "kind": "splat", "name": "bundle"}])
    assert _drive(vp, lambda: vp.asset_nodes[0]["state"] == "ready")
    return vp._splat_bundles[str(bundle)], vp.asset_nodes[0]


def test_block_boxes_are_the_coarse_robust_boxes(vp, bundle):
    from mindmap.app.viewport_splat_refine import block_boxes
    st, _node = _open(vp, bundle)
    centers, halves = block_boxes(st, np.eye(4))
    for b in range(st.blocks.n):
        p = vp._bundle_record(st, b, st.level)
        mn, mx = np.asarray(p["robust_min"], "f8"), np.asarray(p["robust_max"], "f8")
        assert np.allclose(centers[b], (mn + mx) / 2, atol=1e-4)
        assert np.allclose(halves[b], (mx - mn) / 2, atol=1e-4)


def test_stage_b_switches_only_once_the_finer_record_is_ready(vp, bundle):
    st, _node = _open(vp, bundle)
    for b in range(st.blocks.n):
        vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(st.blocks.n)))
    fine = [st.chunks[(b, 0)]["sha"] for b in range(st.blocks.n)]
    for sha in fine:
        _ready_state(vp, sha, False)
    vp._refine_stage_b(st, np.zeros(st.blocks.n, np.int64), np.zeros(st.blocks.n), 1)
    assert list(st.drawn) == [st.level] * st.blocks.n       # coarse stays on screen
    assert set(st.prefetch) == set(range(st.blocks.n))
    draws = vp._bundle_draw_nodes()
    assert sum(1 for d in draws if d.get("_prefetch")) == st.blocks.n
    assert all(not d["_prefetch"] for d in draws if d["sha"] not in fine)
    for sha in fine:
        _ready_state(vp, sha, True)
    vp._refine_stage_b(st, np.zeros(st.blocks.n, np.int64), np.zeros(st.blocks.n), 2)
    assert list(st.drawn) == [0] * st.blocks.n and st.prefetch == {}


def test_missing_finer_records_are_requested_nearest_first(vp, bundle):
    st, _node = _open(vp, bundle)
    dist = np.array([9.0, 1.0])
    vp._refine_stage_b(st, np.zeros(2, np.int64), dist, 1)
    assert (1, 0) in st.futures and (0, 0) in st.futures
    order = list(st.futures)
    assert order.index((1, 0)) < order.index((0, 0))


def test_center_of_view_outranks_raw_distance_for_requests(vp, bundle):
    """Scene-open behaviour: the chunk dead ahead (higher priority, farther box
    face) must be requested before a nearer block grazing the screen edge."""
    st, _node = _open(vp, bundle)
    st.prio = np.array([10.0, 1.0])            # block 0 = centre, block 1 = edge
    vp._refine_stage_b(st, np.zeros(2, np.int64), np.array([5.0, 1.0]), 1)
    order = [k for k in st.futures if k[1] == 0]
    assert order[0] == (0, 0)                  # priority wins over dist=1


def test_requests_keep_distance_order_without_priority(vp, bundle):
    st, _node = _open(vp, bundle)
    assert getattr(st, "prio", None) is None   # never refined through the paint pass
    vp._refine_stage_b(st, np.zeros(2, np.int64), np.array([5.0, 1.0]), 1)
    order = [k for k in st.futures if k[1] == 0]
    assert order[0] == (1, 0)


def test_block_priority_favors_centre_over_edge_and_behind():
    from mindmap.app.viewport_splat_refine import block_priority
    eye = np.array([0.0, 0, 0])
    fwd = np.array([0.0, 0, -1.0])
    centers = np.array([[0.0, 0, -40.0],       # dead ahead
                        [120.0, 0, -40.0],     # same depth, hard to the side
                        [0.0, 0, 60.0]])       # behind the eye
    halves = np.full((3, 3), 8.0)
    p = block_priority(centers, halves, eye, fwd, 60.0, 900)
    assert p[0] > p[1] > p[2]
    assert p[2] < p[0] * 1e-6                  # behind: effectively last


def test_draw_nodes_carry_their_block_priority(vp, bundle):
    st, _node = _open(vp, bundle)
    st.prio = np.array([3.0, 7.0])
    nodes = vp._bundle_draw_nodes()
    for n in nodes:
        b = int(n["name"].rsplit("#", 1)[1])
        assert n["_lod_prio"] == float(st.prio[b])


def test_gpu_prune_drops_only_stale_stranded_unready_records(vp, bundle):
    """A resident record that no draw node can reach any more (its block went
    off-screen while still streaming) is released — it can never complete, yet
    splat_uploads_done() waits for it forever. Live and fully-uploaded records
    stay. A FRESH partial upload of an off-screen block also stays: that block
    may re-enter the frustum next frame, and releasing it restarts its upload
    from 0 % — the frustum-flicker hole/pop regression."""
    from types import SimpleNamespace
    from mindmap.app.viewport_splat_refine import PRUNE_STALL_FRAMES
    st, _node = _open(vp, bundle)
    st.visible = np.array([True] + [False] * (st.blocks.n - 1))
    st.prefetch, st.blend, st.blend_prefetch = {}, {}, {}
    st.fade = {}

    def _fake(ready):
        rel = []
        return SimpleNamespace(ready=ready, release=lambda: rel.append(1),
                               _released=rel), rel

    live_rec, live_rel = _fake(False)           # visible block's drawn record
    vp._splat_gpu.entries[st.chunks[(0, st.level)]["sha"]] = {
        "bytes": 1, "last_seen": 0, "resident": True, "rec": live_rec}
    hold_rec, hold_rel = _fake(True)            # off-screen, fully uploaded
    hold_sha = st.chunks[(1, st.level)]["sha"]
    vp._splat_gpu.entries[hold_sha] = {
        "bytes": 2, "last_seen": 0, "resident": True, "rec": hold_rec}
    fresh_rec, fresh_rel = _fake(False)         # off-screen, mid-upload, touched
    fresh_sha = "fresh|8|8"                     # this paint: may flicker back in
    st.chunks[(8, 8)] = {"sha": fresh_sha}
    vp._splat_gpu.entries[fresh_sha] = {
        "bytes": 4, "last_seen": 0, "resident": True, "rec": fresh_rec}
    strand_rec, strand_rel = _fake(False)       # off-screen, stalled: stranded
    strand_sha = "strand|9|9"
    st.chunks[(9, 9)] = {"sha": strand_sha}     # a superseded level record
    vp._splat_gpu.entries[strand_sha] = {
        "bytes": 3, "last_seen": -PRUNE_STALL_FRAMES, "resident": True,
        "rec": strand_rec}

    assert vp._bundle_prune_gpu(st, frame=0) == 1
    assert not vp._splat_gpu.entries[strand_sha]["resident"]
    assert vp._splat_gpu.entries[strand_sha]["rec"] is None
    assert strand_rel == [1]                    # released exactly once
    assert vp._splat_gpu.entries[hold_sha]["resident"]      # ready: kept
    assert vp._splat_gpu.entries[fresh_sha]["resident"]     # fresh partial: kept
    assert fresh_rel == []
    assert vp._splat_gpu.entries[st.chunks[(0, st.level)]["sha"]]["resident"]
    assert live_rel == [] and hold_rel == []
    assert vp.asset_stats["lod_gpu_pruned"] == 1


def test_records_get_a_padded_cull_box(vp, bundle):
    """Cull box = hard centre bbox + 3 sigma of splat reach; it must wrap the
    robust box the LOD choice uses. Full coverage lives in
    tests/unit/test_splat_cull.py (module-size rule for test files too)."""
    st, _node = _open(vp, bundle)
    for b in range(st.blocks.n):
        p = vp._bundle_record(st, b, st.level)
        assert np.all(np.asarray(p["cull_mn"], "f8")
                      < np.asarray(p["bbox_min"], "f8"))   # padded outward
        assert np.all(np.asarray(p["cull_mx"], "f8")
                      > np.asarray(p["bbox_max"], "f8"))
        assert np.all(np.asarray(p["cull_mn"], "f8")
                      <= np.asarray(p["robust_min"], "f8"))
        assert np.all(np.asarray(p["cull_mx"], "f8")
                      >= np.asarray(p["robust_max"], "f8"))


def test_priority_uploads_go_centre_first(vp, bundle):
    """The streaming-upload pre-pass must not follow the painter's order: the
    higher-priority record gets the frame's upload budget first."""
    st, _node = _open(vp, bundle)
    st.prio = np.array([1.0, 9.0])
    order = []

    class _Uploading:
        def __init__(self, sha):
            self.sha, self.ready, self.last_written = sha, False, 0

        def upload(self, left, end):
            order.append(self.sha)
            self.last_written = 0

        def progress(self):
            return 0.0

    shas = {}
    for b in range(2):
        sha = st.chunks[(b, int(st.drawn[b]))]["sha"]
        shas[b] = sha
        vp._splat_gpu.entries[sha] = {"bytes": 0, "last_seen": 0, "resident": True,
                                      "rec": _Uploading(sha)}
    nodes = vp._bundle_draw_nodes()
    vp._splat_priority_uploads(nodes, list(range(len(nodes))), 1, 1 << 20, None)
    assert order == [shas[1], shas[0]]         # block 1 leads: higher priority


def test_cpu_budget_drops_unwanted_records_but_keeps_drawn_ones(vp, bundle):
    st, _node = _open(vp, bundle)
    for b in range(st.blocks.n):
        vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(st.blocks.n)))
    vp.splat_lod_cpu_bytes = 1
    vp._refine_stage_b(st, np.full(st.blocks.n, -1, np.int64), np.zeros(st.blocks.n), 3)
    assert all((b, st.level) in st.chunks for b in range(st.blocks.n))
    assert not any((b, 0) in st.chunks for b in range(st.blocks.n))
    assert all(st.chunks[(b, st.level)]["sha"] in vp._splat_payloads
               for b in range(st.blocks.n))


def test_a_block_with_its_centre_behind_the_eye_stays_visible(vp, bundle):
    """Regression: the block is around the camera (centre behind it, most of the
    box in front). Culling on the centre's depth dropped it: a hole up close."""
    from mindmap.app.viewport_splat_refine import block_boxes
    node = _open(vp, bundle)[1]
    st = vp._splat_bundles[str(bundle)]
    model = np.asarray(vp._bundle_model(node, st), "f8")
    centers, halves = block_boxes(st, model)
    b = 0
    fwd = np.array([0.0, 0.0, -1.0])
    eye = centers[b] + fwd * (0.5 * float(np.min(halves[b])))   # centre now behind the eye
    view = look_at(eye, eye + fwd)
    proj = perspective(60.0, 4 / 3, 0.1, 500.0)
    vp._bundle_refine(proj @ view, view, eye, 600)
    assert (centers[b] - eye) @ fwd < 0
    assert st.visible[b]


def test_a_steady_selection_switches_nothing_once_the_records_are_ready(vp, bundle):
    """Popping gate, in unit form: with the same wanted levels and the wanted
    records ready, repeating the paint-time step makes no level switch."""
    st, _node = _open(vp, bundle)
    for b in range(st.blocks.n):
        vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(st.blocks.n)))
    for b in range(st.blocks.n):
        _ready_state(vp, st.chunks[(b, 0)]["sha"], True)
    levels = np.zeros(st.blocks.n, np.int64)
    vp._refine_stage_b(st, levels, np.zeros(st.blocks.n), 1)
    assert vp.asset_stats["lod_switches"] == st.blocks.n
    vp._refine_stage_b(st, levels, np.zeros(st.blocks.n), 2)
    assert vp.asset_stats["lod_switches"] == 0


def test_a_level_switch_cross_fades_the_old_record_out(vp, bundle):
    import time
    st, _node = _open(vp, bundle)
    coarse = st.level
    vp._bundle_request(st, 0, 0)
    assert _drive(vp, lambda: (0, 0) in st.chunks)
    _ready_state(vp, st.chunks[(0, 0)]["sha"], True)
    _ready_state(vp, st.chunks[(0, coarse)]["sha"], True)
    dist = np.arange(st.blocks.n, dtype="f8") + 1.0
    levels = np.full(st.blocks.n, coarse, np.int64)
    vp._refine_stage_b(st, levels, dist, 1)
    levels[0] = 0
    vp._refine_stage_b(st, levels, dist, 2)
    assert st.drawn[0] == 0 and st.fade[0][0] == coarse
    new_sha, old_sha = st.chunks[(0, 0)]["sha"], st.chunks[(0, coarse)]["sha"]
    nodes = [n for n in vp._bundle_draw_nodes() if n.get("sha") in (new_sha, old_sha)]
    fades = {n["sha"]: n["_fade"] for n in nodes}
    assert set(fades) == {new_sha, old_sha}
    assert max(fades.values()) == 1.0                  # one record is always opaque
    assert all(n["_fading"] for n in nodes)
    st.fade[0] = (coarse, time.perf_counter() - 10.0)      # the fade has run its course
    nodes = [n for n in vp._bundle_draw_nodes() if n.get("sha") in (new_sha, old_sha)]
    assert [n["sha"] for n in nodes] == [new_sha] and nodes[0]["_fade"] == 1.0


def test_the_blend_partner_is_requested_and_drawn_cross_faded(vp, bundle):
    """The ring gradient: a block in its blend band wants its coarser record too,
    and once it is resident both records draw with complementary weights."""
    st, _node = _open(vp, bundle)
    coarse = st.level                                  # 1 in the tiny fixture
    levels = np.array([0, coarse], np.int64)
    hi = np.array([coarse, coarse], np.int64)          # partner of block 0
    s = np.array([0.6, 0.0])
    dist = np.array([1.0, 2.0])
    vp._refine_stage_b(st, levels, dist, 1, hi, s)
    assert (0, 0) in st.futures                        # partner (0, coarse) is Stage A
    assert _drive(vp, lambda: (0, 0) in st.chunks)
    for k in [(0, 0), (0, coarse), (1, coarse)]:
        _ready_state(vp, st.chunks[k]["sha"], True)
    vp._refine_stage_b(st, levels, dist, 2, hi, s)
    assert st.drawn[0] == 0 and st.blend.get(0) == (coarse, 0.6)
    st.fade.pop(0, None)                         # let the temporal switch fade finish
    nodes = [n for n in vp._bundle_draw_nodes() if n["name"].endswith("#0")]
    fine = st.chunks[(0, 0)]["sha"]
    by_sha = {n["sha"]: n for n in nodes}
    assert set(by_sha) == {fine, st.chunks[(0, coarse)]["sha"]}
    assert abs(by_sha[fine]["_fade"] - 0.8) < 1e-9     # primary at 2 (1 - s)
    assert max(n["_fade"] for n in by_sha.values()) == 1.0
    assert all(n["_fading"] for n in by_sha.values())


def test_a_not_yet_resident_blend_partner_only_prefetches(vp, bundle):
    st, _node = _open(vp, bundle)
    coarse = st.level
    vp._bundle_request(st, 0, 0)
    assert _drive(vp, lambda: (0, 0) in st.chunks)
    _ready_state(vp, st.chunks[(0, 0)]["sha"], True)
    _ready_state(vp, st.chunks[(0, coarse)]["sha"], False)   # partner still streaming
    levels = np.array([0, coarse], np.int64)
    hi = np.array([coarse, coarse], np.int64)
    s = np.array([0.5, 0.0])
    vp._refine_stage_b(st, levels, np.array([1.0, 2.0]), 3, hi, s)
    assert st.blend == {} and st.blend_prefetch.get(0) == coarse
    pf = [n for n in vp._bundle_draw_nodes()
          if n.get("_prefetch") and n["sha"] == st.chunks[(0, coarse)]["sha"]]
    assert pf                                            # uploaded ahead of the blend
    _ready_state(vp, st.chunks[(0, coarse)]["sha"], True)
    vp._refine_stage_b(st, levels, np.array([1.0, 2.0]), 4, hi, s)
    assert st.blend.get(0) == (coarse, 0.5) and 0 not in st.blend_prefetch


def test_a_failed_record_does_not_block_later_requests(vp, bundle, monkeypatch):
    """Starvation guard: a permanently failed nearest record used to re-occupy
    the per-paint submit window, so no farther chunk ever loaded."""
    st, _node = _open(vp, bundle)
    import mindmap.app.viewport_splat_refine as ref
    monkeypatch.setattr(ref, "REFINE_SUBMIT", 1)
    st.failed.add((0, 0))
    levels = np.array([0, 0], np.int64)
    vp._refine_stage_b(st, levels, np.array([0.0, 5.0]), 1)
    assert (1, 0) in st.futures
    assert not any(k in st.futures for k in st.failed)


def test_cpu_budget_keeps_blend_partners(vp, bundle):
    st, _node = _open(vp, bundle)
    vp._bundle_request(st, 0, 0)
    vp._bundle_request(st, 1, 0)
    assert _drive(vp, lambda: (0, 0) in st.chunks and (1, 0) in st.chunks)
    coarse = st.level
    st.drawn[0] = 0
    st.blend = {0: (coarse, 0.5)}          # block 0 cross-fades to its coarse record
    vp.splat_lod_cpu_bytes = 1
    vp._bundle_evict(st)
    assert (0, 0) in st.chunks and (0, coarse) in st.chunks   # kept: drawn + partner
    assert (1, 0) not in st.chunks                            # unwanted fine record goes


def test_refine_status_is_none_until_a_bundle_draws(vp, bundle):
    assert vp.refine_status() is None
    st, _node = _open(vp, bundle)
    proj = perspective(60.0, 4 / 3, 0.1, 500.0)
    view = look_at(np.array([0.0, 0.0, 6.0]), np.array([0.0, 0.0, 0.0]))
    vp._bundle_refine(proj @ view, view, np.array([0.0, 0.0, 6.0]), 600)
    refining, visible = vp.refine_status()
    assert 0 <= refining <= visible


def test_refinement_work_does_not_count_as_loading(vp, bundle):
    from concurrent.futures import Future
    _node = _open(vp, bundle)[1]
    st = vp._splat_bundles[str(bundle)]
    st.futures[(0, 0)] = Future()                      # a Stage B decode in flight
    assert vp.asset_report()["pending"] == 0


def test_bundle_order_leaves_the_other_nodes_in_place(vp, bundle):
    _open(vp, bundle)
    nodes = [{"_bundle": True}, {}, {"_bundle": True}, {"_bundle": True}]
    centers = np.array([[0.0, 0, 2], [0.0, 0, 0], [4.0, 0, 0], [-4.0, 0, 0]])
    halves = np.full((4, 3), 0.5)
    order = np.array([3, 0, 1, 2])
    out = vp._bundle_order(nodes, centers, halves, order, [0.0, 0.0, 10.0])
    assert out[2] == 1                                 # the plain node keeps its slot
    assert sorted(out) == [0, 1, 2, 3]
    assert sorted(out[[0, 1, 3]]) == [0, 2, 3]


def test_bundle_refine_runs_the_oracle_on_a_real_camera(vp, bundle):
    st, node = _open(vp, bundle)
    proj = perspective(60.0, 4 / 3, 0.1, 500.0)
    view = look_at(np.array([0.0, 0.0, 6.0]), np.array([0.0, 0.0, 0.0]))
    vp._bundle_refine(proj @ view, view, np.array([0.0, 0.0, 6.0]), 600)
    assert st.prev is not None and st.prev.shape == (st.blocks.n,)
    assert vp.asset_stats["lod_selected_splats"] >= 0
    assert vp.asset_stats["lod_pin_slack"] >= 0.0

"""Detail comes back in full after a camera move (no GL needed)."""

import numpy as np

from mindmap.app import viewport_splat_refine as refine
from mindmap.render.matrix import look_at, perspective
from tests.unit.test_splat_refine import _open, bundle, vp  # noqa: F401  (fixtures)


def test_a_raised_limit_forgets_the_slack_of_the_tighter_one(
        vp, bundle, monkeypatch):  # noqa: F811
    """Moving lowers the limit, which relaxes the near pin. That slack used to
    survive at rest, so the foreground stayed coarse for good (8.2 M splats
    before a nudge of the camera, 5.0 M after it)."""
    st, _node = _open(vp, bundle)
    limit, seen = [1_000_000], []
    real = refine.fit_ramp_budget

    def spy(*a, **k):
        seen.append((k["prev_slack"], k["prev_q"]))
        return real(*a, **k)

    monkeypatch.setattr(refine, "fit_ramp_budget", spy)
    monkeypatch.setattr(refine, "SPLAT_FIT_MIN_S", 0.0)
    monkeypatch.setattr(vp, "_splat_lod_limit", lambda *_a: limit[0],
                        raising=False)
    eye = np.array([0.0, 0.0, 6.0])
    view = look_at(eye, np.zeros(3))
    mvp = perspective(60.0, 1.0, 0.05, 100.0) @ view
    vp._bundle_refine(mvp, view, eye, 600)
    st.pin_slack, st.ramp_q = 2.0, 1.5
    limit[0] = 200_000
    vp._bundle_refine(mvp, view, eye, 600)
    assert seen[-1] == (2.0, 1.5), "a tighter limit keeps its hysteresis"
    st.pin_slack, st.ramp_q = 2.0, 1.5
    limit[0] = 1_000_000
    vp._bundle_refine(mvp, view, eye, 600)
    assert seen[-1] == (0.0, None), "a raised limit must search afresh"


# ------------------------------------------------ stop and go (2026-12-24 report)
def test_slow_moving_frames_never_coarsen_the_near_blocks():
    """The limit fell from 12 M to 2 M splats on every nudge: near blocks went
    from L0 to the coarsest level and streamed back at the next stop."""
    from mindmap.assets.sog_lod_rings import fit_ramp_budget, motion_floor
    counts = np.array([[1000, 500, 250, 120]] * 6)
    need = np.array([0.0, 0.0, 0.0, 1.2, 1.2, 2.2])
    vis = np.ones(6, bool)
    old = fit_ramp_budget(counts, need, vis, 800, min_q=0.0)
    assert (old[2][:3] > 0).all(), "the bare limit does reach the foreground"
    floor = motion_floor(counts, need, vis)
    slack, _q, lo, *_ = fit_ramp_budget(counts, need, vis, floor, min_q=0.0)
    assert slack == 0.0 and list(lo[:3]) == [0, 0, 0]
    assert (lo[3:] <= np.floor(need[3:]) + 1).all()


def test_prominent_blocks_hold_a_loaded_level_while_moving():
    from mindmap.app.splat_residency import hold_foreground
    drawn = np.array([0, 0, 0, 2, 0])
    want = np.array([1, 2, 1, 1, -1])
    lo, s = hold_foreground(drawn, want, np.full(5, 0.5),
                            np.array([9.0, 8.0, 1.0, 7.0, 99.0]),
                            np.array([1, 2, 1, 1, 0]), most=3)
    assert list(lo) == [0, 2, 1, 1, -1]     # one step held; two steps, far, finer: not
    assert list(s) == [0.0, 0.5, 0.5, 0.5, 0.5]
    assert list(want) == [1, 2, 1, 1, -1], "the stored fit must not change"
    # a bigger drop that only frame time asks for stops at the screen-size level
    assert hold_foreground([0], [4], [0.5], [1.0], [0])[0][0] == 0
    assert hold_foreground([0], [4], [0.5], [1.0], [2])[0][0] == 2


def test_a_block_turning_into_view_is_not_judged_as_hidden(
        vp, bundle, monkeypatch):  # noqa: F811
    """Hidden blocks behind the eye count 5 x farther. That verdict stayed frozen
    in the fit, so a near block panned back into view fell to the coarsest."""
    st, _node = _open(vp, bundle)
    monkeypatch.setattr(vp, "_splat_lod_limit", lambda *_a: 10 ** 9, raising=False)
    model = np.asarray(vp._bundle_model(vp.asset_nodes[0], st), "f8")
    aim = refine.block_boxes(st, model)[0].mean(axis=0)
    eye = aim + [0.0, 0.0, 6.0]
    view = look_at(eye, aim)
    mvp = perspective(60.0, 1.0, 0.05, 100.0) @ view
    vp._bundle_refine(mvp, view, eye, 600)
    n, coarse = st.blocks.n, st.level
    st.fit["behind"] = np.ones(n, bool)
    st.fit["lo"] = np.full(n, coarse)
    st.drawn[:] = 0
    asked = []
    monkeypatch.setattr(vp, "_refine_stage_b",
                        lambda _st, lo, *_a: asked.append(np.array(lo)))
    monkeypatch.setattr(refine, "SPLAT_FIT_MIN_S", 1e9)     # re-fit throttled
    vp._bundle_refine(mvp, view, eye, 600)
    assert st.visible.any() and (asked[-1][st.visible] == 0).all()
    monkeypatch.setattr(refine, "SPLAT_FIT_MIN_S", 0.0)     # ... and then due
    vp._bundle_refine(mvp, view, eye, 600)
    assert not (st.fit["behind"] & st.visible).any()


def test_shed_waits_for_the_wanted_record_unless_memory_is_short():
    from mindmap.app.splat_residency import shed
    counts = np.array([[1000, 500, 250, 10]])
    args = (counts, np.array([0]), np.array([1]), None,
            lambda b: [True, False, False, True], 500, 9)
    assert shed(*args, 1) == {}
    assert shed(*args) == {0: 3}


def test_replaced_records_stay_warm_while_the_atlas_has_room(monkeypatch):
    from tests.unit.test_splat_residency import _paint, _rig
    for capacity, warm in ((4000, True), (480, False)):
        vp, st = _rig(3, capacity, 0, monkeypatch)
        for f in range(4):
            _paint(vp, st, [0] * 3, f)
        for f in range(4, 60):
            _paint(vp, st, [1] * 3, f)
        assert list(st.drawn) == [1] * 3
        assert all(vp._atlas.ready(f"{b}:0") for b in range(3)) is warm

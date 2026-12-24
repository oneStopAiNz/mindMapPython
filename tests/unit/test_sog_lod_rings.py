"""Ramp LOD oracle (assets/sog_lod_rings.py): pure numpy."""

import numpy as np

from mindmap.assets.sog_lod_rings import (BLEND_BAND, SLACK_RELEASE,
                                          boundary_radii, fit_ramp_budget,
                                          fit_ramp_q, level_need, ramp_select,
                                          ramp_total)


def _counts(n, levels):
    # level l holds 2**(levels-1-l) * 100 splats per block (halving per level)
    return np.array([[100 * 2 ** (levels - 1 - l) for l in range(levels)]] * n, np.int64)


def test_level_need_grows_with_distance_and_is_flat_for_in_block():
    counts = _counts(4, 7)
    r = np.full(4, 0.1)
    d = np.array([0.0, 20.0, 40.0, 60.0])
    need = level_need(counts, d, r, scale=1.0, focal_px=780.0, target_px=1.0)
    assert need[0] == 0.0                      # eye inside the box: splats at the eye
    assert need[1] < need[2] < need[3]
    assert need[3] <= 6.0                      # capped at the coarsest level
    # doubling the distance always lifts the level by 2: counts halve per level,
    # so a coarser level's splats are sqrt(2) wider
    dd = np.array([20.0, 40.0])
    n2 = level_need(_counts(2, 7), dd, np.full(2, 0.1), scale=1.0, focal_px=780.0,
                    target_px=1.0)
    assert np.isclose(n2[1] - n2[0], 2.0)


def test_need_clamps_to_the_levels_a_block_actually_has():
    counts = np.array([[800, 400, -1, -1]], np.int64)
    need = level_need(counts, np.array([5.0]), np.array([0.1]), 1.0, 780.0)
    assert 0 <= need[0] <= 1


def test_ramp_select_offsets_need_by_q_and_blends_over_the_band():
    counts = _counts(4, 5)
    need = np.array([2.0, 2.6, 2.8, 3.2])
    vis = np.ones(4, bool)
    lo, hi, s = ramp_select(counts, need, vis, 0.0, band=BLEND_BAND)
    assert lo.tolist() == [2, 2, 2, 3]
    assert hi.tolist() == [3, 3, 3, 4]
    assert s[0] == 0.0 and 0.0 < s[1] < s[2] < 1.0 and s[3] < 0.2
    lo2, hi2, s2 = ramp_select(counts, need, vis, 1.0, band=BLEND_BAND)
    assert lo2.tolist() == [3, 3, 3, 4]        # q=1 pushes the whole ramp coarser


def test_the_q_gate_pins_fine_need_blocks_at_their_finest_level():
    """need ~ 0 blocks (splats already >= 1 px at the finest level) must not be
    coarsened by budget pressure: the gate keeps them at L0 whatever q fits."""
    counts = _counts(4, 7)
    need = np.array([0.0, 0.0, 2.0, 6.0])
    vis = np.ones(4, bool)
    lo, hi, s = ramp_select(counts, need, vis, 2.0)
    assert lo[0] == 0 and lo[1] == 0           # pinned at the finest level
    assert lo[2] == 4 and lo[3] == 6           # far field pays for the budget
    # half-gate at need=0.5 (NEAR_KEEP=1): q applies at 50 % strength
    lo5, _, _ = ramp_select(counts, np.array([0.5]), np.array([True]), 2.0)
    assert lo5[0] == 1


def test_invisible_blocks_draw_nothing():
    counts = _counts(2, 3)
    lo, hi, s = ramp_select(counts, np.zeros(2), np.array([True, False]), 0.0)
    assert lo.tolist() == [0, -1] and s[1] == 0.0


def test_the_blend_is_continuous_across_a_level_boundary():
    """No pop: the weight the coarser record carries just before a boundary is
    the weight the same record carries as primary just after it."""
    counts = _counts(2, 5)
    vis = np.ones(2, bool)
    need = np.array([0.999, 1.001])
    lo, hi, s = ramp_select(counts, need, vis, 0.0)
    w_before = s[0]                            # level 1 as secondary (lo == 0)
    w_after = 1.0 - s[1]                       # level 1 as primary (lo == 1)
    assert lo.tolist() == [0, 1]
    assert abs(w_before - 1.0) < 1e-3 and abs(w_after - 1.0) < 1e-3


def test_coarsest_level_never_blends_to_a_missing_record():
    counts = _counts(1, 4)
    lo, hi, s = ramp_select(counts, np.array([3.5]), np.array([True]), 0.0)
    assert lo[0] == 3 and hi[0] == 3 and s[0] == 0.0


def test_ramp_total_counts_both_records_while_blending():
    counts = _counts(2, 5)                      # rows: [1600, 800, 400, 200, 100]
    lo = np.array([1, 1])
    hi = np.array([2, 2])
    assert ramp_total(counts, lo, hi, np.zeros(2)) == 2 * 800
    assert ramp_total(counts, lo, hi, np.array([0.5, 1.0])) == 2 * 800 + 2 * 400
    assert ramp_total(counts, np.array([1, -1]), hi, np.array([0.5, 0.5])) == 800 + 400


def test_fit_is_the_smallest_offset_inside_the_budget():
    rng = np.random.default_rng(3)
    counts = _counts(40, 5)
    need = rng.uniform(0, 4, 40)
    vis = np.ones(40, bool)
    budget = ramp_total(counts, *ramp_select(counts, need, vis, 1.0))
    q, lo, hi, s, tot, over = fit_ramp_q(counts, need, vis, budget)
    assert not over and tot <= budget
    assert ramp_total(counts, *ramp_select(counts, need, vis, q - 0.5)) > budget


def test_fit_spreads_the_budget_over_distance_instead_of_collapsing():
    """The old ring model put 101/126 heavy-scene blocks at the coarsest level:
    one width step changed the cost exponentially. With need + a continuous q the
    same budget yields a gradient over ALL levels and only a minority coarse."""
    counts = _counts(60, 7)                     # L0 = 6400 per block
    need = np.linspace(0.0, 6.0, 60)           # distance-sorted detail need
    vis = np.ones(60, bool)
    budget = 60_000
    q, lo, hi, s, tot, over = fit_ramp_q(counts, need, vis, budget)
    assert not over and tot <= budget
    hist = np.bincount(lo[vis], minlength=7)
    assert hist[-1] < 60 // 2                  # not everything at the coarsest
    assert (hist[:-1]).sum() > 0               # real detail somewhere
    # power law, not an exponential cliff: one whole q step cannot more than
    # quarter the cost (the ring model's single width step swung 6x+)
    t1 = ramp_total(counts, *ramp_select(counts, need, vis, q + 1.0))
    t0 = tot
    assert t1 <= t0 and t1 > t0 * 0.25


def test_fit_reports_when_even_the_coarsest_ramp_is_over_budget():
    counts = _counts(10, 3)
    # need >= NEAR_KEEP so the q gate is fully open (need-0 blocks are pinned by
    # design and can never be made to fit a too-small budget)
    q, lo, hi, s, tot, over = fit_ramp_q(counts, np.full(10, 3.0), np.ones(10, bool),
                                         budget=1)
    assert over and tot > 1
    assert (lo == 2).all()                     # coarsest everywhere


def test_fit_pinned_foreground_reports_over_without_coarsening():
    counts = _counts(6, 4)
    q, lo, hi, s, tot, over = fit_ramp_q(counts, np.zeros(6), np.ones(6, bool),
                                         budget=1)
    assert over and (lo == 0).all()   # near blocks keep their best data; the
                                      # shortfall is only reported, never forced


def test_fit_lets_everything_go_fine_when_the_budget_affords_it():
    counts = _counts(6, 4)
    need = np.full(6, 0.5)
    q, lo, hi, s, tot, over = fit_ramp_q(counts, need, np.ones(6, bool),
                                         budget=int(counts[:, 0].sum()))
    assert not over and tot <= int(counts[:, 0].sum())
    assert (lo == 0).all()                     # everything at the finest level


def test_a_small_q_change_keeps_last_paints_q():
    rng = np.random.default_rng(5)
    counts = _counts(50, 5)
    need = rng.uniform(0, 4, 50)
    vis = np.ones(50, bool)
    budget = ramp_total(counts, *ramp_select(counts, need, vis, 1.0))
    q0 = fit_ramp_q(counts, need, vis, budget)[0]
    q1 = fit_ramp_q(counts, need, vis, budget, prev_q=q0 * 0.5 + 0.5)[0]
    assert q1 == q0 * 0.5 + 0.5                # inside the hysteresis band: kept
    q2 = fit_ramp_q(counts, need, vis, budget, prev_q=q0 + 1.0)[0]
    assert abs(q2 - q0) < 0.02                 # far outside the band: refit


def test_boundary_radii_grow_by_sqrt2_per_level():
    counts = _counts(4, 7)
    r = np.full(4, 0.1)
    d = boundary_radii(counts, r, scale=2.0, focal_px=780.0, q=0.0)
    assert len(d) == 6
    ratios = np.array(d[1:]) / np.array(d[:-1])
    assert np.allclose(ratios, np.sqrt(2.0))
    assert all(x > 0 for x in d)               # geometric, increasing outward


# ------------------------------------------------ View ▸ Max Splat LOD (cap)
def test_level_need_clamps_to_the_cap():
    counts = _counts(3, 7)
    r = np.full(3, 0.1)
    d = np.array([5.0, 60.0, 4000.0])
    open_needs = level_need(counts, d, r, 1.0, 780.0)
    capped = level_need(counts, d, r, 1.0, 780.0, min_level=4)
    assert (capped >= 4.0).all() and (capped <= 6.0).all()
    assert np.any(capped > open_needs)         # near field lifted to the cap
    assert capped[2] == open_needs[2]          # far field already coarser


def test_cap_confines_the_selection_and_the_blend_partner():
    counts = _counts(4, 7)
    need = np.array([0.0, 2.0, 4.0, 6.5])
    vis = np.ones(4, bool)
    lo, hi, _s = ramp_select(counts, need, vis, 0.0, min_level=3)
    assert lo.tolist() == [3, 3, 4, 6]         # nothing finer than L3 loads
    assert (np.asarray(hi) >= 3).all()         # the blend partner stays inside
    # a block AT the cap is pinned there by the near-gate (need - floor = 0):
    # budget pressure moves it no finer and no coarser
    lo2, _hi2, _s2 = ramp_select(counts, np.array([3.0]), np.array([True]),
                                 2.0, min_level=3)
    assert lo2[0] == 3


def test_fit_with_a_cap_stops_at_the_capped_level():
    counts = _counts(40, 7)                    # L0 = 6400, L3 = 1600 per block
    vis = np.ones(40, bool)
    budget = 64_000                            # exactly "everything at L3"
    _q, lo_o, _hi, _s, _t, over_o = fit_ramp_q(counts, np.zeros(40), vis, budget)
    assert over_o and (lo_o == 0).all()        # uncapped: near-pin keeps L0, short
    _q, lo_c, hi_c, _s, tot_c, over_c = fit_ramp_q(counts, np.zeros(40), vis,
                                                   budget, min_level=3)
    assert not over_c and tot_c <= budget      # capped: the fit becomes feasible
    assert (lo_c == 3).all() and (hi_c >= 3).all()


def test_cap_never_picks_a_level_the_block_does_not_have():
    counts = np.array([[-1, -1, 400, 200]], np.int64)          # present 2..3
    lo, hi, _s = ramp_select(counts, np.array([0.0]), np.array([True]), 0.0)
    assert lo[0] == 2 and hi[0] == 3           # cap below the data: first present
    counts = np.array([[800, 400, 200, 100, -1, -1]], np.int64)  # present 0..3
    lo, hi, _s = ramp_select(counts, np.array([0.5]), np.array([True]), 0.0,
                             min_level=5)
    assert lo[0] == 3 and hi[0] == 3           # empty window: own coarsest, not L0


def test_boundary_radii_blank_levels_above_the_cap():
    counts = _counts(4, 7)
    r = np.full(4, 0.1)
    full = boundary_radii(counts, r, scale=2.0, focal_px=780.0, q=0.0)
    capped = boundary_radii(counts, r, 2.0, 780.0, 0.0, min_level=3)
    assert len(capped) == len(full) == 6
    assert capped[:3] == [0.0, 0.0, 0.0]       # no r1..r3 crossings under an L3 cap
    assert capped[3:] == full[3:]              # colours stay aligned by position


# ---- pin slack: the budget as an enforceable ceiling (flight capture 2026-12-24)

def test_pin_slack_coarsens_only_the_pinned_blocks():
    counts = _counts(4, 7)
    need = np.array([0.0, 0.0, 2.0, 6.0])
    vis = np.ones(4, bool)
    lo0, _hi, _s = ramp_select(counts, need, vis, 2.0, pin_slack=0.0)
    lo2, _hi, _s = ramp_select(counts, need, vis, 2.0, pin_slack=2.0)
    assert lo0[0] == 0 and lo0[1] == 0         # pinned without slack (old contract)
    assert lo2[0] == 2 and lo2[1] == 2         # fully pinned: exactly +slack
    assert lo2[2] == lo0[2] and lo2[3] == lo0[3]   # gated blocks untouched


def test_fit_ramp_budget_reaches_an_otherwise_unreachable_budget():
    """The flight-capture failure: every block pinned at L0 (eye inside the
    boxes) and a budget below the pinned floor. Without slack the fit is
    over-budget forever; with the searched slack it lands exactly at the
    level where the mix fits."""
    counts = _counts(20, 7)                    # L0 6400 ... L6 100 per block
    need = np.zeros(20)                        # all fully pinned
    vis = np.ones(20, bool)
    _q, _lo, _hi, _s, _tot, over = fit_ramp_q(counts, need, vis, 2500)
    assert over                                # the old oracle CANNOT pay
    slack, q, lo, _hi, _s, tot, over = fit_ramp_budget(counts, need, vis, 2500)
    assert not over and tot <= 2500 and slack == 6.0
    assert (lo == 6).all()                     # coarsest (and it fits: 2000)
    # the smallest slack that fits, not the coarsest: slack 5 costs 20*200 =
    # 4000, so a 4200 budget stops there
    slack5, _q, lo5, _hi, _s, tot5, over5 = fit_ramp_budget(counts, need, vis, 4200)
    assert not over5 and slack5 == 5.0 and tot5 == 4000 and (lo5 == 5).all()


def test_fit_ramp_budget_noop_when_the_gated_fit_fits():
    """Ample budget: identical to fit_ramp_q, slack stays 0 (behaviour freeze)."""
    rng = np.random.default_rng(5)
    counts = _counts(40, 5)
    need = rng.uniform(0, 4, 40)
    vis = np.ones(40, bool)
    budget = 40 * 1600                          # every block at its finest
    q_ref, lo_ref = fit_ramp_q(counts, need, vis, budget)[:2]
    slack, q, lo = fit_ramp_budget(counts, need, vis, budget)[:3]
    assert slack == 0.0 and q == q_ref and (lo == lo_ref).all()


def test_fit_ramp_budget_tightens_slack_only_with_a_release_margin():
    """Hysteresis: prev slack is kept while the fit stays inside the SLACK_RELEASE
    band, so the governor's x1.35 budget steps do not flip-flop the pin."""
    counts = _counts(20, 7)
    need = np.zeros(20)
    vis = np.ones(20, bool)
    # slack 2 costs 20*1600 = 32000: with budget 33000 the fit is inside the
    # release band (32000 > SLACK_RELEASE*33000) -> prev slack stays (no flip-flop)
    assert 32000 > SLACK_RELEASE * 33000
    slack, _q, lo, _hi, _s, tot, over = fit_ramp_budget(
        counts, need, vis, 33000, prev_slack=3.0)
    assert not over and slack == 3.0 and tot == 16000 and (lo == 3).all()
    # a budget that gives slack 2's cost a real margin -> tighten one rung, and
    # no further (slack 1's 64000 does not fit 60000)
    slack2 = fit_ramp_budget(counts, need, vis, 60000, prev_slack=3.0)
    assert slack2[0] == 2.0 and (slack2[2] == 2).all()
    # over-budget at prev: coarsen immediately (no band on the safety side)
    slack_up = fit_ramp_budget(counts, need, vis, 16500, prev_slack=2.0)
    assert slack_up[0] == 3.0 and slack_up[5] == 16000 and not slack_up[6]


def test_fit_ramp_budget_carries_q_hysteresis_into_the_search():
    counts = _counts(20, 7)
    need = np.linspace(0.0, 6.0, 20)
    vis = np.ones(20, bool)
    q0 = fit_ramp_budget(counts, need, vis, 20_000)[1]
    slack, q1 = fit_ramp_budget(counts, need, vis, 20_000, prev_q=q0,
                                prev_slack=0.0)[:2]
    assert abs(q1 - q0) <= 1e-9                # same answer, stable

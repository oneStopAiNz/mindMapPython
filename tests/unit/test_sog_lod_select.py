"""LOD selection oracle (assets/sog_lod_select.py): pure numpy, no GL.

Covers the projected area, the density target, the one-sided hysteresis band,
the far-first drawn-splat budget, invisible and missing-level handling, and the
tree helpers on the committed tiny bundle fixture.
"""

from pathlib import Path

import numpy as np
import pytest

from mindmap.assets import sog_lod_select as sel
from mindmap.assets.sog_lod_tree import load_lod_index

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny" / "lod-meta.json"
L3 = np.array([[1000, 500, 250]], np.int64)     # one leaf, three levels
ONE = np.array([True])


def _pick(counts, area, target=1.0, prev=None, budget=10**9, dist=(1.0,), vis=ONE):
    return sel.select_levels(counts, np.array([area], "f8"), np.array(dist, "f8"),
                             vis, target, budget, prev=prev).levels[0]


# ------------------------------------------------------------ projection
def test_projected_area_of_a_sphere_at_a_known_distance():
    # vp_h 600, fov 60 deg -> px per unit at depth 1 is 300 / tan(30 deg)
    area, depth, dist = sel.project_area([[0.0, 0.0, -10.0]], [[1.0, 0.0, 0.0]],
                                         [0.0, 0.0, 0.0], [0.0, 0.0, -1.0], 60.0, 600.0)
    r_px = 1.0 * (300.0 / np.tan(np.radians(30.0))) / 10.0
    assert area[0] == pytest.approx(np.pi * r_px * r_px)
    assert depth[0] == pytest.approx(10.0) and dist[0] == pytest.approx(10.0)


def test_area_shrinks_with_distance_and_behind_eye_has_negative_depth():
    centers = np.array([[0, 0, -5.0], [0, 0, -20.0], [0, 0, 5.0]])
    half = np.ones((3, 3))
    area, depth, _ = sel.project_area(centers, half, [0, 0, 0], [0, 0, -1], 60, 600)
    assert area[0] > area[1] > 0
    assert depth[2] < 0


# ------------------------------------------------------------ density target
def test_close_leaf_takes_the_finest_level_and_far_leaf_the_coarsest():
    assert _pick(L3, 2000.0) == 0          # 0.5 splats/px at level 0
    assert _pick(L3, 800.0) == 1           # level 0 = 1.25 > 1, level 1 = 0.625
    assert _pick(L3, 100.0) == 2           # nothing meets 1.0: coarsest


def test_chosen_density_meets_the_target_when_possible():
    for area in np.geomspace(50, 5000, 40):
        lv = _pick(L3, float(area))
        assert L3[0, lv] / area <= 1.0 or lv == 2


def test_sweep_from_far_to_near_never_gets_coarser():
    levels = [_pick(L3, a) for a in np.geomspace(20, 20000, 60)]
    assert levels == sorted(levels, reverse=True)


# ------------------------------------------------------------ hysteresis
COUNTS = np.array([[2200, 1100, 550]], np.int64)


def test_band_holds_the_finer_level_when_within_25_percent_over_target():
    # area 1000: densities 2.2 / 1.1 / 0.55; finest valid = level 2
    assert _pick(COUNTS, 1000.0) == 2
    assert _pick(COUNTS, 1000.0, prev=1) == 1      # 1.1 <= 1.25: holds
    assert _pick(COUNTS, 1000.0, prev=0) == 2      # 2.2 > 1.25: coarsens


def test_band_holds_the_coarser_level_when_refining_is_not_yet_allowed():
    # area 1833: density 1.2 at level 0, 0.6 at level 1 -> candidate 1
    assert _pick(COUNTS, 2200.0 / 1.2) == 1
    assert _pick(COUNTS, 2200.0 / 1.2, prev=0) == 0   # 1.2 <= 1.25: holds


def test_refines_as_soon_as_a_finer_level_fits_the_target():
    # area 1500: densities 1.47 / 0.73 / 0.37 -> candidate 1
    assert _pick(COUNTS, 1500.0, prev=2) == 1


def test_same_area_gives_different_levels_depending_on_the_path():
    area = 2200.0 / 1.2
    from_above = _pick(COUNTS, area, prev=2)       # coming from far
    from_below = _pick(COUNTS, area, prev=0)       # coming from near
    assert (from_above, from_below) == (1, 0)


def test_a_slow_sweep_changes_level_at_most_once_per_threshold():
    areas = np.concatenate([np.geomspace(20000, 100, 200), np.geomspace(100, 20000, 200)])
    prev, changes = None, 0
    for a in areas:
        lv = _pick(L3, float(a), prev=prev)
        if prev is not None and lv != prev:
            changes += 1
        prev = lv
    assert changes <= 4        # two thresholds, crossed once each way


# ------------------------------------------------------------ budget
def test_budget_coarsens_the_farthest_leaves_first():
    counts = np.array([[1000, 500], [1000, 500], [1000, 500]], np.int64)
    area = np.array([2000.0, 2000.0, 2000.0])       # every leaf wants level 0
    dist = np.array([1.0, 2.0, 9.0])
    s = sel.select_levels(counts, area, dist, np.ones(3, bool), 1.0, 2500)
    assert list(s.levels) == [0, 0, 1]
    assert s.drawn == 2500 and not s.over_budget


def test_budget_that_cannot_be_met_puts_everything_on_the_coarsest_level():
    counts = np.array([[1000, 500], [1000, 500]], np.int64)
    s = sel.select_levels(counts, np.array([2000.0, 2000.0]), np.array([1.0, 2.0]),
                          np.ones(2, bool), 1.0, 100)
    assert list(s.levels) == [1, 1]
    assert s.drawn == 1000 and s.over_budget


def test_budget_is_not_touched_when_it_fits():
    counts = np.array([[1000, 500]] * 4, np.int64)
    s = sel.select_levels(counts, np.full(4, 2000.0), np.arange(4.0),
                          np.ones(4, bool), 1.0, 4000)
    assert list(s.levels) == [0, 0, 0, 0] and s.drawn == 4000


# ------------------------------------------------------------ near-first full res
def test_spare_budget_raises_the_nearest_blocks_to_full_resolution():
    counts = np.array([[1000, 500, 250]] * 3, np.int64)
    area = np.full(3, 100.0)                         # every block lands on the coarsest level
    dist = np.array([5.0, 1.0, 9.0])
    s = sel.select_levels(counts, area, dist, np.ones(3, bool), 1.0, 10**9, near_full=1)
    assert list(s.levels) == [2, 0, 2]               # only the nearest one is raised


def test_near_first_stops_at_the_budget():
    counts = np.array([[1000, 500, 250]] * 2, np.int64)
    s = sel.select_levels(counts, np.full(2, 100.0), np.array([1.0, 2.0]),
                          np.ones(2, bool), 1.0, 1000, near_full=2)
    # both go one level finer (+250 each fills the budget); neither reaches level 0 (+500)
    assert list(s.levels) == [1, 1] and s.drawn == 1000 and not s.over_budget


def test_near_first_skips_invisible_blocks():
    counts = np.array([[1000, 500, 250]] * 2, np.int64)
    s = sel.select_levels(counts, np.full(2, 100.0), np.array([1.0, 2.0]),
                          np.array([False, True]), 1.0, 10**9, near_full=2)
    assert list(s.levels) == [-1, 0]


def test_near_full_off_leaves_the_density_selection_alone():
    counts = np.array([[1000, 500, 250]] * 2, np.int64)
    s = sel.select_levels(counts, np.full(2, 100.0), np.array([1.0, 2.0]),
                          np.ones(2, bool), 1.0, 10**9)
    assert list(s.levels) == [2, 2]


# ------------------------------------------------------------ visibility & gaps
def test_invisible_leaves_are_not_drawn_and_do_not_count():
    counts = np.array([[1000, 500], [1000, 500]], np.int64)
    s = sel.select_levels(counts, np.full(2, 2000.0), np.array([1.0, 2.0]),
                          np.array([True, False]), 1.0, 10**9)
    assert list(s.levels) == [0, -1] and s.drawn == 1000


def test_a_missing_level_is_never_chosen():
    counts = np.array([[-1, 500, 250]], np.int64)   # no finest slice for this leaf
    assert _pick(counts, 2000.0) == 1               # 500/2000 = 0.25 <= 1
    assert _pick(counts, 100.0) == 2                # coarsest existing level


def test_selection_is_deterministic():
    counts = np.array([[1000, 500, 250]] * 5, np.int64)
    area = np.array([3000.0, 800.0, 90.0, 500.0, 2000.0])
    dist = np.arange(5.0)
    a = sel.select_levels(counts, area, dist, np.ones(5, bool), 1.0, 2000)
    b = sel.select_levels(counts, area, dist, np.ones(5, bool), 1.0, 2000)
    assert np.array_equal(a.levels, b.levels) and a.drawn == b.drawn


# ------------------------------------------------------------ tree helpers
def test_fixture_counts_and_bounds_match_the_index():
    index = load_lod_index(FIX)
    counts = sel.level_counts(index)
    assert counts.shape == (len(index.leaves), index.lod_levels)
    assert counts[:, 0].sum() == index.counts[0]
    assert counts[:, 1].sum() == index.counts[1]
    mn, mx = sel.leaf_bounds(index)
    assert mn.shape == mx.shape == (len(index.leaves), 3)
    assert np.all(mx >= mn)

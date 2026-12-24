"""Adaptive detail policy: the frame-time / memory controller of LOD bundle
scenes (app/splat_lod_control.py) and the related config knobs. No GL.
"""

import pytest

from mindmap.app.splat_lod_control import (CEILING_MAX, FLOOR, REST_AFTER,
                                           LodController, ceiling)
from mindmap.assets.sog_lod_rings import fit_ramp_budget
from mindmap.config import (splat_lod_behind_penalty, splat_stochastic,
                            splat_stochastic_samples)

CEIL = 12_000_000


def _fly(ctl, seconds, cost, t=0.0, want=CEIL):
    """Move the camera on a simulated GPU; drawn follows the limit at once."""
    trace = []
    end = t + seconds
    while t < end:
        drawn = min(want, ctl.limit or CEIL)
        t += cost(drawn) / 1000.0
        trace.append(ctl.tick(t, True, drawn, CEIL))
    return t, trace


def test_a_fast_enough_machine_keeps_full_detail_while_moving():
    _t, trace = _fly(LodController(), 5, lambda n: 4 + n / 1e6)
    assert set(trace) == {CEIL}


def test_slow_frames_settle_at_a_count_that_fits_without_oscillating():
    cost = lambda n: 6 + 3.0 * n / 1e6                      # noqa: E731
    _t, trace = _fly(LodController(), 10, cost)
    assert cost(trace[-1]) <= 16.7 * 1.25
    assert trace[-1] >= FLOOR
    assert len(set(trace[len(trace) // 3:])) == 1           # settled, then still


def test_uneven_input_still_counts_as_motion():
    """Poses that change only every other paint must not hide slow frames."""
    ctl = LodController()
    for i in range(40):
        ctl.tick(i * 0.08, i % 2 == 0, ctl.limit or CEIL, CEIL)
    assert ctl.limit < CEIL


def test_rest_returns_to_full_detail_and_short_pauses_do_not():
    ctl = LodController()
    t, trace = _fly(ctl, 5, lambda n: 6 + 3.0 * n / 1e6)
    low = trace[-1]
    assert low < CEIL
    assert ctl.tick(t + REST_AFTER / 2, False, low, CEIL) == low
    assert ctl.tick(t + REST_AFTER * 2, False, low, CEIL) == CEIL


def test_cutting_stops_when_splats_are_not_what_costs_the_time():
    _t, trace = _fly(LodController(), 10, lambda n: 60.0)
    assert min(trace) >= CEIL / 4                           # one try, no more


def test_idle_gaps_are_not_frames():
    ctl = LodController()
    for i in range(20):
        ctl.tick(i * 2.0, True, CEIL, CEIL)
    assert ctl.limit == CEIL and ctl.frame_ms() is None


def test_ceiling_follows_memory_and_an_optional_number():
    assert ceiling(10_000_000, 20_000_000) == 6_000_000
    assert ceiling(10 ** 9, 20_000_000) == CEILING_MAX
    assert ceiling(10 ** 9, 3_000_000) == 3_000_000


def test_spare_budget_never_buys_sub_pixel_splats():
    import numpy as np
    counts = np.array([[100, 50, 10]] * 2)
    need, vis = np.array([1.0, 2.0]), np.array([True, True])
    lo = fit_ramp_budget(counts, need, vis, 10 ** 9, min_q=0.0)[2]
    assert list(lo) == [1, 2]
    assert list(fit_ramp_budget(counts, need, vis, 10 ** 9)[2]) == [0, 0]


def test_behind_penalty_config_default_and_validation():
    assert splat_lod_behind_penalty({"splat": {}}) == 5.0   # web parity default
    assert splat_lod_behind_penalty({"splat": {"lod_behind_penalty": 1}}) == 1.0
    assert splat_lod_behind_penalty({"splat": {"lod_behind_penalty": 7.5}}) == 7.5
    with pytest.raises(ValueError):
        splat_lod_behind_penalty({"splat": {"lod_behind_penalty": 0}})
    with pytest.raises(ValueError):
        splat_lod_behind_penalty({"splat": {"lod_behind_penalty": 11}})
    with pytest.raises(ValueError):
        splat_lod_behind_penalty({"splat": {"lod_behind_penalty": True}})


def test_stochastic_config_default_off_and_validated():
    assert splat_stochastic({"splat": {}}) is False        # P6 default OFF
    assert splat_stochastic({"splat": {"stochastic": True}}) is True
    with pytest.raises(ValueError):
        splat_stochastic({"splat": {"stochastic": "yes"}})
    assert splat_stochastic_samples({"splat": {}}) == 64
    assert splat_stochastic_samples({"splat": {"stochastic_samples": 32}}) == 32
    with pytest.raises(ValueError):
        splat_stochastic_samples({"splat": {"stochastic_samples": 2}})
    with pytest.raises(ValueError):
        splat_stochastic_samples({"splat": {"stochastic_samples": 999}})

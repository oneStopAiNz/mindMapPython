"""Supersplat-viewer parity policy (2026-12-24): the adaptive LOD-budget
governor for bundle scenes and the behind-camera LOD penalty config knob.
No GL — the governor is pure arithmetic on the survivor EMA; the penalty is a
validated config value consumed by the ramp selection in viewport_splat_refine.
"""

import pytest

from mindmap.app.viewport_splat_lod import (SPLAT_BUDGET_FLOOR, SplatLodMixin)
from mindmap.config import (splat_lod_behind_penalty, splat_stochastic,
                            splat_stochastic_samples)


class _VP(SplatLodMixin):
    pass


def test_budget_governor_shrinks_when_over_target():
    vp = _VP()
    vp.splat_detail_mode = "adaptive120"          # 1.1 M survivor target
    vp._splat_budget_scale = 1.0
    for _ in range(6):                            # past the 2-sample cooldown
        vp._splat_budget_step(3_000_000)
    assert vp._splat_budget_scale < 1.0


def test_budget_governor_floors_and_recovers():
    vp = _VP()
    vp.splat_detail_mode = "adaptive120"
    for _ in range(900):
        vp._splat_budget_step(3_000_000)
    assert vp._splat_budget_scale == pytest.approx(SPLAT_BUDGET_FLOOR)
    # survivors fall below the deadband -> scale climbs back toward 1.0, capped.
    # From the 0.015 floor that is ~40 creeps x the 12-sample raise wait.
    for _ in range(900):
        vp._splat_budget_step(100_000)
    assert vp._splat_budget_scale == pytest.approx(1.0)


def test_budget_governor_noop_in_fixed_mode():
    vp = _VP()
    vp.splat_detail_mode = "full"
    assert vp._splat_budget_step(3_000_000) is False
    assert vp._splat_budget_scale == 1.0


def test_budget_ratchet_coarsen_is_never_waited():
    """Safety side bypasses the raise cooldown: a fresh overload (camera
    enters dense geometry) must coarsen on the next sample, not after the
    creep wait."""
    vp = _VP()
    vp.splat_detail_mode = "adaptive120"
    vp._splat_budget_scale = 1.0
    vp._splat_budget_wait = 99                  # pretend a raise just happened
    assert vp._splat_budget_step(3_000_000) is True
    assert vp._splat_budget_scale < 1.0
    assert vp._splat_budget_wait == 98          # coarsen does not re-arm it


def test_budget_ratchet_raises_slowly_and_band_gated():
    """Just-under-target survivors (band 1.25..1.6) must NOT creep the budget
    up — the old symmetric loop turned that deadband into a 0.8 M<->5 M
    saw-tooth. And a raise is x1.12, re-arming the wait."""
    vp = _VP()
    vp.splat_detail_mode = "adaptive120"        # 1.1 M target
    vp._splat_budget_scale = 0.5
    vp._splat_budget_wait = 0
    vp._splat_budget_ema = 1_000_000            # ratio 0.91: inside, no room
    vp._splat_budget_step(1_000_000)
    assert vp._splat_budget_scale == 0.5
    vp._splat_budget_ema = 400_000              # ratio 0.36 < 1/1.6 -> creep
    vp._splat_budget_step(400_000)
    assert vp._splat_budget_scale == pytest.approx(0.5 * 1.12)
    assert vp._splat_budget_wait == 12          # raises are waited
    vp._splat_budget_ema = 400_000
    assert vp._splat_budget_step(400_000) is False   # blocked by the wait


def test_budget_fps_signal_coarsens_under_a_slow_frame():
    """Survivors hold target but the machine still cannot paint the mode's
    frame budget (fat quads / overdraw / scene floor): frame ms coarsens on
    its own — measured against the LEARNED pacing pin, not a fixed floor."""
    vp = _VP()
    vp.splat_detail_mode = "adaptive120"
    vp._splat_budget_scale = 1.0
    vp._splat_ms_pin = 8.5                    # machine has shown 8.5 ms frames
    vp._splat_budget_step(1_000_000, frame_ms=20.0)   # 2.4x the pin, in band
    assert vp._splat_budget_scale < 1.0
    # with no pin observed yet the signal keeps the conservative fixed floor:
    # 16.7 ms could be a 60 Hz vsync, so no coarsen without evidence
    vp2 = _VP()
    vp2.splat_detail_mode = "adaptive120"
    vp2._splat_budget_scale = 1.0
    assert vp2._splat_budget_step(1_000_000, frame_ms=16.7) is False
    # a 60 Hz vsync pin is not read as lag...
    vp3 = _VP()
    vp3.splat_detail_mode = "adaptive120"
    vp3._splat_budget_scale = 1.0
    vp3._splat_ms_pin = 16.8
    assert vp3._splat_budget_step(1_000_000, frame_ms=16.8) is False
    # ...but past pin x 1.35 it is real cost even on that display
    vp3._splat_budget_step(1_000_000, frame_ms=23.0)
    assert vp3._splat_budget_scale < 1.0


def test_gate_fallback_moves_only_when_the_budget_is_exhausted():
    """Bundle scenes: the sub-pixel gate is the SECOND lever (web pairs its
    budget ladder with minPixelSize). It acts only when the budget governor is
    pinned at its floor and still over target (or lagging), and it re-opens
    when the budget has headroom again — never fighting the budget loop."""
    vp = _VP()
    vp.splat_detail_mode = "adaptive120"          # 1.1 M target, 8.34 ms
    vp.splat_min_px = 0.35
    vp._splat_budget_scale = 0.015                # at the floor
    vp._splat_budget_ema = 3_000_000              # far over target
    vp._splat_lod = None
    vp._splat_lod_wait = 0
    assert vp._splat_gate_fallback(3_000_000, None) is True
    assert vp.splat_min_px > 0.35
    assert vp._splat_gate_fallback(3_000_000, None) is False   # cooldown
    # governor has room -> the budget moves first, not the gate
    vp2 = _VP()
    vp2.splat_detail_mode = "adaptive120"
    vp2.splat_min_px = 0.35
    vp2._splat_budget_scale = 0.5
    vp2._splat_budget_ema = 3_000_000
    assert vp2._splat_gate_fallback(3_000_000, None) is False
    assert vp2.splat_min_px == 0.35
    # frame lag alone opens the gate at the floor even with survivors in band
    vp3 = _VP()
    vp3.splat_detail_mode = "adaptive120"
    vp3.splat_min_px = 0.35
    vp3._splat_budget_scale = 0.015
    vp3._splat_budget_ema = 1_000_000             # ratio 0.91: in band
    vp3._splat_ms_pin = 8.5
    vp3._splat_lod = None
    vp3._splat_lod_wait = 0
    assert vp3._splat_gate_fallback(1_000_000, frame_ms=30.0) is True
    assert vp3.splat_min_px > 0.35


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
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
    for _ in range(400):
        vp._splat_budget_step(3_000_000)
    assert vp._splat_budget_scale == pytest.approx(SPLAT_BUDGET_FLOOR)
    # survivors fall below the deadband -> scale climbs back toward 1.0, capped
    for _ in range(400):
        vp._splat_budget_step(100_000)
    assert vp._splat_budget_scale == pytest.approx(1.0)


def test_budget_governor_noop_in_fixed_mode():
    vp = _VP()
    vp.splat_detail_mode = "full"
    assert vp._splat_budget_step(3_000_000) is False
    assert vp._splat_budget_scale == 1.0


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
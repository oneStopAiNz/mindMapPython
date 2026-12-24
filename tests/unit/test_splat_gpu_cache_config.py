"""config/mindmap.json ``splat.gpu_cache_gb``: the splat GPU cache budget."""

import json

import pytest

from mindmap import config as cfgmod

GIB = 1024 ** 3


def _write(tmp_path, body):
    p = tmp_path / "mindmap.json"
    p.write_text(json.dumps(body), encoding="utf-8")
    return p


def test_default_is_4_gib(tmp_path):
    cfg = cfgmod.load_config(tmp_path / "absent.json")
    assert cfgmod.splat_gpu_cache_bytes(cfg) == 4 * GIB


@pytest.mark.parametrize("gb, want", [(2, 2 * GIB), (3.5, int(3.5 * GIB)), (0.5, GIB // 2)])
def test_file_value_is_read(tmp_path, gb, want):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"gpu_cache_gb": gb}}))
    assert cfgmod.splat_gpu_cache_bytes(cfg) == want


def test_partial_file_keeps_default(tmp_path):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"sh_degree": 1}}))
    assert cfgmod.splat_gpu_cache_bytes(cfg) == 4 * GIB


@pytest.mark.parametrize("bad", [0, 0.25, 65, -1, "4", True, None])
def test_invalid_budget_is_rejected(tmp_path, bad):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"gpu_cache_gb": bad}}))
    with pytest.raises(ValueError, match="gpu_cache_gb"):
        cfgmod.splat_gpu_cache_bytes(cfg)


def test_shipped_config_is_valid():
    cfg = cfgmod.load_config(cfgmod.DEFAULT_PATH)
    assert cfgmod.splat_gpu_cache_bytes(cfg) > 0
    assert cfgmod.splat_lod_budget(cfg) >= 100_000


def test_lod_budget_default_and_file_value(tmp_path):
    assert cfgmod.splat_lod_budget(cfgmod.load_config(tmp_path / "absent.json")) == 20_000_000   # "auto"
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"lod_budget": 1_100_000}}))
    assert cfgmod.splat_lod_budget(cfg) == 1_100_000


@pytest.mark.parametrize("bad", [0, 99_999, 20_000_001, 2.4e6, "2400000", True, None])
def test_invalid_lod_budget_is_rejected(tmp_path, bad):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"lod_budget": bad}}))
    with pytest.raises(ValueError, match="lod_budget"):
        cfgmod.splat_lod_budget(cfg)

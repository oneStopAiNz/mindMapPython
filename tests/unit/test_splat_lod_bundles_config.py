"""config ``splat.lod_bundles`` and the UI routing of ``lod-meta.json`` imports."""

import json

import pytest

from mindmap import config as cfgmod
from mindmap.images import split_supported


def _write(tmp_path, body):
    p = tmp_path / "mindmap.json"
    p.write_text(json.dumps(body), encoding="utf-8")
    return p


def test_default_is_off(tmp_path):
    assert cfgmod.splat_lod_bundles(cfgmod.load_config(tmp_path / "absent.json")) is False


def test_file_value_turns_it_on(tmp_path):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"lod_bundles": True}}))
    assert cfgmod.splat_lod_bundles(cfg) is True


@pytest.mark.parametrize("bad", [1, 0, "true", None])
def test_non_boolean_is_rejected(tmp_path, bad):
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"lod_bundles": bad}}))
    with pytest.raises(ValueError, match="lod_bundles"):
        cfgmod.splat_lod_bundles(cfg)


def test_shipped_config_is_valid():
    assert isinstance(cfgmod.splat_lod_bundles(cfgmod.load_config(cfgmod.DEFAULT_PATH)), bool)


def test_cpu_cache_default_and_range(tmp_path):
    absent = cfgmod.load_config(tmp_path / "absent.json")
    assert cfgmod.splat_lod_cpu_cache_bytes(absent) == 2 * 1024 ** 3
    cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"lod_cpu_cache_gb": 0.5}}))
    assert cfgmod.splat_lod_cpu_cache_bytes(cfg) == 1024 ** 3 // 2
    for bad in (0.1, 64, "2", True):
        bad_cfg = cfgmod.load_config(_write(tmp_path, {"splat": {"lod_cpu_cache_gb": bad}}))
        with pytest.raises(ValueError, match="lod_cpu_cache_gb"):
            cfgmod.splat_lod_cpu_cache_bytes(bad_cfg)


def test_lod_meta_is_routed_as_a_model_not_as_other():
    lod = "C:/Users/User/mindMapPython/assets/splats/scene/lod-meta.json"
    images, models, other = split_supported([lod, "C:/x/readme.txt"])
    assert models == [lod]
    assert other == ["C:/x/readme.txt"]
    assert images == []

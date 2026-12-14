"""Scene-relative asset paths (web-style manifests).

scene.json files exported by the web app store GLBs as paths relative to the
scene file ("assets/x.glb"). The paint-time pump must resolve those against the
OPENED SCENE's folder (viewport.scene_dir), not the process cwd — otherwise
opening such a scene from anywhere else marks every asset node "error", which
the outliner shows as "· failed". Mirrors htmlexport/bake._resolve_asset_file.
"""

import os
import shutil
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")

ASSETS = sorted((Path(__file__).resolve().parents[2] / "assets").glob("*.glb"))


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    v.resize(800, 600)
    return v


def _entry(rel):
    return {"file": rel, "name": Path(rel).stem,
            "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                          "scale": 100},
            "visible": True, "cullable": True}


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_relative_asset_resolves_via_scene_dir(vp, tmp_path, monkeypatch):
    """Manifest says assets/x.glb, file lives under the SCENE folder, cwd is
    elsewhere: the pump still finds it (this used to quarantine as not-found)."""
    (tmp_path / "assets").mkdir()
    shutil.copy(ASSETS[0], tmp_path / "assets" / "model.glb")
    other = tmp_path / "elsewhere"          # cwd has no "assets/" folder
    other.mkdir()
    monkeypatch.chdir(other)
    vp.scene_dir = str(tmp_path)
    vp.set_assets([_entry("assets/model.glb")])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[0]
    assert node["state"] == "ready"
    assert node["file"] == "assets/model.glb"   # manifest string stays pristine


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_absolute_asset_still_loads(vp):
    src = str(ASSETS[0])
    vp.set_assets([_entry(src)])
    vp._asset_pump(budget=10)
    assert vp.asset_nodes[0]["state"] == "ready"


def test_missing_relative_asset_still_fails(vp, tmp_path, monkeypatch):
    """No file in cwd or the scene folder: honest not-found, quarantined."""
    monkeypatch.chdir(tmp_path)
    vp.scene_dir = str(tmp_path)
    vp.set_assets([_entry("assets/ghost.glb")])
    vp._asset_pump(budget=10)
    assert vp.asset_nodes[0]["state"] == "error"
    assert any("not-found" in q for q in vp.asset_stats["quarantined"])

"""Stub-asset quarantine in the viewport pump (2026-12-14).

The video-distill importer writes deterministic placeholder GLBs (ai/stubglb)
until a real text-to-3D model replaces them. The pedestal's base slab sits
flush on y=0, so rendering stubs clips the ground plane — the pipeline
quarantines them (assets.glb.STUB_SHA1) and the node lands in "error", which
the outliner shows as "· failed" and muted, and which never paints.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

pytest.importorskip("PySide6")


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    v.resize(800, 600)
    return v


def _entry(path):
    return {"file": str(path), "name": "prop",
            "transform": {"position": [0, 0, 0], "rotation": [0, 0, 0],
                          "scale": 90},
            "visible": True, "cullable": True}


def _write_stub(tmp_path):
    from mindmap.ai.stubglb import write_stub
    return write_stub(tmp_path / "assets", "Ocean Current", "a swirling current")


def test_pump_quarantines_stub_as_failed(vp, tmp_path):
    rec = _write_stub(tmp_path)
    vp.set_assets([_entry(rec["glb"])])
    vp._asset_pump(budget=10)
    node = vp.asset_nodes[0]
    assert node["state"] == "error"        # outliner: "· failed", muted
    assert not node["sha"]
    assert any(q.startswith("stub:") for q in vp.asset_stats["quarantined"])
    assert vp.asset_report()["quarantined"] == 1


def test_real_model_replacing_the_stub_loads(vp, tmp_path):
    import trimesh
    rec = _write_stub(tmp_path)
    with open(rec["glb"], "wb") as f:
        f.write(trimesh.creation.box(extents=(10, 10, 10)).export(file_type="glb"))
    vp.set_assets([_entry(rec["glb"])])
    vp._asset_pump(budget=10)
    assert vp.asset_nodes[0]["state"] == "ready"
    assert not vp.asset_stats["quarantined"]


def test_scene_relative_stub_also_quarantined(vp, tmp_path, monkeypatch):
    """Resolution order stays scene_dir-first; the stub check runs on the
    resolved file, not the manifest string."""
    from pathlib import Path
    rec = _write_stub(tmp_path)
    monkeypatch.chdir(tmp_path)
    vp.scene_dir = str(tmp_path)
    rel = Path(rec["glb"]).relative_to(tmp_path).as_posix()
    vp.set_assets([_entry(rel)])
    vp._asset_pump(budget=10)
    assert vp.asset_nodes[0]["state"] == "error"
    assert vp.asset_nodes[0]["file"] == rel        # manifest string pristine

"""D20 asset interactivity: adapter math, picking, save-sync, delete/duplicate."""

import math
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.render.gizmo import Gizmo, TransformAdapter

ASSETS = sorted((Path(__file__).resolve().parents[2] / "assets").glob("*.glb"))
pytest.importorskip("PySide6")


def test_adapter_roundtrip():
    node = {"transform": {"position": [1.0, 2.0, 3.0],
                          "rotation": [0.0, 0.0, 0.0], "scale": [100.0] * 3}}
    a = TransformAdapter(node)
    assert a["pos"] == [1.0, 2.0, 3.0]
    assert a.get("_box_y", -20.0) == 0.0
    a["pos"] = [5.0, 6.0, 7.0]
    assert node["transform"]["position"] == [5.0, 6.0, 7.0]
    with pytest.raises(KeyError):
        a["nope"]


def test_gizmo_center_on_adapter():
    node = {"transform": {"position": [10.0, 20.0, 30.0],
                          "rotation": [0.0, 0.0, 0.0], "scale": [1.0, 1.0, 1.0]}}
    g = Gizmo()
    g.attach(TransformAdapter(node))
    assert np.allclose(g.center(), [10.0, 20.0, 30.0])     # _box_y 0 for assets


@pytest.fixture(scope="module")
def vpa(qapp):
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    vp.resize(1200, 800)
    return vp


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_pick_select_and_move_asset(vpa):
    vpa.axis_marker = [300.0, 400.0]
    vpa.add_asset_paths([str(ASSETS[0])])
    vpa._asset_pump(budget=10)
    node = vpa.asset_nodes[0]
    assert node["state"] == "ready" and node["center"] is not None
    # project node center to widget px and pick it
    from mindmap.render.matrix import look_at, perspective
    from mindmap.spec_constants import CAMERA
    eye = np.array(vpa.camera.position(), "f8")
    M = perspective(CAMERA.fov, 1200 / 800, CAMERA.near, CAMERA.far) @ look_at(
        eye, tuple(vpa.camera.target))
    c = np.array(node["center"], "f8")
    clip = M @ np.array([c[0], c[1], c[2], 1.0])
    ndc = clip[:3] / clip[3]
    px, py = (ndc[0] * 0.5 + 0.5) * 1200, (1 - (ndc[1] * 0.5 + 0.5)) * 800
    # the ray must intersect the asset's world AABB (nearest-hit may legitimately
    # be a closer filler cube standing in front — occlusion is correct behavior)
    o, d = vpa._ray(px, py)
    ca = np.array(node["center"], "f8")[None, :]
    ha = np.array(node["half"], "f8")[None, :]
    assert np.isfinite(vpa._slabs(o, d, ca - ha, ca + ha)[0])
    hit = vpa.pick(px, py)
    assert hit is not None                      # something selectable along the ray
    vpa._select_at(("asset", node))             # direct asset selection path
    assert vpa._sel["kind"] == "asset"
    # move via adapter (what the gizmo drag does) then save must reflect it
    adapter = vpa._sel["adapter"]
    adapter["pos"] = [adapter["pos"][0] + 50.0, adapter["pos"][1], adapter["pos"][2]]
    vpa._asset_recompute(node)
    assert abs(float(node["center"][0]) - (c[0] + 50.0)) < 1e-6
    saved = vpa.save_state()["assets"][0]["transform"]["position"]
    assert abs(saved[0] - node["transform"]["position"][0]) < 1e-6


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_asset_delete_and_duplicate(vpa):
    n0 = len(vpa.asset_nodes)
    node = vpa.asset_nodes[0]
    vpa._set_selection("asset", node, None, None, adapter=TransformAdapter(node))
    res = vpa.duplicate_selected()
    assert res[0] == "asset" and len(vpa.asset_nodes) == n0 + 1
    dup = vpa.asset_nodes[-1]
    assert dup["state"] == "ready"                      # instant via file cache
    assert abs(dup["transform"]["position"][0] - (node["transform"]["position"][0] + 160.0)) < 1e-6
    assert abs(dup["transform"]["position"][1] - node["transform"]["position"][1]) < 1e-6
    # delete both assets again
    vpa._set_selection("asset", dup, None, None, adapter=TransformAdapter(dup))
    assert vpa.delete_selected()[0] == "asset"
    vpa._set_selection("asset", vpa.asset_nodes[0], None, None,
                       adapter=TransformAdapter(vpa.asset_nodes[0]))
    vpa.delete_selected()
    assert vpa.asset_nodes == []
    assert vpa.asset_manifest == []


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_seat_stable_across_save_load_cycles(qapp):
    """D21/D22 regression: seating is derived from current scale; save->load
    cycles must be exact and scaling must keep the asset grounded."""
    from mindmap.app.viewport import Viewport
    from mindmap.render.gizmo import TransformAdapter
    vp = Viewport()
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=10)
    n = vp.asset_nodes[0]
    assert abs(n["center"][1] - n["half"][1]) < 1e-4        # grounded (bottom at y=0)

    # scale up 2.5x via the gizmo path, then re-check grounding immediately
    vp._select_at(("asset", n))
    vp._sel["adapter"]["scale"] = [250.0, 250.0, 250.0]
    vp._asset_recompute(n)
    assert abs(n["center"][1] - n["half"][1]) < 1e-4, "asset sank/floated after scaling"

    seat0 = vp._asset_seat(n)
    bottom0 = n["center"][1] - n["half"][1]
    for _cycle in range(3):
        saved = vp.save_state()
        vp2 = Viewport()
        vp2.load_state(saved)
        vp2._asset_pump(budget=10)
        m = vp2.asset_nodes[0]
        assert m["transform"]["position"][1] == 0.0
        assert abs(vp2._asset_seat(m) - seat0) < 1e-9
        assert abs((m["center"][1] - m["half"][1]) - bottom0) < 1e-6
        vp = vp2


def test_empty_fillers_regenerate(qapp):
    """D21: legacy saves with absent/empty fillers (incl. {'cubes': []})
    must still show a skyline."""
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    scene = vp.save_state()
    scene["fillers"] = []
    vp2 = Viewport()
    vp2.load_state(scene)
    assert sum(len(c["cubes"]) for c in vp2.fillers) == 1500
    # the nastier legacy shape: clusters present but zero cubes each
    scene["fillers"] = [{"gridPoint": 0.0, "colors": [0.73, 0.73, 0.73], "cubes": []},
                        {"gridPoint": 1.9, "colors": [1, 2, 0], "cubes": []},
                        {"gridPoint": 3.8, "colors": [2, 0, 0], "cubes": []}]
    vp3 = Viewport()
    vp3.load_state(scene)
    assert sum(len(c["cubes"]) for c in vp3.fillers) == 1500


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_legacy_baked_lift_is_healed_on_load(qapp):
    """D23: files saved by the old build carry the lift baked into position.y
    (multiples of seat@scale100). Loader must strip it and ground the asset."""
    from mindmap.app.viewport import Viewport
    from mindmap.assets.glb import load_payload
    probe = load_payload(str(ASSETS[0]))
    base_lift = -float(min(float(p["bbox_min"][1]) for p in probe["parts"])) * 100.0

    scene = Viewport().save_state()
    def legacy_entry(mult):
        return [{"file": str(ASSETS[0]).replace("\\", "/"), "name": "legacy",
                 "transform": {"position": [0.0, base_lift * mult, 0.0],
                               "rotation": [0.0, 0.0, 0.0], "scale": [100.0] * 3},
                 "visible": True, "cullable": True}]
    for mult in (1, 2, 3):
        scene["assets"] = legacy_entry(mult)
        vp = Viewport()
        vp.load_state(scene)
        vp._asset_pump(budget=10)
        n = vp.asset_nodes[0]
        assert abs(n["transform"]["position"][1]) < 1e-6, f"mult {mult} not healed"
        assert abs(n["center"][1] - n["half"][1]) < 1e-4     # grounded
        assert n.get("legacy_lift_healed") == mult
        # healed position persists into the next save -> file self-repairs
        saved = vp.save_state()
        assert abs(saved["assets"][0]["transform"]["position"][1]) < 1e-6


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_intentional_y_not_mistaken_for_legacy(qapp):
    """A deliberately authored y that is NOT the signature must survive intact."""
    from mindmap.app.viewport import Viewport
    scene = Viewport().save_state()
    scene["assets"] = [{"file": str(ASSETS[0]).replace("\\", "/"), "name": "authored",
                        "transform": {"position": [0.0, 7.77, 0.0],
                                      "rotation": [0.0, 0.0, 0.0], "scale": [100.0] * 3},
                        "visible": True, "cullable": True}]
    vp = Viewport()
    vp.load_state(scene)
    vp._asset_pump(budget=10)
    assert abs(vp.asset_nodes[0]["transform"]["position"][1] - 7.77) < 1e-9
    assert "legacy_lift_healed" not in vp.asset_nodes[0]


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_textures_present_in_payloads():
    from mindmap.assets.glb import load_payload
    for p in ASSETS:
        pay = load_payload(str(p))
        part = pay["parts"][0]
        assert part["texture"] is not None, f"{p.name}: texture lost"
        assert part["texture"]["w"] >= 256
        assert 0.0 <= float(part["color"][0]) <= 2.0

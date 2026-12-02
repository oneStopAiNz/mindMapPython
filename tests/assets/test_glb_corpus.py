"""Asset-corpus tests for MindMapApp/assets/*.glb (user-provided samples).

Pure-CPU structural validation (no GL). Runs in default CI.
"""

from pathlib import Path

import pytest

ASSETS = Path(__file__).resolve().parents[2] / "assets"


def glb_files():
    files = sorted(ASSETS.glob("*.glb"))
    if not files:
        pytest.skip("no sample GLBs present")
    return files


def test_assets_present():
    assert glb_files(), "expected sample .glb files under MindMapApp/assets/"


@pytest.mark.parametrize("path", [pytest.param(p, id=p.name) for p in glb_files()])
def test_glb_parses(path: Path):
    from pygltflib import GLTF2
    g = GLTF2().load(str(path))
    assert len(g.meshes) >= 1
    assert len(g.bufferViews) >= 1
    assert g.asset.version.split(".")[0] in ("2",), g.asset.version


@pytest.mark.parametrize("path", [pytest.param(p, id=p.name) for p in glb_files()])
def test_glb_loads_in_trimesh(path: Path):
    import trimesh
    s = trimesh.load(str(path), force="scene")
    assert len(s.geometry) >= 1
    total_tris = sum(len(m.faces) for m in s.geometry.values())
    assert total_tris > 10_000, "expected high-res mesh"


def test_scene_budget():
    """The stated production goal is 200 files; record where the 4-file sample sits."""
    import trimesh
    total_bytes = sum(p.stat().st_size for p in glb_files())
    total_tris = 0
    for p in glb_files():
        s = trimesh.load(str(p), force="scene")
        total_tris += sum(len(m.faces) for m in s.geometry.values())
    per = (total_bytes / len(glb_files()), total_tris / len(glb_files()))
    print(f"\n[glob] avg {(per[0] / 1e6):.1f} MB, {per[1] / 1e3:.0f}k tris per sample")
    est_bytes = per[0] * 200
    est_tris = per[1] * 200
    # budgets from PLAN.md §9
    assert est_bytes < 8e9, f"200x RAM budget blown: {est_bytes / 1e9:.1f} GB raw"
    assert est_tris < 4e8, f"200x triangle budget blown: {est_tris / 1e6:.0f}M"

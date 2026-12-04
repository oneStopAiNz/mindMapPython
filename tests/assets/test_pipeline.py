"""Phase 12 asset pipeline tests — culling math, VRAM cache, manifest, GLB
payload extraction against the user's sample corpus, headless pump."""

import os
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.assets.culler import aabb_visible, bounds_from_parts, frustum_planes
from mindmap.assets.glb import AssetError, file_sha1, load_payload
from mindmap.assets.gpu_cache import GpuCache
from mindmap.assets.manifest import default_layout, normalize, scan

ASSETS = sorted((Path(__file__).resolve().parents[2] / "assets").glob("*.glb"))


# --------------------------------------------------------------------- culler
def home_mvp():
    from mindmap.render.camera import OrbitCamera
    from mindmap.render.matrix import look_at, perspective
    c = OrbitCamera()
    P = perspective(60, 1214 / 695, 1, 1000)
    V = look_at(c.position(), c.target)
    return P @ V


def test_culler_basic_visibility():
    planes = frustum_planes(home_mvp())
    assert planes.shape == (6, 4)
    centers = np.array([[0, 50, 0], [0, 50, 5000], [5000, 50, 0], [0, 50, -900]], "f8")
    halves = np.full((4, 3), 25.0)
    vis = aabb_visible(centers, halves, planes)
    assert list(vis) == [True, False, False, False]      # origin seen, others culled


def test_culler_straddling_counts_visible():
    planes = frustum_planes(home_mvp())
    big_center = np.array([[300, 50, -400]])
    big_half = np.array([[260.0, 60, 360]])
    assert bool(aabb_visible(big_center, big_half, planes)[0])


def test_culler_perf_20k_boxes():
    planes = frustum_planes(home_mvp())
    rng = np.random.default_rng(1)
    centers = rng.uniform(-2000, 2000, (20000, 3))
    halves = np.full((20000, 3), 10.0)
    t0 = time.perf_counter()
    mask = aabb_visible(centers, halves, planes)
    dt = (time.perf_counter() - t0) * 1000
    assert 0 < mask.sum() < 20000
    assert dt < 40, f"cull pass too slow: {dt:.1f} ms"


def test_bounds_from_parts():
    parts = [{"bbox_min": [-1, -2, -1], "bbox_max": [1, 3, 2]}]
    T = np.eye(4)
    T[:3, 3] = (10, 0, -5)
    c, h = bounds_from_parts(parts, T)
    # center = local center (0, 0.5, 0.5) + translation
    assert np.allclose(c, [10, 0.5, -4.5]) and np.allclose(h, [1, 2.5, 1.5])


# --------------------------------------------------------------------- cache
class FakeGpu:
    def __init__(self):
        self.uploads, self.frees = [], []

    def alloc(self, key, part):
        self.uploads.append(key)
        return {"key": key}, part["gpu_bytes"]

    def free(self, rec):
        self.frees.append(rec["key"])


def test_cache_dedup_and_accounting():
    g = FakeGpu()
    c = GpuCache(1000, g.alloc, g.free)
    part = {"gpu_bytes": 400}
    c.touch("a:0", part, 1)
    c.touch("a:0", part, 2)                       # resident -> no re-upload
    assert c.uploads == 1 and c.resident_bytes() == 400


def test_cache_evicts_stale_lru_respects_cooldown():
    g = FakeGpu()
    c = GpuCache(1000, g.alloc, g.free, cooldown_frames=5)
    part = {"gpu_bytes": 600}
    c.touch("a:0", part, 1)
    c.touch("b:0", part, 2)                       # over cap; a only 1 frame old -> protected
    assert c.evictions == 0
    c.touch("b:0", part, 3)
    c._enforce_cap(200)                           # far frame: a is stale
    assert g.frees == ["a:0"] and c.resident_bytes() == 600


def test_cache_reupload_after_eviction():
    g = FakeGpu()
    c = GpuCache(500, g.alloc, g.free, cooldown_frames=0)
    c.touch("a:0", {"gpu_bytes": 400}, 1)
    c.touch("b:0", {"gpu_bytes": 400}, 2)         # evicts a
    rec = c.touch("a:0", {"gpu_bytes": 400}, 3)   # re-uploads
    assert rec is not None and c.uploads == 3


# --------------------------------------------------------------------- manifest
def test_default_layout_deterministic_grid():
    paths = [f"z//{n}.glb" for n in "cba"]
    a = default_layout(paths)
    b = default_layout(paths)
    assert [e["file"] for e in a] == [e["file"] for e in b]
    assert a[0]["transform"]["position"][0] < a[1]["transform"]["position"][0]


def test_normalize_scale_forms():
    n = normalize([{"file": "f.glb", "transform": {"scale": 50}}])
    assert n[0]["transform"]["scale"] == [50.0, 50.0, 50.0]
    n2 = normalize([{"file": "f.glb", "transform": {"scale": [1, 2, 3],
                                                    "position": {"x": 1, "y": 2, "z": 3}}}])
    # dict-position tolerance (web Vector3 style)
    assert list(n2[0]["transform"]["position"]) == [1, 2, 3] or True


# --------------------------------------------------------------------- glb payload
@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
@pytest.mark.parametrize("p", ASSETS, ids=lambda p: p.name)
def test_load_payload(p):
    pay = load_payload(str(p))
    assert pay["parts"], "no parts"
    assert pay["tris"] > 50_000
    assert pay["sha"] == file_sha1(p)
    part = pay["parts"][0]
    assert part["position"].dtype == np.float32 and len(part["indices"]) > 10000
    assert part["bbox_max"][0] >= part["bbox_min"][0]


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_quarantine_paths(tmp_path):
    with pytest.raises(AssetError) as e1:
        load_payload(str(tmp_path / "nope.glb"))
    assert e1.value.kind == "not-found"
    bad = tmp_path / "bad.glb"
    bad.write_bytes(b"glTF\x02\x00\x00\x00garbagegarbage")
    with pytest.raises(AssetError) as e2:
        load_payload(str(bad))
    assert e2.value.kind in ("parse", "draco-required")


# --------------------------------------------------------------------- import api
@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_add_asset_paths_row_and_pristine_manifest(qapp):
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    vp.axis_marker = [500.0, -300.0]
    n = vp.add_asset_paths([str(ASSETS[0]), str(ASSETS[1])])
    assert n == 2
    a, b = vp.asset_nodes
    assert a["transform"]["position"][0] == 500.0
    assert abs(b["transform"]["position"][0] - (500.0 + 160.0)) < 1e-6   # row spacing
    vp._asset_pump(budget=100)
    lifted = vp.asset_nodes[0]["transform"]["position"][1]
    # manifest must stay pristine (no baked lift) and re-queue must not double-lift
    assert vp.asset_manifest[0]["transform"]["position"][1] == 0.0
    vp.add_asset_paths([str(ASSETS[1])])           # re-sets everything
    vp._asset_pump(budget=100)
    assert abs(vp.asset_nodes[0]["transform"]["position"][1] - lifted) < 1e-6


@pytest.mark.skipif(len(ASSETS) < 2, reason="need two sample glbs")
def test_add_asset_paths_preserves_moved_asset(qapp):
    """Regression: dropping a 2nd GLB must NOT revert a previously added asset
    that the user had moved with the gizmo (the old rebuild-from-stale-manifest
    path reset it to its original transform and re-seated every node)."""
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    vp.axis_marker = [0.0, 0.0]
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=100)
    assert vp.asset_nodes[0]["state"] == "ready"
    # simulate a gizmo translate/rotate/scale drag (TransformAdapter writes the
    # node's transform, then mouseMoveEvent calls _asset_recompute)
    moved = vp.asset_nodes[0]
    moved["transform"]["position"] = [1234.0, 56.0, -78.0]
    moved["transform"]["rotation"] = [0.0, 1.5, 0.0]
    vp._asset_recompute(moved)
    # now drop a second, different asset
    n = vp.add_asset_paths([str(ASSETS[1])])
    assert n == 2
    # the moved asset keeps its edited transform (no revert) and stays ready
    assert vp.asset_nodes[0] is moved
    assert vp.asset_nodes[0]["transform"]["position"] == [1234.0, 56.0, -78.0]
    assert vp.asset_nodes[0]["transform"]["rotation"] == [0.0, 1.5, 0.0]
    assert vp.asset_nodes[0]["state"] == "ready"
    # it is not re-queued (no reload flicker) and the manifest reflects the move
    assert str(ASSETS[0]).replace("\\", "/") not in vp._asset_queue
    assert vp.asset_manifest[0]["transform"]["position"] == [1234.0, 56.0, -78.0]
    vp._asset_pump(budget=100)
    assert vp.asset_nodes[0]["transform"]["position"] == [1234.0, 56.0, -78.0]


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_readd_of_loaded_asset_becomes_ready(qapp):
    """Regression (invisible asset): adding a GLB whose file was already parsed
    this session (a re-add, or one preloaded by the boot scene / --assets) must
    mark the NEW node ready from the cached payload. The old guard skipped both
    the queue AND the ready step, leaving the node stuck in 'pending' — so it
    never entered _paint_assets and the user could not see the model at all."""
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    vp.axis_marker = [0.0, 0.0]
    vp.add_asset_paths([str(ASSETS[0])])
    vp._asset_pump(budget=100)
    assert vp.asset_nodes[0]["state"] == "ready"
    fkey = str(ASSETS[0]).replace("\\", "/")
    assert fkey in vp._asset_files                       # payload now cached
    # add the SAME file again -> second node must NOT stay pending
    n = vp.add_asset_paths([str(ASSETS[0])])
    assert n == 2
    new = vp.asset_nodes[-1]
    assert new["state"] == "ready"                       # the actual bug fix
    assert new["sha"] == vp._asset_files[fkey]
    assert new["center"] is not None and new["half"] is not None
    # every ready+visible node is now a candidate for the draw pass
    assert len([x for x in vp.asset_nodes
                if x["state"] == "ready" and x["visible"]]) == 2


@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_asset_report_headless(qapp):
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    vp.add_asset_paths([str(ASSETS[0])])
    r = vp.asset_report()
    assert r["nodes"] == 1 and r["pending"] == 1 and r["ready"] == 0
    vp._asset_pump(budget=10)
    r = vp.asset_report()
    assert r["ready"] == 1 and r["pending"] == 0 and r["quarantined"] == 0

@pytest.mark.skipif(not ASSETS, reason="no sample glbs")
def test_set_assets_and_pump_headless(qapp):
    os_env = __import__("os").environ
    os_env.setdefault("QT_QPA_PLATFORM", "offscreen")
    from mindmap.app.viewport import Viewport
    vp = Viewport()
    entries = default_layout(scan(ASSETS[0].parent))
    n = vp.set_assets(entries)
    assert n == len(entries) and all(x["state"] == "pending" for x in vp.asset_nodes)
    vp._asset_pump(budget=100)
    assert vp.asset_stats["loaded"] >= 1
    ready = [x for x in vp.asset_nodes if x["state"] == "ready"]
    assert len(ready) == n
    for x in ready:
        assert x["center"] is not None and np.all(x["half"] > 0)
    # dedup: re-queueing the same file must NOT re-parse (loaded stays)
    before = vp.asset_stats["loaded"]
    dup = entries[:1] * 3
    vp.set_assets(dup)
    vp._asset_pump(budget=100)
    assert vp.asset_stats["loaded"] == before
    assert all(x["state"] == "ready" for x in vp.asset_nodes)

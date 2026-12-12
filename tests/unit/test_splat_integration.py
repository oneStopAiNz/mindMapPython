"""Splat scene-integration tests (plan M3): manifest kind, queue routing,
pump -> ready with seat, duplicate/undo re-queue, manifest round-trip.
No GL drawing here (that is test_splat_render.py); these exercise the pure
Python plumbing composed into Viewport."""

import os
import struct

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest

from mindmap.assets.manifest import entry_kind, normalize

pytest.importorskip("PySide6")

FIELDS = ["x", "y", "z", "f_dc_0", "f_dc_1", "f_dc_2", "opacity",
          "scale_0", "scale_1", "scale_2", "rot_0", "rot_1", "rot_2",
          "rot_3"]


def _write_ply(path, n=8):
    hdr = ["ply", "format binary_little_endian 1.0", f"element vertex {n}"]
    hdr += [f"property float {f}" for f in FIELDS] + ["end_header"]
    rows = []
    for i in range(n):
        rows.append([i * 0.1, 0.5, -i * 0.05, -0.5, 0.2, -0.4, 0.0,
                     -2.0, -2.0, -2.0, 1, 0, 0, 0])
    body = b"".join(struct.pack("<" + "f" * len(FIELDS), *r) for r in rows)
    path.write_bytes(("\n".join(hdr) + "\n").encode() + body)
    return str(path).replace("\\", "/")


def _pump_ready(vp, node, tries=50):
    for _ in range(tries):
        vp._splat_pump()
        if node["state"] == "ready":
            return True
    return False


# ------------------------------------------------------------------- kind
def test_entry_kind_explicit_and_extension():
    assert entry_kind("a/x.glb") == "glb"
    assert entry_kind("a/x.ply") == "splat"
    assert entry_kind("a/x.SPLAT") == "splat"
    assert entry_kind("a/x.ply", {"kind": "glb"}) == "glb"   # explicit wins
    assert entry_kind("a/x.stl", {"kind": "splat"}) == "splat"


def test_normalize_defaults_kind():
    assert normalize([{"file": "a/a.ply"}])[0]["kind"] == "splat"
    assert normalize([{"file": "a/a.glb"}])[0]["kind"] == "glb"


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    return Viewport(boot_scene=False)


def test_add_splat_paths_routes_and_pumps(vp, tmp_path):
    f = _write_ply(tmp_path / "tiny.ply")
    assert vp.add_asset_paths([f]) == 1
    node = vp.asset_nodes[0]
    assert node["kind"] == "splat"
    assert node["state"] == "pending"
    assert f in vp._splat_queue or f in vp._splat_decoders
    assert vp.asset_report()["pending"] >= 1
    assert f not in vp._asset_queue             # never reaches the glb loader
    assert _pump_ready(vp, node)
    assert node["center"] is not None and node["half"] is not None
    # seat derivation mirrors GLBs (D22): lift = -seat_min_y * node scale
    payload = vp._splat_payloads[node["sha"]]
    assert vp._asset_seat(node) == pytest.approx(
        -payload["seat_min_y"] * node["transform"]["scale"][1], rel=1e-6)
    assert vp.asset_report()["pending"] == 0


def test_manifest_roundtrip_preserves_kind(vp, tmp_path):
    f = _write_ply(tmp_path / "rt.ply")
    vp.add_asset_paths([f])
    assert _pump_ready(vp, vp.asset_nodes[0])
    manifest = vp.nodes_to_manifest()
    assert manifest[0]["kind"] == "splat"
    assert manifest[0]["uid"] == vp.asset_nodes[0]["uid"]
    vp.set_assets(manifest)
    node = vp.asset_nodes[0]
    assert node["kind"] == "splat" and node["state"] == "pending"
    vp._splat_pump()                            # sha cache: no re-decode
    assert node["state"] == "ready"
    assert node["sha"]


def test_duplicate_splat_requeues_or_marks_ready(vp, tmp_path):
    f = _write_ply(tmp_path / "dup.ply")
    vp.add_asset_paths([f])
    assert _pump_ready(vp, vp.asset_nodes[0])
    node = vp.asset_nodes[0]
    vp._set_selection("asset", node, None, None)
    vp.duplicate_selected()
    dup = vp.asset_nodes[-1]
    assert dup["kind"] == "splat"
    assert dup["uid"] != node["uid"]
    # file already parsed this session -> cache path marks the dup ready now
    assert dup["state"] == "ready"
    assert dup["center"] is not None


def test_undo_restore_requeues_pending_splat(vp, tmp_path):
    f = _write_ply(tmp_path / "undo.ply")
    vp.add_asset_paths([f])
    assert _pump_ready(vp, vp.asset_nodes[0])
    node = vp.asset_nodes[0]
    # snapshot a state where the node is back to "pending" (as if the import
    # raced an undo), then edit + undo -> restore must re-route the queue
    vp.begin_edit()
    node["state"] = "pending"
    node["sha"] = None
    vp.end_edit(commit=True)
    vp.annotate_asset(node, message="late title")
    for _ in range(50):                          # pump flips it ready again
        vp._splat_pump()
        if node["state"] == "ready":
            break
    vp.undo()                                    # back to the pending snapshot
    restored = next(x for x in vp.asset_nodes if x["file"] == f)
    assert restored["state"] == "pending"
    assert f in vp._splat_queue or f in vp._splat_decoders
    assert _pump_ready(vp, restored)
    assert restored.get("message", "") != "late title"   # edit was undone

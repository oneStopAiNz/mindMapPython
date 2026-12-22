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
    # import auto-fit: the 100.0 GLB default is replaced once by the scale
    # that fits the payload's robust extent into the scene grid
    from mindmap.app.viewport_splats import splat_fit_scale
    payload = vp._splat_payloads[node["sha"]]
    s = splat_fit_scale(payload)
    assert node["transform"]["scale"] == [pytest.approx(s)] * 3
    assert node["auto_fitted"] is True
    # seat derivation mirrors GLBs (D22): lift = -seat_min_y * node scale
    assert vp._asset_seat(node) == pytest.approx(
        -payload["seat_min_y"] * node["transform"]["scale"][1], rel=1e-6)
    assert vp.asset_report()["pending"] == 0


def test_splat_fit_persists_and_is_not_refit_on_reload(vp, tmp_path):
    f = _write_ply(tmp_path / "fit.ply")
    vp.add_asset_paths([f])
    node = vp.asset_nodes[0]
    assert _pump_ready(vp, node)
    scale = list(node["transform"]["scale"])
    manifest = vp.nodes_to_manifest()
    assert manifest[0]["auto_fitted"] is True
    vp.set_assets(manifest)
    node2 = vp.asset_nodes[0]
    vp._splat_pump()                            # sha cache: marks ready
    assert node2["state"] == "ready"
    assert node2["auto_fitted"] is True
    assert node2["transform"]["scale"] == pytest.approx(scale)


def test_pre_autofit_scene_scale_100_healed_once(vp, tmp_path):
    """scene.json saved BEFORE auto-fit existed: the untouched 100.0 entry
    default gets fitted on load (D23-style healing); next save persists it."""
    f = _write_ply(tmp_path / "old.ply")
    entry = normalize([{"file": f,
                        "transform": {"scale": 100.0}}])[0]
    vp.set_assets([entry])
    node = vp.asset_nodes[0]
    assert _pump_ready(vp, node)
    from mindmap.app.viewport_splats import splat_fit_scale
    payload = vp._splat_payloads[node["sha"]]
    assert node["transform"]["scale"] == [pytest.approx(splat_fit_scale(payload))] * 3
    assert node["auto_fitted"] is True


def test_authored_splat_scale_respected(vp, tmp_path):
    f = _write_ply(tmp_path / "auth.ply")
    entry = normalize([{"file": f, "transform": {"scale": 7.0}}])[0]
    vp.set_assets([entry])
    node = vp.asset_nodes[0]
    assert _pump_ready(vp, node)
    assert node["transform"]["scale"] == [7.0] * 3
    assert not node["auto_fitted"]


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


# ------------------------------------------------- View ▸ Splat detail (F2/F4)
def test_splat_detail_modes_set_gate_and_invalidate(vp):
    from mindmap.app.viewport_splat_lod import SPLAT_DETAIL_LEVELS
    from mindmap.app.viewport_splats import SPLAT_MIN_PX
    assert vp.splat_detail_mode == "full"
    assert vp.splat_min_px == SPLAT_MIN_PX        # shipped look by default
    vp._splat_sort[1] = (None, None, None)
    for mode, px in SPLAT_DETAIL_LEVELS.items():
        assert vp.set_splat_detail(mode) == mode
        assert vp.splat_min_px == px
        assert vp._splat_sort[1][0] is None       # re-sort requested...
        assert len(vp._splat_sort) == 1           # ...without dropping rings
    assert vp.set_splat_detail("bogus") == "full"
    assert vp.splat_min_px == SPLAT_MIN_PX
    # adaptive modes start from the shipped gate and steer from there
    vp.set_splat_detail("adaptive120")
    assert vp.splat_detail_mode == "adaptive120"
    assert vp.splat_min_px == SPLAT_MIN_PX


def test_adaptive_lod_step_finds_the_budget(vp):
    from mindmap.app.viewport_splats import SPLAT_MIN_PX
    vp.set_splat_detail("adaptive120")            # budget 1.1M
    moved = False
    for _ in range(40):                           # way over budget
        moved = vp._splat_lod_step(4_000_000) or moved
    assert moved and vp.splat_min_px > SPLAT_MIN_PX
    px_hi = vp.splat_min_px
    vp._splat_lod = None
    for _ in range(120):                          # way under -> back down
        vp._splat_lod_step(50_000)
    assert vp.splat_min_px <= px_hi
    assert vp.splat_min_px >= SPLAT_MIN_PX        # never below full detail
    # deadband: counts within +-25% of the budget must not move the gate —
    # the old every-frame chase was the adaptive burst-lag regression.
    vp.set_splat_detail("adaptive120")
    vp._splat_lod = 1_100_000
    before = vp.splat_min_px
    for _ in range(40):
        assert not vp._splat_lod_step(1_200_000)
    assert vp.splat_min_px == before
    # cooldown: one step blocks further steps for the following frames
    vp.set_splat_detail("adaptive120")
    vp._splat_lod = 4_000_000
    assert vp._splat_lod_step(9_000_000)
    assert vp._splat_lod_wait > 0
    from mindmap.app.viewport_splat_lod import SPLAT_LOD_COOLDOWN
    assert not any(vp._splat_lod_step(9_000_000)
                   for _ in range(SPLAT_LOD_COOLDOWN - 1))
    # fixed modes: the step is inert
    vp.set_splat_detail("fast")
    before = vp.splat_min_px
    for _ in range(10):
        assert not vp._splat_lod_step(9_000_000)
    assert vp.splat_min_px == before


def test_detail_switch_drops_sort_snapshots(vp):
    """A gate change invalidates each node's sort snapshot so the next paint
    re-sorts. The draw count lives GPU-side and is not touched, so no frame
    falls back to the full payload."""
    vp._splat_sort[42] = (object(), object())
    vp.set_splat_detail("fast")
    assert vp._splat_sort[42] == (None, None)
    vp._splat_sort.clear()


def test_splat_detail_menu_contract(qapp):
    """View ▸ Splat detail: exclusive radio group, one ticked, click drives
    the viewport and Qt keeps the tick on the clicked entry."""
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        acts = win.menu_actions.get("splat_detail")
        assert acts and set(acts) == {"full", "balanced", "fast",
                                      "adaptive60", "adaptive120"}
        assert sum(a.isChecked() for a in acts.values()) == 1
        acts["fast"].trigger()
        assert win.viewport.splat_detail_mode == "fast"
        assert win.viewport.splat_min_px == 2.0
        assert sum(a.isChecked() for a in acts.values()) == 1
        assert acts["fast"].isChecked()
        acts["adaptive60"].trigger()
        assert win.viewport.splat_detail_mode == "adaptive60"
        assert acts["adaptive60"].isChecked()
    finally:
        win.close()


# ------------------------------------------------- View ▸ Max Splat LOD (cap)
class _StubBundle:
    """Just the fields set_splat_lod_cap touches on an open bundle."""

    def __init__(self, futures, raw):
        self.futures = dict(futures)
        self.raw = dict(raw)


def test_splat_lod_cap_state_and_cancel(vp):
    """The cap normalises junk to None (open), clamps negatives to 0 (= L0 =
    the full ramp), and on tightening cancels queued decodes and drops
    finished-but-unplaced records FINER than the cap — open bundles then
    re-select at Lk or coarser on the next paint."""
    assert vp.splat_lod_max_level is None          # uncapped by default
    assert vp.set_splat_lod_cap("bogus") is None
    assert vp.set_splat_lod_cap("-2") == 0         # 0 == no restriction
    assert vp.set_splat_lod_cap(3) == 3

    class _Fut:
        def __init__(self):
            self.cancelled = False
        def cancel(self):
            self.cancelled = True

    fine, coarse, raw_fine = _Fut(), _Fut(), object()
    st = vp._splat_bundles["x/lod-meta.json"] = _StubBundle(
        {(0, 1): fine, (1, 4): coarse}, {(1, 0): raw_fine})
    vp.set_splat_lod_cap(3)
    assert vp.splat_lod_max_level == 3
    assert (0, 1) not in st.futures and fine.cancelled    # finer than L3: gone
    assert (1, 4) in st.futures and not coarse.cancelled  # coarser stays in play
    assert st.raw == {}
    del vp._splat_bundles["x/lod-meta.json"]


def test_splat_lod_cap_menu_contract(qapp):
    """View ▸ Max Splat LOD: exclusive radio group, one ticked, the click
    drives the viewport cap and Qt keeps the tick on the clicked entry."""
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        acts = win.menu_actions.get("splat_lod_cap")
        assert acts and set(acts) == {"none", "1", "2", "3", "4", "5", "6"}
        assert sum(a.isChecked() for a in acts.values()) == 1
        assert acts["none"].isChecked()
        acts["2"].trigger()
        assert win.viewport.splat_lod_max_level == 2
        assert acts["2"].isChecked()
        assert sum(a.isChecked() for a in acts.values()) == 1
        acts["none"].trigger()
        assert win.viewport.splat_lod_max_level is None
        assert acts["none"].isChecked()
    finally:
        win.close()


def test_splat_lod_cap_boot_sync(qapp):
    """--lod N at boot: the cap lands on the viewport AND the radio follows
    (sync_splat_lod_cap, no click) — 0 reads as *No cap* since it restricts
    nothing, exactly like the menu's None choice."""
    from mindmap.app.menubar import sync_splat_lod_cap
    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    try:
        acts = win.menu_actions.get("splat_lod_cap")
        assert win.viewport.set_splat_lod_cap(4) == 4
        sync_splat_lod_cap(win, 4)
        assert acts["4"].isChecked() and not acts["none"].isChecked()
        assert sum(a.isChecked() for a in acts.values()) == 1
        assert win.viewport.set_splat_lod_cap(0) == 0
        sync_splat_lod_cap(win, 0)
        assert acts["none"].isChecked() and not acts["4"].isChecked()
        # no trigger() fired: the viewport cap is what the sync reflects
        assert win.viewport.splat_lod_max_level == 0
    finally:
        win.close()

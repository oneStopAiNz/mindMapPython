"""SOG LOD bundle in the viewport (phase 2): Stage A load, chunk draw nodes, flag.

Headless (no GL): the paint pass is replaced by the same two calls it makes,
``_splat_pump`` then ``_bundle_poll``, and the draw-node list is inspected.
The bundle is a two-chunk variant of tests/fixtures/sog_lod_tiny so the
thread pool, per-chunk attach and the chunk draw nodes are all exercised.
"""

import json
import os
import shutil
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
import pytest

from mindmap.assets.sog_lod_tree import is_bundle_path

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny"


@pytest.fixture()
def bundle(tmp_path):
    """Two chunks: chunk 0 holds leaf A's slices, chunk 1 holds leaf B's."""
    root = tmp_path / "bundle"
    shutil.copytree(FIX / "0_0", root / "0_0")
    shutil.copytree(FIX / "0_0", root / "1_0")
    lod = json.loads((FIX / "lod-meta.json").read_text(encoding="utf-8"))
    lod["filenames"] = ["0_0/meta.json", "1_0/meta.json"]
    leaf_b = lod["tree"]["children"][1]["lods"]
    leaf_b["0"]["file"], leaf_b["1"]["file"] = 1, 1
    leaf_b["1"]["offset"] = 1300
    (root / "lod-meta.json").write_text(json.dumps(lod), encoding="utf-8")
    return root / "lod-meta.json"


@pytest.fixture()
def vp(qapp):
    from mindmap.app.viewport import Viewport
    v = Viewport(boot_scene=False)
    v.splat_lod_bundles = True
    v.resize(800, 600)
    return v


def _add(vp, path):
    vp.set_assets([{"file": str(path), "kind": "splat", "name": "bundle"}])
    return vp.asset_nodes[0]


def _drive(vp, until, timeout=30.0):
    """What the paint pass does each frame, without painting."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        vp._splat_pump(ms=None)
        vp._bundle_poll()
        if until():
            return True
        time.sleep(0.005)
    return False


def test_bundle_paths_are_recognised():
    assert is_bundle_path("C:/x/scene/lod-meta.json")
    assert is_bundle_path(r"C:\x\lod-meta.json")
    assert not is_bundle_path("C:/x/scene.json")
    assert not is_bundle_path("C:/x/0_0/meta.json")


def test_manifest_sniffs_a_bundle_as_a_splat(bundle):
    from mindmap.assets.manifest import entry_kind
    assert entry_kind(str(bundle)) == "splat"


def test_stage_a_loads_every_chunk_and_marks_the_node_ready(vp, bundle):
    node = _add(vp, bundle)
    assert node["state"] == "pending"
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    assert st.complete() and len(st.chunks) == 2 and st.total == 2
    assert vp.asset_report()["pending"] == 0
    assert node["center"] is not None and node["half"] is not None


def test_chunks_are_draw_nodes_with_their_own_model_and_bounds(vp, bundle):
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    draws = vp._bundle_draw_nodes()
    assert len(draws) == 2
    assert sum(vp._splat_payloads[d["sha"]]["n"] for d in draws) == 456   # level 1
    for d in draws:
        assert d["_model"].shape == (4, 4)
        assert len(d["center"]) == 3 and all(h > 0 for h in d["half"])
        assert d["cullable"] is True
    assert len({d["sha"] for d in draws}) == 2


def test_chunk_pseudo_nodes_mirror_the_parent_brightness(vp, bundle):
    """C-popup regression: the brightness slider lives on the real node, but
    the draw passes read u_tint off these per-chunk pseudo nodes — so every
    LOD block must track the parent's value, and keep tracking it when the
    slider moves again (pseudo nodes are cached across frames)."""
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    node["brightness"] = 2.5
    node["gamma"] = 1.4
    draws = vp._bundle_draw_nodes()
    assert [d["brightness"] for d in draws] == [2.5, 2.5]
    assert [d["gamma"] for d in draws] == [1.4, 1.4]     # all four keys mirror
    node["brightness"] = 0.4                       # slider moved next frame
    assert all(d["brightness"] == 0.4 for d in vp._bundle_draw_nodes())


def test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(vp, bundle):
    """payload centre + pivot must reproduce the decoder's own output exactly."""
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    piv = np.asarray(st.summary["pivot"], "f8")
    assert np.all(np.isfinite(piv))
    for (block, lv), payload in st.chunks.items():
        assert lv == st.level
        want = _want_centers(bundle, st, block, lv).astype("f8")
        got = np.asarray(payload["center"], "f8") + piv
        assert np.allclose(got, want, atol=1e-2)
        assert payload["seat_min_y"] == st.summary["seat_min_y"]


def test_parent_placement_is_finite_and_fits_the_fixture(vp, bundle):
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    assert np.isfinite(st.summary["robust_extent"]) and st.summary["robust_extent"] > 0
    assert node["transform"]["scale"][0] > 0          # auto-fit ran on the summary


def test_placement_stats_come_from_the_level0_sample(vp, bundle):
    """The coarsest level's percentiles are decimation-biased (its p1 floor
    floats above the real floor) — the node's pivot/seat/fit must come from
    the level-0 data, like the PLY path's full-set statistics."""
    from mindmap.assets.sog_lod import sample_positions
    from mindmap.assets.sog_lod_tree import load_lod_index
    from mindmap.assets.splat_math import _bbox_and_percentiles
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    pts = sample_positions(load_lod_index(bundle))
    assert len(pts) >= 64
    _mn, _mx, p01, _mid, p99 = _bbox_and_percentiles(pts)
    piv = np.median(pts, axis=0)
    assert np.allclose(st.summary["pivot"], piv, atol=1e-4)
    assert st.summary["seat_min_y"] == pytest.approx(p01[1] - piv[1], abs=1e-4)
    assert st.summary["robust_extent"] == pytest.approx(float((p99 - p01).max()),
                                                         abs=1e-4)


def test_placement_falls_back_to_coarse_without_a_sample(vp, bundle, monkeypatch):
    """A bundle whose level-0 means cannot be sampled still loads — placed from
    the Stage A splats (the pre-fix behaviour)."""
    from mindmap.app import viewport_splat_bundle as vsb
    monkeypatch.setattr(vsb, "sample_positions", lambda idx, **kw: np.zeros((0, 3), "f8"))
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    coarse = np.concatenate([_want_centers(bundle, st, b, st.level)
                             for b in range(st.blocks.n)]).astype("f8")
    assert np.allclose(st.summary["pivot"], np.median(coarse, 0), atol=1e-4)


def test_load_rows_report_chunk_progress_then_done(vp, bundle):
    node = _add(vp, bundle)
    rows = vp.asset_load_rows()
    assert rows[0]["status"] in ("queued", "loading")
    assert _drive(vp, lambda: node["state"] == "ready")
    rows = vp.asset_load_rows()
    assert rows[0]["status"] == "done" and rows[0]["frac"] == 1.0


def test_bundle_is_off_without_the_config_flag(qapp, bundle):
    from mindmap.app.viewport import Viewport
    vp = Viewport(boot_scene=False)
    vp.splat_lod_bundles = False
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "error")
    assert any("splat.lod_bundles" in m for m in vp.asset_stats["quarantined"])
    assert vp._bundle_draw_nodes() == []


def test_missing_bundle_is_quarantined(vp, tmp_path):
    node = _add(vp, tmp_path / "nope" / "lod-meta.json")
    assert _drive(vp, lambda: node["state"] == "error")
    assert vp.asset_stats["quarantined"]


def test_bad_chunk_quarantines_the_bundle(vp, bundle):
    (bundle.parent / "1_0" / "quats.webp").unlink()
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "error")
    st = vp._splat_bundles[str(bundle)]
    assert st.error is not None and not st.futures
    assert vp._bundle_draw_nodes() == []


def _want_centers(bundle, st, block, level):
    """The decoder's own centres for one (block, level), in the bundle frame."""
    from mindmap.assets.sog_lod import open_chunk
    parts = [open_chunk(st.index.chunk_meta(r.chunk)).decode(
        r.offset, r.count, 3)["center"] for r in st.blocks.refs[(block, level)]]
    return np.concatenate(parts)


def test_finer_level_is_refused_until_stage_a_is_placed(vp, bundle):
    _add(vp, bundle)
    assert _drive(vp, lambda: str(bundle) in vp._splat_bundles)
    st = vp._splat_bundles[str(bundle)]
    assert st.summary is None
    assert vp._bundle_request(st, 0, 0) is False
    assert _drive(vp, lambda: st.complete())
    assert vp._bundle_request(st, 0, 0) is True


def test_finer_record_is_shifted_by_the_stage_a_pivot(vp, bundle):
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    piv, summary = st.piv.copy(), dict(st.summary)
    for b in range(st.blocks.n):
        assert vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(st.blocks.n)))
    assert np.array_equal(st.piv, piv)                    # the node does not move
    assert st.summary["seat_min_y"] == summary["seat_min_y"]
    for b in range(st.blocks.n):
        payload = vp._bundle_record(st, b, 0)
        got = np.asarray(payload["center"], "f8") + piv
        assert np.allclose(got, _want_centers(bundle, st, b, 0), atol=1e-2)
        assert payload["seat_min_y"] == summary["seat_min_y"]


def test_records_have_their_own_cache_keys(vp, bundle):
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    for b in range(st.blocks.n):
        vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(st.blocks.n)))
    coarse = {vp._bundle_record(st, b, st.level)["sha"] for b in range(st.blocks.n)}
    fine = {vp._bundle_record(st, b, 0)["sha"] for b in range(st.blocks.n)}
    assert len(coarse | fine) == 4
    assert all(vp._splat_payloads[s]["n"] for s in coarse | fine)


def test_drawn_nodes_stay_on_the_coarse_level_after_finer_records(vp, bundle):
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    for b in range(st.blocks.n):
        vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(st.blocks.n)))
    draws = vp._bundle_draw_nodes()
    assert sum(vp._splat_payloads[d["sha"]]["n"] for d in draws) == 456


def test_a_failed_finer_record_is_dropped_not_quarantined(vp, bundle, monkeypatch):
    import mindmap.app.viewport_splat_bundle as vsb
    real = vsb.decode_slices

    def boom(index, refs, deg, key):
        if key.split("|")[-2] == "0":              # key = real|block|level|degree
            raise RuntimeError("disk gone")
        return real(index, refs, deg, key)

    monkeypatch.setattr(vsb, "decode_slices", boom)
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    st = vp._splat_bundles[str(bundle)]
    assert vp._bundle_request(st, 0, 0)
    assert _drive(vp, lambda: (0, 0) in st.failed)
    assert st.error is None and node["state"] == "ready"
    assert vp._bundle_request(st, 0, 0) is False
    assert vp.asset_stats["quarantined"] == []


def test_deleting_the_parent_drops_its_chunk_nodes(vp, bundle):
    node = _add(vp, bundle)
    assert _drive(vp, lambda: node["state"] == "ready")
    assert vp._bundle_draw_nodes()
    vp.set_assets([])
    assert vp._bundle_draw_nodes() == []

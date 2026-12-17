"""SOG LOD bundle decoder (phase 1): tree index + chunk slice decode.

Runs against tests/fixtures/sog_lod_tiny (1456 real splats from a splat-transform
LOD bundle, see scripts/make_sog_lod_fixture.py). expected.npz is a naive
loop-based decode of the same splats; the vectorised decoder must match it.
"""

import json
import shutil
from pathlib import Path

import numpy as np
import pytest

from mindmap.assets.glb import AssetError
from mindmap.assets.sog_lod import SH_COEFFS, _expmap_unit, decode_ref, open_chunk
from mindmap.assets.sog_lod_tree import load_lod_index, parse_lod_meta
from mindmap.render.splatpack import pack_sh, sh_stride

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "sog_lod_tiny"
N = 1456


@pytest.fixture(scope="module")
def ref():
    return np.load(FIX / "expected.npz")


@pytest.fixture(scope="module")
def index():
    return load_lod_index(FIX / "lod-meta.json")


@pytest.fixture(scope="module")
def full(index):
    return open_chunk(FIX / "0_0" / "meta.json").decode(0, N, 3)


# ------------------------------------------------------------------ tree
def test_fixture_tree_levels_and_counts(index):
    assert index.lod_levels == 2
    assert index.counts == (1000, 456)
    assert len(index.leaves) == 2
    assert index.filenames == ("0_0/meta.json",)


def test_slices_cover_each_level_exactly(index):
    for lod, want in ((0, 1000), (1, 456)):
        got = sum(ref.count for _leaf, ref in index.slices(lod))
        assert got == want


# ------------------------------------------------------------ placement sample
def test_sample_positions_defaults_to_the_whole_level0_set(index):
    from mindmap.assets.sog_lod import sample_positions
    pts = sample_positions(index)
    assert len(pts) == index.counts[0]


def test_sample_positions_matches_the_decoded_level0_centers(index):
    """Means-only decode + the same Rx(-90) fix must reproduce decode()'s
    centres exactly — placement and drawing agree on one frame."""
    from mindmap.assets.sog_lod import decode_slices, sample_positions
    full = decode_slices(index, [r for _l, r in index.slices(0)], 0)
    a = np.sort(np.asarray(full["center"], "f8").ravel())
    b = np.sort(sample_positions(index).ravel())
    assert a.shape == b.shape and np.allclose(a, b, atol=1e-4)


def test_sample_positions_random_subset_within_budget(index):
    from mindmap.assets.sog_lod import decode_slices, sample_positions
    pts = sample_positions(index, budget=40)
    assert 0 < len(pts) <= 64                       # near-budget, not all 1000
    full = np.asarray(decode_slices(index, [r for _l, r in index.slices(0)], 0)
                      ["center"], "f8")
    d = np.linalg.norm(pts[:, None, :] - full[None, :, :], axis=2).min(1)
    assert d.max() < 1e-3                           # every row is a real splat


def test_sample_positions_is_deterministic(index):
    from mindmap.assets.sog_lod import sample_positions
    a = sample_positions(index, budget=200)
    b = sample_positions(index, budget=200)
    assert np.array_equal(a, b)


def test_leaf_refs_point_at_the_expected_ranges(index):
    spans = sorted((r.offset, r.count, r.lod) for leaf in index.leaves
                   for r in leaf.refs.values())
    assert spans == [(0, 700, 0), (700, 300, 0), (1000, 300, 1), (1300, 156, 1)]


def test_leaf_bounds_contain_their_splats_in_the_raw_frame(index, full):
    """Tree bounds are PLY-frame (raw). Undo the decoder's Rx(-90) fix and check
    every splat of every leaf sits inside that leaf's bound."""
    c = np.asarray(full["center"], "f8")
    raw = np.stack([c[:, 0], -c[:, 2], c[:, 1]], 1)
    for leaf in index.leaves:
        lo, hi = np.asarray(leaf.bound_min), np.asarray(leaf.bound_max)
        for ref in leaf.refs.values():
            seg = raw[ref.offset:ref.offset + ref.count]
            assert np.all(seg >= lo - 1e-2) and np.all(seg <= hi + 1e-2)


def test_root_bound_contains_every_leaf(index):
    for leaf in index.leaves:
        assert all(index.root_min[k] <= leaf.bound_min[k] for k in range(3))
        assert all(index.root_max[k] >= leaf.bound_max[k] for k in range(3))


def _meta(**over):
    base = {"version": 1, "lodLevels": 2, "counts": [4, 2], "filenames": ["a/meta.json"],
            "tree": {"bound": {"min": [0, 0, 0], "max": [1, 1, 1]},
                     "lods": {"0": {"file": 0, "offset": 0, "count": 4},
                              "1": {"file": 0, "offset": 4, "count": 2}}}}
    base.update(over)
    return json.dumps(base)


def test_parses_a_minimal_valid_document():
    idx = parse_lod_meta(_meta(), "x/lod-meta.json")
    assert idx.counts == (4, 2) and len(idx.leaves) == 1


def test_missing_version_is_accepted_as_pre_versioning():
    doc = json.loads(_meta())
    del doc["version"]
    assert parse_lod_meta(json.dumps(doc), "x.json").counts == (4, 2)


@pytest.mark.parametrize("over,why", [
    ({"version": 2}, "version"),
    ({"lodLevels": 0}, "lodLevels"),
    ({"lodLevels": True}, "lodLevels"),
    ({"filenames": [1]}, "filenames"),
    ({"counts": [4]}, "counts"),
    ({"counts": [5, 2]}, "count mismatch"),
    ({"tree": []}, "tree"),
])
def test_malformed_documents_raise_parse_errors(over, why):
    with pytest.raises(AssetError) as ei:
        parse_lod_meta(_meta(**over), "x.json")
    assert ei.value.kind == "parse"
    assert why in str(ei.value)


def test_out_of_range_file_index_is_rejected():
    doc = json.loads(_meta())
    doc["tree"]["lods"]["0"]["file"] = 3
    with pytest.raises(AssetError, match="file index"):
        parse_lod_meta(json.dumps(doc), "x.json")


def test_negative_offset_is_rejected():
    doc = json.loads(_meta())
    doc["tree"]["lods"]["0"]["offset"] = -1
    with pytest.raises(AssetError, match="offset"):
        parse_lod_meta(json.dumps(doc), "x.json")


def test_invalid_json_is_a_parse_error():
    with pytest.raises(AssetError) as ei:
        parse_lod_meta("{not json", "x.json")
    assert ei.value.kind == "parse"


def test_missing_bundle_is_not_found(tmp_path):
    with pytest.raises(AssetError) as ei:
        load_lod_index(tmp_path / "nope" / "lod-meta.json")
    assert ei.value.kind == "not-found"


# ------------------------------------------------------------------ decode
def test_decode_matches_the_naive_reference(full, ref):
    for key in ("center", "quat", "scale", "color", "alpha"):
        got = np.asarray(full[key], "f8").reshape(ref[key].shape)
        scale = max(1.0, float(np.abs(ref[key]).max()))
        assert np.abs(got - ref[key]).max() <= 2e-3 * scale, key


def test_sh_matches_the_naive_reference(full, ref):
    got = np.asarray(full["sh"], "f8")
    assert got.shape == (N, 45)
    assert np.abs(got - ref["sh"]).max() <= 2e-3 * max(1.0, np.abs(ref["sh"]).max())


def test_payload_contract_matches_the_ply_path(full):
    assert full["kind"] == "splat" and full["fmt"] == "sog"
    assert full["n"] == N and full["has_sh"] is True and full["approx_shape"] is False
    assert full["center"].dtype == np.float32 and full["center"].shape == (N, 3)
    for key in ("quat", "scale", "color", "alpha"):
        assert full[key].dtype == np.float16, key
    assert full["sh"].dtype == np.float16
    assert full["center"].ndim == 2 and full["center"].shape[1] == 3


def test_quaternions_are_unit_and_alpha_is_linear(full):
    q = np.asarray(full["quat"], "f8")
    assert np.allclose(np.linalg.norm(q, axis=1), 1.0, atol=2e-3)
    a = np.asarray(full["alpha"], "f8")
    assert a.min() >= 0.0 and a.max() <= 1.0


def test_scales_are_finite_and_positive(full):
    s = np.asarray(full["scale"], "f8")
    assert np.all(np.isfinite(s)) and s.min() > 0.0


def test_bounds_contain_the_centres(full):
    c = np.asarray(full["center"], "f8")
    assert np.all(c >= np.asarray(full["bbox_min"], "f8") - 1e-3)
    assert np.all(c <= np.asarray(full["bbox_max"], "f8") + 1e-3)
    assert np.all(np.asarray(full["robust_min"]) >= np.asarray(full["bbox_min"]) - 1e-3)


def test_sh_degree_keeps_the_leading_coefficients(full):
    full3 = np.asarray(full["sh"]).reshape(N, 3, 15)
    for deg in (1, 2):
        p = open_chunk(FIX / "0_0" / "meta.json").decode(0, N, deg)
        k = SH_COEFFS[deg]
        assert p["sh"].shape == (N, 3 * k)
        assert np.array_equal(np.asarray(p["sh"]).reshape(N, 3, k), full3[:, :, :k])


def test_degree_zero_has_no_sh(index):
    p = open_chunk(FIX / "0_0" / "meta.json").decode(0, 50, 0)
    assert p["sh"] is None and p["has_sh"] is False


def test_slice_decode_equals_the_same_rows_of_the_full_decode(full):
    ch = open_chunk(FIX / "0_0" / "meta.json")
    part = ch.decode(700, 300, 3)
    assert np.array_equal(part["center"], full["center"][700:1000])
    assert np.array_equal(part["sh"], full["sh"][700:1000])


def test_payload_packs_with_the_gpu_packers(full):
    stride = sh_stride(3)
    packed = pack_sh(full, 3)
    assert packed.shape == (N, stride * 4)


def test_decode_ref_follows_the_tree(index):
    leaf = index.leaves[1]
    r = leaf.refs[0]
    p = decode_ref(index, r, 3)
    assert p["n"] == r.count


def test_cache_returns_the_same_chunk_object():
    a = open_chunk(FIX / "0_0" / "meta.json")
    b = open_chunk(FIX / "0_0" / "meta.json")
    assert a is b


def test_slice_outside_the_chunk_is_rejected():
    ch = open_chunk(FIX / "0_0" / "meta.json")
    with pytest.raises(AssetError, match="outside chunk"):
        ch.decode(N - 10, 20, 3)


def test_missing_texture_is_not_found(tmp_path):
    dst = tmp_path / "0_0"
    shutil.copytree(FIX / "0_0", dst)
    (dst / "quats.webp").unlink()
    with pytest.raises(AssetError) as ei:
        open_chunk(dst / "meta.json").decode(0, 10, 3)
    assert ei.value.kind == "not-found"


def test_wrong_chunk_version_is_rejected(tmp_path):
    dst = tmp_path / "0_0"
    shutil.copytree(FIX / "0_0", dst)
    meta = json.loads((dst / "meta.json").read_text())
    meta["version"] = 9
    (dst / "meta.json").write_text(json.dumps(meta))
    with pytest.raises(AssetError, match="versions 2 and 3"):
        open_chunk(dst / "meta.json")


def test_undersized_texture_is_rejected(tmp_path):
    dst = tmp_path / "0_0"
    shutil.copytree(FIX / "0_0", dst)
    meta = json.loads((dst / "meta.json").read_text())
    meta["count"] = N + 5000                       # claims more than the textures hold
    (dst / "meta.json").write_text(json.dumps(meta))
    with pytest.raises(AssetError, match="texels"):
        open_chunk(dst / "meta.json")


def _encode_expmap(q):
    """Port of quat-expmap.ts encodeQuatExpMap: unit wxyz -> three exp-map bytes."""
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    q = np.where(q[:, :1] < 0, -q, q)
    sv = np.linalg.norm(q[:, 1:], axis=1)
    k = np.where(sv > 1e-12, np.arctan2(sv, q[:, 0]) / np.maximum(sv, 1e-12), 1.0) / (np.pi / 2)
    return np.clip(np.round(q[:, 1:] * k[:, None] * 127 + 128), 0, 255)


def test_expmap_v3_quaternions_round_trip():
    rng = np.random.default_rng(7)
    q = rng.normal(size=(5000, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    back = _expmap_unit(_encode_expmap(q))
    assert np.allclose(np.linalg.norm(back, axis=1), 1.0, atol=1e-9)
    assert np.allclose(_expmap_unit(np.full((1, 3), 128.0)), [[1, 0, 0, 0]])
    err_deg = np.degrees(2 * np.arccos(np.clip(np.abs(np.sum(q * back, axis=1)), 0, 1)))
    assert err_deg.max() < 1.5

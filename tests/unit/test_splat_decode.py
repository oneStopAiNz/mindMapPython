"""Splat decoder tests (splat plan M1): PLY + .splat v1/v2 decode math,
incremental byte-budget IO, malformed-file quarantine, and a guarded
end-to-end pass over the real assets/splats/dragon.ply capture."""

import math
import struct
from pathlib import Path

import numpy as np
import pytest

from mindmap.assets.glb import AssetError, file_sha1
from mindmap.assets.splat import (LEGACY_SPLAT_SCALE, SplatDecoder,
                                  is_splat_file, load_payload, qmul_wxyz,
                                  qrot_wxyz)

REPO = Path(__file__).resolve().parents[2]
DRAGON = REPO / "assets" / "splats" / "dragon.ply"

_ST = {"f4": "f", "u1": "B", "i4": "i"}       # struct.pack codes
_PLYT = {"f4": "float", "u1": "uchar", "i4": "int"}   # names in the header


def _ply(path, rows, props):
    """props: [(name, type)] in file order; rows: list of dicts."""
    hdr = ["ply", "format binary_little_endian 1.0",
           f"element vertex {len(rows)}"]
    hdr += [f"property {_PLYT[t]} {n}" for n, t in props]
    hdr.append("end_header")
    fmt = "<" + "".join(_ST[t] for _, t in props)
    body = b"".join(struct.pack(fmt, *[r.get(n, 0) for n, _ in props])
                    for r in rows)
    path.write_bytes(("\n".join(hdr) + "\n").encode("ascii") + body)
    return path


def _std_row(**kw):
    r = {"x": 0.0, "y": 0.0, "z": 0.0, "opacity": 0.0,
         "scale_0": 0.0, "scale_1": 0.0, "scale_2": 0.0,
         "rot_0": 1.0, "rot_1": 0.0, "rot_2": 0.0, "rot_3": 0.0,
         "f_dc_0": 0.0, "f_dc_1": 0.0, "f_dc_2": 0.0}
    r.update(kw)
    return r


_STD_PROPS = [(k, "f4") for k in _std_row()]


# ---------------------------------------------------------------- quaternion
def test_qmul_identity_and_noncommutative():
    ident = np.array([[1.0, 0, 0, 0]])
    a = np.array([[0.5, -0.5, 0.5, 0.5]])
    assert np.allclose(qmul_wxyz(ident, a), a)
    assert np.allclose(qmul_wxyz(a, ident), a)
    assert not np.allclose(qmul_wxyz(a, a), a)


def test_world_fix_center_and_quat_stay_consistent():
    """Rx(-90): center (x,y,z)->(x,z,-y) must equal qrot by q' = qx90 (x) q
    for a z-90 splat rotation — the position flip and the quat bake agree."""
    qz = np.array([math.sqrt(0.5), 0, 0, math.sqrt(0.5)])     # +90 about z
    qx90 = np.array([math.sqrt(0.5), -math.sqrt(0.5), 0, 0])  # Rx(-90)
    qp = qmul_wxyz(qx90, qz)
    assert np.allclose(qp, [0.5, -0.5, 0.5, 0.5], atol=1e-6)
    v = np.array([1.0, 0, 0])
    assert np.allclose(qrot_wxyz(qp, v), qrot_wxyz(qx90, qrot_wxyz(qz, v)),
                       atol=1e-6)
    # Rz(90) takes (1,0,0)->(0,1,0); the world flip sends it to (0,0,-1)
    assert np.allclose(qrot_wxyz(qp, v), [0.0, 0.0, -1.0], atol=1e-6)


# --------------------------------------------------------------------- PLY
def test_ply_decode_bakes_values(tmp_path):
    rows = [_std_row(x=0, y=0, z=0, opacity=0.0, scale_0=-1.0),
            _std_row(x=1, y=2, z=3, opacity=2.0, scale_1=1.0,
                     f_dc_0=1.0, f_dc_1=-2.0)]
    _ply(tmp_path / "a.ply", rows, _STD_PROPS)
    p = load_payload(tmp_path / "a.ply")
    assert p["fmt"] == "ply" and p["n"] == 2 and p["kind"] == "splat"
    # Y-up flip about the raw mean: flipped centers (0,0,0),(1,3,-2)
    got = p["center"].astype("f8")
    assert np.allclose(got[1] - got[0], [1, 3, -2], atol=1e-3)
    # identity quat becomes the world-fix quat qx(-90)
    assert np.allclose(p["quat"][0], [0.7071, -0.7071, 0, 0], atol=2e-3)
    # scales: exp of log values; opacity: sigmoid
    assert p["scale"][0, 0] == pytest.approx(math.exp(-1), rel=1e-3)
    assert p["scale"][1, 1] == pytest.approx(math.e, rel=1e-3)
    assert p["alpha"][0] == pytest.approx(0.5, rel=1e-3)
    assert p["alpha"][1] == pytest.approx(1 / (1 + math.exp(-2)), rel=1e-3)
    # DC color 0.5 + SH_C0*f_dc, NOT clamped (bands are added in-shader;
    # the original clamps only after the full SH sum)
    assert p["color"][0, 0] == pytest.approx(0.5, rel=1e-3)
    assert p["color"][1, 0] == pytest.approx(0.5 + 0.28209479, rel=1e-3)
    assert p["color"][1, 1] == pytest.approx(0.5 - 2 * 0.28209479, abs=1e-3)
    assert p["sh"] is None and not p["has_sh"]
    # origin-normalized bounds + GLB-style derived seat
    assert np.all(np.abs((p["bbox_min"] + p["bbox_max"]) / 2) < 1e-3)
    # robust seat: near the bbox floor, but never the exact min (floaters)
    assert p["seat_min_y"] == pytest.approx(float(p["bbox_min"][1]), abs=0.05)
    assert p["sha"] == file_sha1(tmp_path / "a.ply")
    assert p["bytes_cpu"] > 0


def test_ply_property_order_and_extras_ignored(tmp_path):
    """Header order is arbitrary; unknown / extra properties (normals, red)
    must not shift the row layout."""
    props = [("nx", "f4"), ("scale_2", "f4"), ("red", "u1"), ("z", "f4"),
             ("rot_3", "f4"), ("rot_0", "f4"), ("rot_1", "f4"),
             ("rot_2", "f4"), ("x", "f4"), ("y", "f4"), ("opacity", "f4"),
             ("scale_0", "f4"), ("scale_1", "f4"), ("f_dc_2", "f4"),
             ("f_dc_0", "f4"), ("f_dc_1", "f4")]
    rows = [_std_row(x=4, y=5, z=6, nx=9, red=128), _std_row()]
    _ply(tmp_path / "o.ply", rows, props)
    p = load_payload(tmp_path / "o.ply")
    got = p["center"].astype("f8")
    assert np.allclose(got[0] - got[1], [4, 6, -5], atol=1e-3)   # flip (4,5,6)


def test_ply_full_sh_band_stored(tmp_path):
    props = _STD_PROPS + [(f"f_rest_{i}", "f4") for i in range(45)]
    rows = [{**_std_row(), **{f"f_rest_{i}": float(i) for i in range(45)}}]
    _ply(tmp_path / "sh.ply", rows, props)
    p = load_payload(tmp_path / "sh.ply")
    assert p["has_sh"] and p["sh"].shape == (1, 45)
    assert p["sh"][0, 0] == 0 and p["sh"][0, 44] == 44


def test_ply_opacity_linear_variant(tmp_path):
    """PlayCanvas/SuperSplat exports carry opacity_linear (alpha already
    applied) instead of the logit opacity: use as-is, clamp >1 (merged
    splats), never re-sigmoid."""
    props = [(n, t) for n, t in _STD_PROPS if n != "opacity"] \
        + [("opacity_linear", "f4")]
    rows = [_std_row(opacity_linear=0.25), _std_row(opacity_linear=1.8),
            _std_row(opacity_linear=-0.2)]
    _ply(tmp_path / "lin.ply", rows, props)
    p = load_payload(tmp_path / "lin.ply")
    assert p["fmt"] == "ply" and p["n"] == 3
    assert p["alpha"][0] == pytest.approx(0.25, rel=1e-3)
    assert p["alpha"][1] == pytest.approx(1.0)
    assert p["alpha"][2] == pytest.approx(0.0)


def test_ply_prefers_opacity_linear_when_both(tmp_path):
    """Both attributes present (decimated SOG v3 re-export): the linear one
    is authoritative, sigmoid(0)=0.5 must NOT appear."""
    props = _STD_PROPS + [("opacity_linear", "f4")]
    rows = [_std_row(opacity=0.0, opacity_linear=0.9)]
    _ply(tmp_path / "both.ply", rows, props)
    p = load_payload(tmp_path / "both.ply")
    assert p["alpha"][0] == pytest.approx(0.9, rel=1e-3)


def test_ply_median_pivot_and_robust_extent(tmp_path):
    """Origin = median centre, not bbox mid: one far outlier must not drag
    the pivot (or the fit extent) away from the dense mass."""
    rows = [_std_row(x=float(i)) for i in range(8)] + [_std_row(x=100.0)]
    _ply(tmp_path / "out.ply", rows, _STD_PROPS)
    p = load_payload(tmp_path / "out.ply")
    c = p["center"].astype("f8")
    assert np.abs(np.median(c, axis=0)).max() < 1e-4       # pivot == median
    mn, mx = p["bbox_min"].astype("f8"), p["bbox_max"].astype("f8")
    assert mn[0] == pytest.approx(-4.0, abs=1e-3)          # 0..7 minus median 4
    assert mx[0] == pytest.approx(96.0, abs=1e-3)          # outlier still listed
    assert abs((mn[0] + mx[0]) * 0.5) > 1.0                # bbox mid NOT origin
    assert p["robust_extent"] == pytest.approx(92.48, rel=1e-3)  # p99-p1, x
    assert p["robust_max"][0] == pytest.approx(88.56, abs=0.1)   # x=100 cut
    assert p["robust_min"][0] == pytest.approx(-3.92, abs=0.1)


def test_ply_incremental_matches_full(tmp_path):
    rows = [_std_row(x=float(i), y=i * 2, z=-i, opacity=i - 3)
            for i in range(500)]
    _ply(tmp_path / "i.ply", rows, _STD_PROPS)
    full = load_payload(tmp_path / "i.ply")
    d = SplatDecoder(tmp_path / "i.ply")
    steps = 0
    while not d.step(4096):                   # tiny budget: many pumps
        steps += 1
        assert steps < 1000                   # no runaway
    assert steps > 5                          # really was incremental
    got = d.payload
    assert got["sha"] == full["sha"]          # streamed hash == full-file hash
    for k in ("center", "quat", "scale", "color", "alpha"):
        assert np.allclose(got[k].astype("f8"), full[k].astype("f8"))


# ------------------------------------------------------------------ .splat
def test_splat32_roundtrip(tmp_path):
    dt = np.dtype([("pos", "<f4", 3), ("scale", "<f4", 3),
                   ("rgba", "u1", 4), ("rot", "u1", 4)])
    rec = np.zeros(3, dt)
    rec["pos"] = [[0, 0, 0], [1, 2, 3], [2, 4, 6]]
    rec["scale"] = [[0.01, 0.02, 0.03]] * 3
    rec["rgba"] = [[255, 128, 0, 200]] * 3
    # w packed alone: (0.703*128)+128 -> normalizes back to ~identity
    rec["rot"] = [int(128 + 128 * math.sqrt(0.5)), 128, 128, 128]
    (tmp_path / "s.splat").write_bytes(rec.tobytes())
    p = load_payload(tmp_path / "s.splat")
    assert p["fmt"] == "splat32" and p["n"] == 3
    assert not p["approx_shape"]
    # no y-flip: inter-row deltas match the raw positions (centers are
    # origin-normalized, so absolute values differ by a constant)
    got = p["center"].astype("f8")
    assert np.allclose(got[2] - got[0], [2, 4, 6])
    assert p["color"][1, 0] == pytest.approx(1.0)
    assert p["alpha"][1] == pytest.approx(200 / 255, rel=1e-2)
    assert np.allclose(p["quat"][1].astype("f8"), [1, 0, 0, 0], atol=2e-2)


def test_splat16_legacy_shape_fallback(tmp_path):
    dt = np.dtype([("pos", "<f4", 3), ("rgba", "u1", 4)])
    rec = np.zeros(2, dt)
    rec["pos"] = [[0, 0, 0], [0.5, 0.25, 0.125]]
    rec["rgba"] = [[10, 20, 30, 255]]
    (tmp_path / "old.splat").write_bytes(rec.tobytes())
    p = load_payload(tmp_path / "old.splat")
    assert p["fmt"] == "splat16" and p["approx_shape"]
    assert np.allclose(p["scale"].astype("f8"), LEGACY_SPLAT_SCALE,
                       rtol=1e-3)
    assert np.allclose(p["quat"].astype("f8"), [1, 0, 0, 0])
    assert p["color"][0, 1] == pytest.approx(20 / 255, rel=1e-2)


def test_splat16_even_multiple_of_32_bytes(tmp_path):
    # 4 v1 records = 64 B, also divisible by 32: the plausibility sniff must
    # read the RGBA bytes at offset 12 as float32 (0xFFFFFFFF = NaN), reject
    # the 32 B layout, and fall back to splat16.
    dt = np.dtype([("pos", "<f4", 3), ("rgba", "u1", 4)])
    rec = np.zeros(4, dt)
    rec["pos"] = [[0, 0, 0], [1, 1, 1], [2, 2, 2], [3, 3, 3]]
    rec["rgba"] = [[255, 255, 255, 255]]
    (tmp_path / "mixed.splat").write_bytes(rec.tobytes())
    assert load_payload(tmp_path / "mixed.splat")["fmt"] == "splat16"


# ------------------------------------------------------------- quarantine
BAD_PLYS = {
    "garbage": lambda p: p.write_bytes(b"nope"),
    "ascii": lambda p: p.write_bytes(
        b"ply\nformat ascii 1.0\nelement vertex 1\nproperty float x\n"
        b"end_header\n1.0\n"),
    "mesh-ply": lambda p: p.write_bytes(
        b"ply\nformat binary_little_endian 1.0\nelement vertex 2\n"
        b"property float x\nproperty float y\nproperty float z\nend_header\n"
        + b"\x00" * 24),
    "empty-vertex": lambda p: p.write_bytes(
        b"ply\nformat binary_little_endian 1.0\nelement vertex 0\n"
        b"end_header\n"),
}


@pytest.mark.parametrize("name", list(BAD_PLYS))
def test_quarantine_parse_kind(tmp_path, name):
    f = tmp_path / f"bad-{name}.ply"
    BAD_PLYS[name](f)
    with pytest.raises(AssetError) as ei:
        load_payload(f)
    assert ei.value.kind == "parse"


def test_truncated_ply_data(tmp_path):
    rows = [_std_row(x=float(i)) for i in range(300)]
    f = tmp_path / "trunc.ply"
    _ply(f, rows, _STD_PROPS)
    data = f.read_bytes()
    f.write_bytes(data[:len(data) - 100])      # cut mid vertex-block
    with pytest.raises(AssetError) as ei:
        load_payload(f)
    assert ei.value.kind == "parse"
    assert "end of file" in ei.value.detail


def test_missing_file_kind(tmp_path):
    with pytest.raises(AssetError) as ei:
        load_payload(tmp_path / "nope.ply")
    assert ei.value.kind == "not-found"


def test_payload_not_ready_guard(tmp_path):
    rows = [_std_row(x=float(i)) for i in range(2000)]
    f = _ply(tmp_path / "g.ply", rows, _STD_PROPS)
    d = SplatDecoder(f)
    d.step(256)
    assert not d.done
    with pytest.raises(AssetError):
        _ = d.payload
    assert 0.0 <= d.progress < 1.0
    d.close()


# ---------------------------------------------------------------- dragon
def test_is_splat_file():
    assert is_splat_file("x/a.PLY") and is_splat_file("b/a.splat")
    assert not is_splat_file("b/a.glb")


@pytest.mark.skipif(not DRAGON.exists(), reason="test capture not present")
@pytest.mark.slow
def test_dragon_ply_real_capture():
    p = load_payload(DRAGON)
    assert p["fmt"] == "ply"
    assert p["n"] == 395350
    assert p["has_sh"] and p["sh"].shape == (p["n"], 45)
    assert np.all(np.isfinite(p["center"]))
    assert np.allclose(p["center"].max(axis=0), p["bbox_max"], atol=1e-3)
    qn = np.linalg.norm(p["quat"].astype("f8"), axis=1)
    assert np.allclose(qn, 1.0, atol=2e-3)
    assert np.all(p["alpha"] >= 0) and np.all(p["alpha"] <= 1)
    assert np.all(p["scale"] > 0)
    # median pivot: a compact capture has median ~= bbox mid, bounds straddle
    assert p["bbox_min"][1] < 0 < p["bbox_max"][1]
    assert 0.2 < p["robust_extent"] < 1.0          # whole dragon ~0.4 units
    assert float(np.abs(np.median(p["center"], axis=0)).max()) < 0.05
    assert p["sha"] == file_sha1(DRAGON)

"""Build the tiny SOG LOD test fixture from a real downloaded bundle.

Source: a splat-transform LOD bundle folder (``lod-meta.json`` + chunk folders),
e.g. ``assets/splats/scene``. Output: ``tests/fixtures/sog_lod_tiny``.

What it does (all from real data, nothing synthesised):
  * crops chunk ``0_0`` to its first 1456 splats (exactly two texture rows, so the
    flat texel indexing of the source is unchanged);
  * compacts the SH palette to the labels those splats use and re-points the
    labels at the compacted palette (the decoded SH values are unchanged);
  * writes a two-level ``lod-meta.json`` over those splats (level 0: 1000 splats,
    level 1: 456), with leaf bounds taken from the decoded positions;
  * writes ``expected.npz``: the full 1456-splat decode from a deliberately naive,
    loop-based implementation of the splat-transform rules, which the unit tests
    compare against the vectorised decoder.

Run from the repo root:  .\\.venv\\Scripts\\python.exe scripts\\make_sog_lod_fixture.py [SRC]
"""

from __future__ import annotations

import json
import math
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "splats" / "scene"
DST = ROOT / "tests" / "fixtures" / "sog_lod_tiny"
ROWS = 2                 # 2 x 728 texels = 1456 splats
N = 1456
W = 728
SH_C0 = 0.28209479177387814


def load(path):
    return np.asarray(Image.open(path).convert("RGBA"), dtype=np.uint8)


def save_lossless(arr, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path, format="WEBP", lossless=True)


def naive_decode(meta, tex, centroids_full, labels_full, palette_count):
    """Loop-based reference: one splat at a time, straight from read-sog.ts."""
    lo, hi = tex["lo"], tex["hi"]
    mins, maxs = meta["means"]["mins"], meta["means"]["maxs"]
    sc_code, c0_code, shn_code = (meta["scales"]["codebook"], meta["sh0"]["codebook"],
                                  meta["shN"]["codebook"])
    out = {k: [] for k in ("center", "quat", "scale", "color", "alpha", "sh")}
    cen_h = centroids_full.shape[0]
    for g in range(N):
        pos = []
        for k in range(3):
            v = int(lo[g, k]) | (int(hi[g, k]) << 8)
            span = (maxs[k] - mins[k]) or 1.0
            val = mins[k] + span * (v / 65535.0)
            pos.append(math.copysign(math.exp(abs(val)) - 1.0, val))
        out["center"].append([pos[0], pos[2], -pos[1]])          # Rx(-90)

        q = tex["quats"][g]
        tag = int(q[3])
        if 252 <= tag <= 255:
            m = tag - 252
            packed = [((int(q[i]) / 255.0) * 2 - 1) / math.sqrt(2) for i in range(3)]
            idx = [[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]][m]
            rot = [0.0, 0.0, 0.0, 0.0]
            for slot, val in zip(idx, packed):
                rot[slot] = val
            rot[m] = math.sqrt(max(0.0, 1.0 - sum(p * p for p in packed)))
        else:
            rot = [1.0, 0.0, 0.0, 0.0]
        nrm = math.sqrt(sum(r * r for r in rot)) or 1.0
        w, x, y, z = (r / nrm for r in rot)
        a = (math.sqrt(0.5), -math.sqrt(0.5), 0.0, 0.0)          # QX90, wxyz
        qw = a[0] * w - a[1] * x - a[2] * y - a[3] * z
        qx = a[0] * x + a[1] * w + a[2] * z - a[3] * y
        qy = a[0] * y - a[1] * z + a[2] * w + a[3] * x
        qz = a[0] * z + a[1] * y - a[2] * x + a[3] * w
        out["quat"].append([qw, qx, qy, qz])

        out["scale"].append([math.exp(min(max(sc_code[int(tex["scales"][g, k])], -20.0), 11.0))
                             for k in range(3)])
        out["color"].append([0.5 + SH_C0 * c0_code[int(tex["sh0"][g, k])] for k in range(3)])
        out["alpha"].append(min(max(int(tex["sh0"][g, 3]) / 255.0, 0.0), 1.0))

        label = int(labels_full[g, 0]) | (int(labels_full[g, 1]) << 8)
        sh = [0.0] * 45
        for c in range(3):
            for j in range(15):
                cy, cx = label // 64, (label % 64) * 15 + j
                if label < palette_count and cy < cen_h and cx < 960:
                    sh[c * 15 + j] = shn_code[int(centroids_full[cy, cx, c])]
        out["sh"].append(sh)
    return {k: np.asarray(v, "f8") for k, v in out.items()}


def main():
    meta = json.loads((SRC / "0_0" / "meta.json").read_text(encoding="utf-8"))
    assert meta["count"] >= N, "source chunk too small"
    base = SRC / "0_0"
    if DST.exists():
        shutil.rmtree(DST)
    cdir = DST / "0_0"
    cdir.mkdir(parents=True)

    def crop(name, rows=ROWS):
        return load(base / name)[:rows].copy()

    tex = {
        "lo": crop(meta["means"]["files"][0]).reshape(-1, 4),
        "hi": crop(meta["means"]["files"][1]).reshape(-1, 4),
        "quats": crop(meta["quats"]["files"][0]).reshape(-1, 4),
        "scales": crop(meta["scales"]["files"][0]).reshape(-1, 4),
        "sh0": crop(meta["sh0"]["files"][0]).reshape(-1, 4),
    }
    full_cen = load(base / meta["shN"]["files"][0])          # (1024, 960, 4)
    full_lab = crop(meta["shN"]["files"][1]).reshape(-1, 4)[:N]
    labels = full_lab[:, 0].astype(np.int64) | (full_lab[:, 1].astype(np.int64) << 8)
    uniq = np.unique(labels)
    rows_needed = (len(uniq) + 63) // 64
    new_cen = np.zeros((rows_needed, 960, 4), np.uint8)
    remap = {int(L): i for i, L in enumerate(uniq)}
    for L, i in remap.items():
        src_row, src_c0 = L // 64, (L % 64) * 15
        dst_row, dst_c0 = i // 64, (i % 64) * 15
        new_cen[dst_row, dst_c0:dst_c0 + 15] = full_cen[src_row, src_c0:src_c0 + 15]
    new_lab = np.zeros((ROWS, W, 4), np.uint8)
    new_lab[..., 3] = 255
    flat = new_lab.reshape(-1, 4)
    flat[:N, 0] = [remap[int(L)] & 255 for L in labels]
    flat[:N, 1] = [remap[int(L)] >> 8 for L in labels]

    for name, arr in [(meta["means"]["files"][0], tex["lo"]),
                      (meta["means"]["files"][1], tex["hi"]),
                      (meta["quats"]["files"][0], tex["quats"]),
                      (meta["scales"]["files"][0], tex["scales"]),
                      (meta["sh0"]["files"][0], tex["sh0"])]:
        save_lossless(arr.reshape(ROWS, W, 4), cdir / name)
    save_lossless(new_cen, cdir / meta["shN"]["files"][0])
    save_lossless(new_lab, cdir / meta["shN"]["files"][1])

    cmeta = dict(meta)
    cmeta["count"] = N
    cmeta["shN"] = dict(meta["shN"], count=int(len(uniq)) if len(uniq) else 1)
    (cdir / "meta.json").write_text(json.dumps(cmeta, separators=(",", ":")), encoding="utf-8")

    # reference from the ORIGINAL full palette: the compacted fixture must match it
    ref = naive_decode(meta, tex, full_cen, full_lab, meta["shN"]["count"])
    # tree bounds live in the RAW (PLY) frame, as in real splat-transform bundles:
    # undo the Rx(-90) fix of the decoder: raw = (x, -z, y) from (x, z, -y)
    raw = np.stack([ref["center"][:, 0], -ref["center"][:, 2], ref["center"][:, 1]], 1)
    bounds = {}
    lod_refs = {
        "leafA": {"0": (0, 700), "1": (1000, 300)},
        "leafB": {"0": (700, 300), "1": (1300, 156)},
    }
    for leaf, levels in lod_refs.items():
        idx = np.concatenate([np.arange(o, o + c) for o, c in levels.values()])
        pts = raw[idx]
        bounds[leaf] = (pts.min(0) - 1e-3, pts.max(0) + 1e-3)
    root = (raw.min(0) - 1e-3, raw.max(0) + 1e-3)

    def node(leaf):
        lo_, hi_ = bounds[leaf]
        return {"bound": {"min": [float(v) for v in lo_], "max": [float(v) for v in hi_]},
                "lods": {lvl: {"file": 0, "offset": o, "count": c}
                         for lvl, (o, c) in lod_refs[leaf].items()}}

    lod = {
        "version": 1,
        "count": 1456,
        "counts": [1000, 456],
        "lodLevels": 2,
        "filenames": ["0_0/meta.json"],
        "tree": {"bound": {"min": [float(v) for v in root[0]], "max": [float(v) for v in root[1]]},
                 "children": [node("leafA"), node("leafB")]},
    }
    (DST / "lod-meta.json").write_text(json.dumps(lod, indent=1), encoding="utf-8")
    np.savez_compressed(DST / "expected.npz", **ref)
    (DST / "README.md").write_text(
        "Tiny SOG LOD fixture for tests/unit/test_sog_lod.py. Generated by\n"
        "scripts/make_sog_lod_fixture.py from chunk 0_0 of a splat-transform LOD\n"
        "bundle (first 1456 splats, compacted SH palette). expected.npz is a naive\n"
        "loop-based decode of the same splats; do not edit by hand.\n", encoding="utf-8")
    total = sum(p.stat().st_size for p in DST.rglob("*") if p.is_file())
    print(f"fixture: {DST}  {total / 1e6:.2f} MB  palette rows {rows_needed} "
          f"({len(uniq)} labels)")


if __name__ == "__main__":
    main()

"""Compare the bundle's level-0 point set against the source PLY payload stats.

The LOD bundle is placed from its COARSEST level (Stage A: ~78k splats), while
the PLY path fits on all 5M. If level-0 == the PLY splats, the two payloads
must agree on pivot (per-axis median) and p1/p99 up to float error — any drift
is exactly what moves the same content a few world units apart between
full.png and lod.png. Pure CPU, no Qt/GL.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from mindmap.assets.sog_lod_blocks import build_blocks          # noqa: E402
from mindmap.assets.sog_lod_tree import load_lod_index          # noqa: E402
from mindmap.assets.splat import SplatDecoder                   # noqa: E402

PLY = ROOT / "assets" / "splats" / "piazzo.ply"
LOD = ROOT / "assets" / "splats" / "piazzo" / "lod-meta.json"


def ply_stats():
    t = time.perf_counter()
    d = SplatDecoder(PLY)
    while not d.step(1 << 26):
        pass
    c = d.payload["center"]
    print(f"PLY: n={len(c)} decoded in {time.perf_counter() - t:.1f}s "
          f"(centre already median-pivoted)")
    return c


def lod_level_stats(level: int):
    idx = load_lod_index(LOD)
    t = time.perf_counter()
    parts = []
    for leaf_i, ref in idx.slices(level):
        from mindmap.assets import sog_lod
        parts.append(sog_lod.decode_ref(idx, ref, 0)["center"])
    c = np.concatenate(parts)
    print(f"LOD level {level}: n={len(c)} decoded in {time.perf_counter() - t:.1f}s")
    return c


def stats(c, label):
    med = np.median(c, 0)
    p1, p99 = np.percentile(c, [1, 99], axis=0)
    print(f"{label}: mean={c.mean(0).round(4)} median={med.round(4)} "
          f"p1={p1.round(4)} p99={p99.round(4)}")
    return med, p1, p99


if __name__ == "__main__":
    c_ply = ply_stats()
    m_ply, p1_ply, p99_ply = stats(c_ply, "PLY   (pivot-shifted)")
    # level 6 (Stage A placement source) and level 0 (should equal the PLY)
    for lvl in (6, 0):
        c = lod_level_stats(lvl)
        if lvl == 0:
            m, p1, p99 = stats(c, f"LOD L{lvl} raw      ")
            # PLY payload is already median-pivoted: compare L0 after removing
            # its own median — that is the PLY pivot-removal step. If L0 == PLY
            # splats, the quantile sets must now match to <1e-3 raw units.
            c0 = c - m
            m0, p1_0, p99_0 = stats(c0, f"LOD L{lvl} de-median ")
            print(f"     span PLY={(p99_ply-p1_ply).round(4)}  "
                  f"L0={ (p99_0-p1_0).round(4)}")
            rng = np.random.default_rng(0)
            s1 = np.sort(c_ply[rng.permutation(len(c_ply))[:40000]].ravel())
            s2 = np.sort(c0[rng.permutation(len(c0))[:40000]].ravel())
            k = min(len(s1), len(s2))
            print(f"     40k-sample quantile max|diff| PLY vs L0: "
                  f"{np.abs(s1[:k] - s2[:k]).max():.5f}  (0 => same splats)")
            print(f"     p1 diff: {(p1_0-p1_ply).round(4)}   "
                  f"p99 diff: {(p99_0-p99_ply).round(4)}")
        else:
            m, p1, p99 = stats(c, f"LOD L{lvl} (Stage A) ")
            print(f"     span={(p99-p1).round(4)}  "
                  f"vs PLY span={(p99_ply-p1_ply).round(4)}")
            print(f"     p1 - PLY p1 = {(p1-p1_ply).round(4)}  "
                  f"(seat/fit input differs by this)")

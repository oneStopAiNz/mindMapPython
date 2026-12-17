"""Benchmark the SOG LOD chunk decoder on a real bundle (phase 1 gate).

Usage (repo root):  .\\.venv\\Scripts\\python.exe scripts\\bench_sog_decode.py [BUNDLE_DIR]
BUNDLE_DIR defaults to assets/splats/scene (gitignored; not needed by the unit tests).
"""

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mindmap.assets.sog_lod import open_chunk  # noqa: E402
from mindmap.assets.sog_lod_tree import load_lod_index  # noqa: E402

bundle = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "splats" / "scene"
idx = load_lod_index(bundle / "lod-meta.json")
print(f"bundle {bundle}: levels={idx.lod_levels} counts={idx.counts}")

chunk = open_chunk(bundle / "0_0" / "meta.json")          # texture load, not timed
for deg in (3, 1):
    t0 = time.perf_counter()
    p = chunk.decode(0, chunk.n, deg)
    dt = time.perf_counter() - t0
    print(f"chunk 0_0 full ({chunk.n} splats) degree {deg}: {dt:.3f} s "
          f"= {chunk.n / dt / 1e6:.2f} M splats/s, cpu bytes {p['bytes_cpu'] / 1e6:.1f} MB")

# the same decode path over every level-0 slice of the tree (what a full load costs)
t0 = time.perf_counter()
total = 0
for leaf, ref in idx.slices(0):
    total += ref.count
    open_chunk(idx.chunk_meta(ref.chunk)).decode(ref.offset, ref.count, 3)
dt = time.perf_counter() - t0
print(f"all level-0 slices: {total} splats in {dt:.1f} s = {total / dt / 1e6:.2f} M splats/s (degree 3)")

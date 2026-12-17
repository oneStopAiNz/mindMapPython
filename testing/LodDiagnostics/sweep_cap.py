"""Sweep driver: import the heavy bundle, cap the LOD at L6, fly the camera
through the scene and log per-tick refine behaviour.

    .\\.venv\\Scripts\\python.exe -X utf8 testing\\LodDiagnostics\\sweep_cap.py [--dist N]

No GL is required: the paint pass is driven directly through
``Viewport._bundle_refine`` (pure numpy + cache bookkeeping). Reports, per tick:

* switches  - blocks whose DRAWN level changed (popping at the level layer)
* holes     - visible blocks with no placed record for the drawn level
* old-cull  - blocks the OLD robust-box visibility test would have dropped even
              though the padded cull box is still in the frustum (screen-edge
              chunk pops). This is the count the user was seeing.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def run(args):
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv[:1])
    from mindmap.app.viewport import Viewport
    from mindmap.assets.culler import aabb_visible, frustum_planes
    from mindmap.app.viewport_splat_refine import block_boxes, block_cull_boxes
    from mindmap.render.matrix import look_at, perspective

    vp = Viewport(boot_scene=False)
    vp.splat_lod_bundles = True
    vp.resize(1600, 900)
    vp.set_assets([{"file": args.file, "kind": "splat", "name": "heavy"}])
    node = vp.asset_nodes[0]

    t0 = time.time()
    while time.time() - t0 < 240:
        vp._splat_pump(ms=None)
        vp._bundle_poll()
        if node["state"] == "ready":
            break
        app.processEvents()
    st = vp._splat_bundles[args.file]
    print(f"stage A ready in {time.time()-t0:.1f}s  blocks={st.blocks.n} "
          f"level={st.level} chunks={len(st.chunks)}", flush=True)

    vp.set_splat_lod_cap(args.cap)

    proj = perspective(60.0, 16 / 9, 0.1, 4000.0)
    cx, cy, cz = (float(v) for v in node["center"])
    rng = np.random.default_rng(7)
    old_drawn = st.drawn.copy()
    worst_holes = 0
    total_switches = 0
    max_old_cull = 0
    for tick in range(args.ticks):
        # smooth arc through the scene, eye near the cloud (like a hard drag)
        ang = tick * 0.05
        d = args.dist * (1.0 + 0.25 * float(rng.uniform(-1, 1)))
        eye = np.array([cx + d * np.cos(ang), cy + 30.0 * np.sin(ang * 0.7),
                        cz + d * np.sin(ang)])
        view = look_at(eye, np.array([cx, cy, cz]))
        vp._bundle_poll()
        # headless: no GL, so mark every placed record "ready on the GPU"
        # (otherwise nothing can switch and the refine stays in prefetch)
        for key, p in st.chunks.items():
            if p["sha"] not in vp._splat_gpu.entries:
                vp._splat_gpu.entries[p["sha"]] = {
                    "bytes": 0, "last_seen": tick, "resident": True,
                    "rec": _Rec(True)}
        vp._bundle_refine(proj @ view, view, eye, 900)
        vis = st.visible
        holes = sum(1 for b in np.flatnonzero(vis)
                    if st.chunks.get((int(b), int(st.drawn[b]))) is None)
        sw = int(np.count_nonzero(st.drawn != old_drawn))
        old_drawn = st.drawn.copy()
        # what the OLD code would have culled: robust-box visibility differs
        # from padded-box visibility for blocks whose drawn content reaches in
        model = np.asarray(vp._bundle_model(node, st), "f8")
        planes = frustum_planes(proj @ view)
        rc, rh = block_boxes(st, model)
        cc, ch = block_cull_boxes(st, model)
        tight = aabb_visible(rc, rh, planes)
        padded = aabb_visible(cc, ch, planes)
        old_cull = int(np.count_nonzero(padded & ~tight))
        total_switches += sw
        worst_holes = max(worst_holes, holes)
        max_old_cull = max(max_old_cull, old_cull)
        if tick % 10 == 0 or holes or sw:
            print(f"t{tick:3d} eye=({eye[0]:6.0f},{eye[1]:5.0f},{eye[2]:6.0f}) "
                  f"vis={int(np.count_nonzero(vis)):3d} holes={holes} switches={sw} "
                  f"old-would-cull-but-padded-in={old_cull} "
                  f"refining={vp.asset_stats.get('lod_refining')} "
                  f"inflight={len(st.futures)} drawn_hist="
                  f"{vp.asset_stats.get('lod_drawn_hist')}", flush=True)
        app.processEvents()
    print(f"SUMMARY ticks={args.ticks} total_switches={total_switches} "
          f"worst_holes={worst_holes} max_old_would_cull={max_old_cull}",
          flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--file", default="assets/splats/scene/lod-meta.json")
    ap.add_argument("--cap", type=int, default=6)
    ap.add_argument("--ticks", type=int, default=120)
    ap.add_argument("--dist", type=float, default=120.0)
    return run(ap.parse_args())


class _Rec:
    def __init__(self, ready):
        self.ready = ready


if __name__ == "__main__":
    sys.exit(main())

"""Stop-and-go LOD stability bench: does the foreground keep its detail?

Loads a bundle scene on the real viewport, lets it settle at rest, then
repeats "move for --move seconds, rest for --rest seconds" and logs the DRAWN
level of the blocks that fill the centre of the view. A block that gets COARSER
while it stays in the foreground is a visible reload; the camera path is a small
orbit + pan around a recorded pose, so nothing in it justifies one.

    .venv\\Scripts\\python scripts\\bench_lod_stopgo.py [--at 36] [--cycles 4]
"""

from __future__ import annotations

import argparse
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench_lod_stopgo")
    ap.add_argument("--capture", default=str(
        ROOT / "lodRecordings" / "lodcap_20261223_225517_mindMapPython.json"))
    ap.add_argument("--scene", default=str(ROOT / "heavySplatsLOD.json"))
    ap.add_argument("--at", type=float, default=36.0, help="capture time of the pose (s)")
    ap.add_argument("--cycles", type=int, default=3)
    ap.add_argument("--move", type=float, default=2.0)
    ap.add_argument("--rest", type=float, default=2.5)
    ap.add_argument("--no-governor", action="store_true",
                    help="never lower the limit for frame time (attribution)")
    ap.add_argument("--near", type=int, default=12, help="foreground blocks watched")
    ap.add_argument("--timeout", type=float, default=240.0)
    args = ap.parse_args(argv)

    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication
    fmt = QSurfaceFormat()
    fmt.setVersion(4, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(sys.argv[:1])
    from mindmap.app.lod_recorder import LodTrack
    from mindmap.app.window import MainWindow

    if args.no_governor:
        from mindmap.app.splat_lod_control import LodController
        LodController._step = lambda *_a: None

    track = LodTrack.load(args.capture)
    size = track.meta.get("viewport") or [1536, 716]
    win = MainWindow(boot_scene=False)
    win.resize(int(size[0]), int(size[1]))
    vp = win.viewport
    vp.grab()
    if vp.ctx is None:
        print("[stopgo] no GL context")
        return 3
    win.open_scene(args.scene, staged=False)
    pose = track.camera_at(args.at * 1000.0)

    def paint(az=0.0, pan=0.0):
        vp.camera.azimuth, vp.camera.elevation, vp.camera.distance = (
            pose[0] + az, pose[1], pose[2])
        vp.camera.target[:] = [pose[3] + pan, pose[4], pose[5]]
        t0 = time.perf_counter()
        vp.grab()
        vp.ctx.finish()
        app.processEvents()
        return (time.perf_counter() - t0) * 1000.0

    def bundle():
        return next(iter(vp._splat_bundles.values()), None)

    def settled():
        s = vp.asset_stats
        return (s.get("lod_selected_splats") and not s.get("lod_refining")
                and not s.get("lod_inflight") and not s.get("lod_prefetch"))

    def state(near, tag, ms):
        st, s = bundle(), vp.asset_stats
        print(f"[stopgo] {tag:<14} ms={ms:6.1f} limit={s.get('lod_limit', 0) / 1e6:5.1f}M "
              f"selected={s.get('lod_selected_splats', 0) / 1e6:5.1f}M "
              f"slack={s.get('lod_pin_slack')} q={s.get('lod_ramp_q')} "
              f"press={s.get('atlas_pressure')} tight={s.get('atlas_tight')} "
              f"near={' '.join(str(int(v)) for v in st.drawn[near])}", flush=True)

    t0, calm = time.perf_counter(), 0
    while time.perf_counter() - t0 < args.timeout and calm < 40:
        paint()
        calm = calm + 1 if settled() else 0
    st = bundle()
    near = np.argsort(-np.where(st.visible, st.prio, -np.inf))[:args.near]
    print(f"[stopgo] settled={calm >= 40} after {time.perf_counter() - t0:.0f}s "
          f"capacity={vp._atlas.capacity / 1e6:.1f}M")
    state(near, "rest", paint())

    az = pan = 0.0
    drops = 0
    prev = st.drawn[near].copy()
    for c in range(args.cycles):
        for phase, secs in (("move", args.move), ("rest", args.rest)):
            t0, shown, costs = time.perf_counter(), -1.0, []
            while (t := time.perf_counter() - t0) < secs:
                if phase == "move":
                    az = 6.0 * math.sin(math.pi * t / secs) * (1 if c % 2 else -1)
                    pan = 0.02 * pose[2] * math.sin(math.pi * t / secs)
                costs.append(paint(az, pan))
                now = st.drawn[near].copy()
                drops += int(np.count_nonzero(now > prev))
                prev = now
                if t - shown >= 0.5:
                    shown = t
                    state(near, f"{phase}{c} +{t:.1f}s", float(np.median(costs[-9:])))
            print(f"[stopgo] {phase}{c}: {len(costs)} paints, "
                  f"p50 {np.median(costs):.1f} ms, p95 {np.percentile(costs, 95):.1f} ms")
    print(f"[stopgo] foreground coarsenings: {drops}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

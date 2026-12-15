"""Scene FPS harness for the whole viewport — windowless.

Runs the real Viewport (ground, fillers, GLB assets, topics, links, text,
splats, gizmo, SAO post chain) without ever showing a window: a QOpenGLWidget
paints through QWidget.grab() offscreen, which realizes the widget and calls
paintGL exactly as on screen. Timings are taken inside paintGL plus one
glFinish, so they are the true GPU-bound frame cost and exclude the grab's
texture readback.

Usage
    .venv\\Scripts\\python scripts\\bench_splat_fps.py [scene.json]
        [--frames 150] [--no-orbit]

Reports, for the scene as saved:
    load      paints from open_scene() to "every payload decoded + uploaded",
              plus the worst single frame in that window (the load hitch)
    static /  p50 / p95 / max frame ms and the implied fps while the camera is
    orbit     still / orbiting continuously (which re-sorts every splat)
plus the viewport's own splat accounting (sort ms, draw ms, nodes drawn).

Needs a GL-capable session; it deliberately does not use QT_QPA_PLATFORM=offscreen
(that platform has no QOpenGLWidget support).
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np                                     # noqa: E402
from PySide6.QtGui import QSurfaceFormat            # noqa: E402
from PySide6.QtWidgets import QApplication         # noqa: E402


def pct(values, q):
    v = sorted(values)
    return v[min(len(v) - 1, int(q * len(v)))] if v else 0.0


def splats_settled(vp) -> bool:
    """Every splat node decoded, its GPU record uploaded, and the cache holds it."""
    nodes = [n for n in vp.asset_nodes if n.get("kind") == "splat"]
    if not nodes or any(n["state"] != "ready" for n in nodes):
        return False
    entries = list(vp._splat_gpu.entries.values())
    return bool(entries) and all(
        e["rec"] is not None and getattr(e["rec"], "ready", True)
        for e in entries)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench_splat_fps")
    ap.add_argument("scene", nargs="?", default="splat_scene.json")
    ap.add_argument("--frames", type=int, default=150)
    ap.add_argument("--warm", type=int, default=60,
                    help="frames discarded before each measurement "
                         "(also pins the GPU boost clocks)")
    ap.add_argument("--shot", metavar="PNG", help="save the last frame")
    ap.add_argument("--no-orbit", action="store_true",
                    help="skip the still-camera measurement")
    args = ap.parse_args(argv)

    fmt = QSurfaceFormat()
    fmt.setVersion(4, 3)                     # splat compute sorter needs 4.3
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(sys.argv[:1])
    from mindmap.app.window import MainWindow

    win = MainWindow(boot_scene=False)
    win.resize(1280, 760)                    # never shown: no window appears
    vp = win.viewport
    vp.grab()                                # realize + initializeGL
    if vp.ctx is None:
        print("[fps] no GL context (headless session?)")
        return 3
    ctx = vp.ctx
    print(f"[fps] GL {ctx.info['GL_VERSION']} | {ctx.info['GL_RENDERER']}")

    costs = []
    orbit = [False]
    orig_paint = vp.paintGL

    def hook():
        if orbit[0]:
            vp.camera.azimuth += 0.006       # continuous re-sort, like a drag
        t0 = time.perf_counter()
        orig_paint()
        ctx.finish()
        costs.append((time.perf_counter() - t0) * 1000.0)

    vp.paintGL = hook

    t_open = time.perf_counter()
    win.open_scene(args.scene, staged=False)
    home_pos = np.array(vp.camera.position(), "f8")
    home_tgt = np.array(vp.camera.target, "f8")
    load_costs = []
    while time.perf_counter() - t_open < 600:
        costs.clear()
        vp.grab()
        app.processEvents()
        load_costs.extend(costs)
        if splats_settled(vp):
            break
    print(f"[fps] {len(load_costs)} paints, {time.perf_counter() - t_open:.1f}s "
          f"from open_scene to uploaded")
    if load_costs:
        print(f"[fps] LOAD   p50={pct(load_costs, .5):6.2f}ms "
              f"p95={pct(load_costs, .95):6.2f}ms worst={max(load_costs):7.1f}ms")

    def measure(label, moving):
        costs.clear()
        orbit[0] = moving
        got = 0
        deadline = time.perf_counter() + 600
        while got < args.frames and time.perf_counter() < deadline:
            vp.grab()
            app.processEvents()
            got = len(costs)
        d = costs[args.warm:]
        if not d:
            print(f"[fps] {label:<8} no frames")
            return
        print(f"[fps] {label:<8} p50={pct(d, .5):6.2f}ms p95={pct(d, .95):6.2f}ms "
              f"max={max(d):6.2f}ms -> {1000.0 / pct(d, .5):5.1f} fps "
              f"(splat sort {vp.asset_stats.get('splat_sort_ms')}ms "
              f"draw {vp.asset_stats.get('splat_draw_ms')}ms "
              f"nodes drawn {vp.asset_stats.get('splat_drawn')})")

    measure("warm-up", True)
    if not args.no_orbit:
        measure("static", False)
    measure("orbit", True)
    st = vp._splat_gpu.stats()
    print(f"[fps] splat GPU cache: {st['uploads']} uploads, "
          f"{st['evictions']} evictions, {st['resident_bytes'] / 1e6:.0f} MB")
    if args.shot:
        orbit[0] = False
        vp.camera.set_state(list(home_pos), list(home_tgt))   # the saved pose
        costs.clear()
        for _ in range(6):
            vp.grab()
            app.processEvents()
        vp.grab().save(args.shot)
        print(f"[fps] frame -> {args.shot}")
    vp.paintGL = orig_paint
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Scene FPS harness for the whole viewport — windowless.

Runs the real Viewport (ground, fillers, GLB assets, topics, links, text,
splats, gizmo, SAO post chain) without ever showing a window: a QOpenGLWidget
paints through QWidget.grab() offscreen, which realizes the widget and calls
paintGL exactly as on screen. Timings are taken inside paintGL plus one
glFinish, so they are the true GPU-bound frame cost and exclude the grab's
texture readback.

Usage
    .venv\\Scripts\\python scripts\\bench_splat_fps.py [scene.json]
        [--frames 150] [--no-orbit] [--csv series.csv]

Reports, for the scene as saved:
    load      paints from open_scene() to "every payload decoded + uploaded",
              plus the worst single frame in that window (the load hitch)
    static /  p50 / p95 / max frame ms and the implied fps while the camera is
    orbit     still / orbiting continuously (which re-sorts every splat)
plus the viewport's own splat accounting (sort ms, draw ms, nodes drawn).

--csv writes the per-frame time series (phase, frame, ms, plus the viewport's
splat/LOD counters of that paint) so "no popping" is a number, not a feeling
(plan redesignSplatRender.md P0.4).

Needs a GL-capable session; it deliberately does not use QT_QPA_PLATFORM=offscreen
(that platform has no QOpenGLWidget support).
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("MINDMAP_SPLAT_TIMER", "1")   # honest stage stats here
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np                                     # noqa: E402
from PySide6.QtGui import QSurfaceFormat            # noqa: E402
from PySide6.QtWidgets import QApplication         # noqa: E402


def pct(values, q):
    v = sorted(values)
    return v[min(len(v) - 1, int(q * len(v)))] if v else 0.0


def gpu_state():
    """(util%, sm_clock_MHz, mem_used_MiB) via nvidia-smi, or None. The plan's
    house rule: log GPU utilization with every timing claim — background wake-ups
    and base-vs-boost clocks drift same-code A/Bs by 2x, so a number without its
    GPU state is not honest."""
    import subprocess
    try:
        out = subprocess.run(
            ["nvidia-smi",
             "--query-gpu=utilization.gpu,clocks.sm,memory.used",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5).stdout.strip()
        u, c, m = out.splitlines()[0].split(",")
        return int(u.strip()), int(c.strip()), int(m.strip())
    except Exception:
        return None


def splats_settled(vp) -> bool:
    """Every splat node decoded, its GPU record uploaded, and the cache holds it.

    P1 note: in atlas draw mode bundle chunks have NO per-record entries (the
    atlas is their only copy), so the entry-list check would never settle —
    ``splat_uploads_done()`` is the real gate: per-record cache AND
    ``atlas_settled()``."""
    nodes = [n for n in vp.asset_nodes if n.get("kind") == "splat"]
    if not nodes or any(n["state"] != "ready" for n in nodes):
        return False
    return vp.splat_uploads_done()


def lod_converged(vp) -> bool:
    """Refinement quiescent: no bundle is decoding, prefetching or switching
    (the honest precondition for a steady-state frame-time claim — the load
    gate alone can pass while Stage B still churns)."""
    a = vp.asset_stats
    if not a.get("lod_selected_splats"):
        return False
    for st in vp._splat_bundles.values():
        if not st.complete() or st.futures:
            return False
    return (a.get("lod_refining", 0) == 0 and a.get("lod_inflight", 0) == 0
            and a.get("lod_prefetch", 0) == 0 and a.get("lod_switches", 0) == 0)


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
    ap.add_argument("--csv", metavar="PATH",
                    help="write the per-frame time series (phase, frame, ms, "
                         "splat/LOD counters) to this CSV")
    ap.add_argument("--converge", type=float, default=240.0,
                    help="max seconds to wait for LOD refinement to quiesce "
                         "before the conv-static phase")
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
    snaps = []                                   # asset_stats slice per frame
    orbit = [False]
    orig_paint = vp.paintGL
    # per-frame counters for --csv: the pop-relevant state of each paint
    SERIES_KEYS = ("splat_drawn", "splat_sort_ms", "splat_draw_ms",
                   "splat_min_px", "lod_selected_splats", "lod_switches",
                   "lod_fading", "lod_blending", "lod_refining",
                   "lod_inflight", "lod_prefetch", "lod_placed",
                   "atlas_sort_ms", "atlas_draw_ms", "atlas_mirror_ms",
                   "atlas_refine_ms", "atlas_pressure", "atlas_tight",
                   "atlas_skipped", "atlas_full", "atlas_ranges",
                   "atlas_sort_n", "prof_poll_ms", "prof_mirror_ms",
                   "prof_atlasdraw_ms", "atlas_ic", "atlas_mask_pop",
                   "atlas_ranges_sum", "perrec_ic", "atlas_inflight",
                   "perrec_rpx16", "atlas_rpx_near", "atlas_rpx_far",
                    "atlas_prep_base", "atlas_prep_n",
                    "splat_sort_gpu_ms", "splat_draw_gpu_ms")

    def hook():
        if orbit[0]:
            vp.camera.azimuth += 0.006       # continuous re-sort, like a drag
        t0 = time.perf_counter()
        orig_paint()
        ctx.finish()
        costs.append((time.perf_counter() - t0) * 1000.0)
        st = vp.asset_stats
        snaps.append({k: st.get(k) for k in SERIES_KEYS})

    vp.paintGL = hook

    t_open = time.perf_counter()
    win.open_scene(args.scene, staged=False)
    detail = os.environ.get("MINDMAP_SPLAT_DETAIL")
    print(f"Detail mode: {detail}")
    if detail:
        vp.set_splat_detail(detail)
        print(f"[fps] splat detail mode: {vp.splat_detail_mode}")
    if os.environ.get("MINDMAP_SPLAT_STOCH") == "1":
        vp.splat_stochastic = True
        print("[fps] stochastic renderer: ON (experimental P6)")
    home_pos = np.array(vp.camera.position(), "f8")
    home_tgt = np.array(vp.camera.target, "f8")
    load_costs = []
    load_snaps = []
    series = []          # (phase, frame, ms, counters) rows for --csv
    while time.perf_counter() - t_open < 600:
        costs.clear()
        snaps.clear()
        vp.grab()
        app.processEvents()
        load_costs.extend(costs)
        load_snaps.extend(snaps)
        if splats_settled(vp):
            break
    print(f"[fps] {len(load_costs)} paints, {time.perf_counter() - t_open:.1f}s "
          f"from open_scene to uploaded")
    if load_costs:
        print(f"[fps] LOAD   p50={pct(load_costs, .5):6.2f}ms "
              f"p95={pct(load_costs, .95):6.2f}ms worst={max(load_costs):7.1f}ms")
        series.extend(("load", i, ms, snap)
                      for i, (ms, snap) in enumerate(zip(load_costs, load_snaps)))

    def measure(label, moving):
        costs.clear()
        snaps.clear()
        orbit[0] = moving
        got = 0
        deadline = time.perf_counter() + 600
        while got < args.frames and time.perf_counter() < deadline:
            vp.grab()
            app.processEvents()
            got = len(costs)
        d = costs[args.warm:]
        series.extend((label, i, ms, snaps[i] if i < len(snaps) else {})
                      for i, ms in enumerate(costs))
        if not d:
            print(f"[fps] {label:<8} no frames")
            return
        print(f"[fps] {label:<8} p50={pct(d, .5):6.2f}ms p95={pct(d, .95):6.2f}ms "
              f"max={max(d):6.2f}ms -> {1000.0 / pct(d, .5):5.1f} fps "
              f"(splat sort {vp.asset_stats.get('splat_sort_ms')}ms "
              f"draw {vp.asset_stats.get('splat_draw_ms')}ms "
              f"gpu sort {vp.asset_stats.get('splat_sort_gpu_ms')}ms "
              f"gpu draw {vp.asset_stats.get('splat_draw_gpu_ms')}ms "
              f"nodes drawn {vp.asset_stats.get('splat_drawn')}) "
              f"gpu={gpu_state()}")

    measure("warm-up", True)
    if not args.no_orbit:
        measure("static", False)
    measure("orbit", True)
    # honest steady state: pump refinement to quiescence, then re-measure a
    # still frame with EVERY drawn record resident (perrec_ic / atlas_ic show
    # what the frame actually pushed to the GPU)
    vp.camera.set_state(list(home_pos), list(home_tgt))   # authored view again
    t_c = time.perf_counter()
    while time.perf_counter() - t_c < args.converge:
        vp.camera.azimuth += 0.0004          # tiny nudge keeps paints coming
        vp.grab()
        app.processEvents()
        if lod_converged(vp):
            break
    print(f"[fps] converge {time.perf_counter() - t_c:.1f}s "
          f"quiescent={lod_converged(vp)}")
    measure("conv-static", False)
    st = vp._splat_gpu.stats()
    print(f"[fps] splat GPU cache: {st['uploads']} uploads, "
          f"{st['evictions']} evictions, {st['resident_bytes'] / 1e6:.0f} MB")
    if args.csv:
        import csv as _csv
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = _csv.writer(fh)
            w.writerow(["phase", "frame", "warm", "ms", *SERIES_KEYS])
            for label, i, ms, snap in series:
                w.writerow([label, i, int(i < args.warm), round(ms, 3),
                            *[snap.get(k) for k in SERIES_KEYS]])
        print(f"[fps] series -> {args.csv} ({len(series)} rows)")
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

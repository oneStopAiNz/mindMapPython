"""Flight-path replay bench: plays a recorded LOD capture against the real
viewport and measures per-frame cost + LOD telemetry.

The OSD capture (lodRecordings/*.json) stores the camera pose and the full
telemetry snapshot every paint. This harness drives the SAME camera path
through a windowless Viewport exactly like `.` playback does
(app/viewport_lod_osd._lod_play_tick), timing every paint the way
bench_splat_fps.py does (paintGL + glFinish, grab readback excluded), and
samples the SAME snap_from_viewport telemetry the OSD showed live — so a
baseline run should reproduce the capture's numbers, and every change can be
A/B'd against the identical flight.

Usage
    .venv\\Scripts\\python scripts\\bench_lod_flight.py [--capture F] [--scene F]
        [--limit SECONDS] [--speed X] [--detail MODE] [--budget N] [--cap L]
        [--label NAME] [--out PREFIX] [--json-report]

A/B knobs (before any mindmap import):
    --budget N      writes a temp config/mindmap.json clone with
                    splat.lod_budget = N (MINDMAP_CONFIG)
    --detail MODE   View > Splat detail mode after scene open (full, balanced,
                    fast, adaptive60, adaptive120)
    --cap L         View > Max Splat LOD (finest level), same session

Outputs: a printed phase summary (load fps, flight p50/p95/max ms) plus
PREFIX_series.csv (per-frame ms + telemetry) and PREFIX_snap.csv (OSD-number
samples) when --out is given.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("MINDMAP_SPLAT_TIMER", "1")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def _write_cfg(budget: int, cpu_gb: float | None) -> Path:
    """Clone config/mindmap.json with an overridden splat.lod_budget (and
    optionally splat.lod_cpu_cache_gb) into tmp/, point MINDMAP_CONFIG at it."""
    base = json.loads((ROOT / "config" / "mindmap.json").read_text(encoding="utf-8")) \
        if (ROOT / "config" / "mindmap.json").exists() else {}
    splat = dict(base.get("splat", {}))
    splat["lod_budget"] = int(budget)
    if cpu_gb:
        splat["lod_cpu_cache_gb"] = float(cpu_gb)
    base["splat"] = splat
    out = ROOT / "tmp" / f"bench_cfg_{budget}.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(base, indent=1), encoding="utf-8")
    os.environ["MINDMAP_CONFIG"] = str(out)
    return out


def pct(values, q):
    v = sorted(values)
    return v[min(len(v) - 1, int(q * len(v)))] if v else 0.0


def gpu_state():
    import subprocess
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=utilization.gpu,clocks.sm,memory.used",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5).stdout.strip()
        return out
    except Exception:
        return "n/a"


SERIES_KEYS = ("frame", "atlas_sort_ms", "atlas_draw_ms", "atlas_mirror_ms",
               "atlas_refine_ms", "atlas_pressure", "atlas_tight",
               "atlas_skipped", "atlas_full", "atlas_used", "atlas_ic",
               "atlas_ranges", "atlas_live_bytes", "atlas_m",
               "splat_drawn", "splat_sort_ms", "splat_draw_ms",
               "splat_sort_gpu_ms", "splat_draw_gpu_ms", "splat_min_px",
               "splat_budget_scale", "lod_selected_splats", "lod_switches",
               "lod_switch_total", "lod_fading", "lod_blending",
               "lod_refining", "lod_inflight", "lod_prefetch", "lod_placed",
               "lod_failed", "lod_visible_blocks", "lod_ramp_q",
               "lod_gpu_pruned", "lod_order_ambiguous", "prof_poll_ms",
               "prof_mirror_ms", "prof_atlasdraw_ms")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench_lod_flight")
    ap.add_argument("--capture", default=str(ROOT / "lodRecordings" /
                        "lodcap_20261223_225517_mindMapPython.json"))
    ap.add_argument("--scene", default=str(ROOT / "heavySplatsLOD.json"))
    ap.add_argument("--limit", type=float, default=0.0,
                    help="stop after this many playback seconds (0 = full)")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--detail", default="")
    ap.add_argument("--budget", type=int, default=0)
    ap.add_argument("--cpu-gb", type=float, default=0.0)
    ap.add_argument("--cap", type=int, default=-1, help="-1 = leave as-is")
    ap.add_argument("--no-sao", action="store_true",
                    help="turn off the SAO shadow/composite chain (attribution)")
    ap.add_argument("--no-ground", action="store_true",
                    help="skip the ground+filler passes (attribution)")
    ap.add_argument("--label", default="run")
    ap.add_argument("--out", default="", help="csv prefix (writes PREFIX_series.csv)")
    ap.add_argument("--load-timeout", type=float, default=300.0)
    args = ap.parse_args(argv)

    if args.budget or args.cpu_gb:
        cfg = _write_cfg(args.budget or 16_000_000, args.cpu_gb or None)
        print(f"[flight] config -> {cfg}")

    import numpy as np
    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication

    fmt = QSurfaceFormat()
    fmt.setVersion(4, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(sys.argv[:1])
    from mindmap.app.window import MainWindow
    from mindmap.app.lod_recorder import LodTrack
    from mindmap.app.lod_osd_text import snap_from_viewport, flags_for_snap

    track = LodTrack.load(args.capture)
    vpm = track.meta.get("viewport") or [1536, 716, 1.25]
    win = MainWindow(boot_scene=False)
    win.resize(int(vpm[0]), int(vpm[1]))
    vp = win.viewport
    vp.grab()
    if vp.ctx is None:
        print("[flight] no GL context")
        return 3
    ctx = vp.ctx
    print(f"[flight] GL {ctx.info['GL_VERSION']} | {ctx.info['GL_RENDERER']}")

    costs, snaps = [], []
    orig_paint = vp.paintGL

    def hook():
        t0 = time.perf_counter()
        orig_paint()
        ctx.finish()
        costs.append((time.perf_counter() - t0) * 1000.0)

    vp.paintGL = hook

    t_open = time.perf_counter()
    win.open_scene(args.scene, staged=False)
    if args.detail:
        vp.set_splat_detail(args.detail)
    if args.cap >= 0:
        vp.set_splat_lod_cap(args.cap)
    if args.no_sao:
        vp.sao_enabled = False
    if args.no_ground:
        _g, _f = vp._paint_ground, vp._paint_fillers
        vp._paint_ground = lambda *a, **k: None
        vp._paint_fillers = lambda *a, **k: None
    print(f"[flight] scene opened, detail={vp.splat_detail_mode} "
          f"budget={getattr(vp, 'splat_lod_budget', 0):,}")

    # ---- load phase: settle Stage A / uploads
    while time.perf_counter() - t_open < args.load_timeout:
        costs.clear()
        vp.grab()
        app.processEvents()
        st = vp.asset_stats
        if st.get("lod_selected_splats") and not vp.bundles_busy() \
                and vp.splat_uploads_done():
            break
    load_ms = (time.perf_counter() - t_open)
    print(f"[flight] load {load_ms:.1f}s, paints={len(costs)} "
          f"worst={max(costs) if costs else 0:.0f}ms")

    # ---- flight phase: exact recorded camera path
    series, snap_rows = [], []
    t_end = track.duration_ms()
    if args.limit:
        t_end = min(t_end, args.limit * 1000.0)
    play_t = 0.0
    clock = time.perf_counter()
    last_snap = 0.0
    i0 = len(snap_rows)
    while play_t < t_end:
        costs.clear()
        p = track.camera_at(play_t)
        vp.camera.azimuth, vp.camera.elevation, vp.camera.distance = p[0], p[1], p[2]
        vp.camera.target[:] = [p[3], p[4], p[5]]
        vp.grab()
        app.processEvents()
        now = time.perf_counter()
        play_t += (now - clock) * 1000.0 * args.speed
        clock = now
        for ms in costs:
            series.append((play_t, ms))
        if now - last_snap >= 0.1:            # 10 Hz telemetry, like the OSD
            last_snap = now
            snap = snap_from_viewport(vp)
            b = (snap["bundles"] or [{}])[0]
            flags = " ".join(n for n, _t in flags_for_snap(snap))
            a = snap.get("atlas") or {}
            snap_rows.append({
                "t": round(play_t), "frame": snap["frame"],
                "drawn_s": b.get("drawn_s"), "want_s": b.get("want_s"),
                "stuck": b.get("stuck"), "prefetch": b.get("prefetch"),
                "inflight": b.get("inflight"), "placed": b.get("placed"),
                "blend": b.get("blend"), "fade": b.get("fade"),
                "q": round(float(b.get("q") or 0.0), 3),
                "want_hist": " ".join(str(int(v)) for v in (b.get("want_hist") or [])),
                "drawn_hist": " ".join(str(int(v)) for v in (b.get("drawn_hist") or [])),
                "vis": b.get("vis"), "over": int(bool(b.get("over"))),
                "cpu": b.get("cpu"),
                "atlas_used": a.get("atlas_used"), "tight": a.get("atlas_tight"),
                "gov": snap["gov"], "flags": flags,
                **{k: vp.asset_stats.get(k) for k in SERIES_KEYS}})
    vp.paintGL = orig_paint

    # ---- report
    dms = [ms for _t, ms in series]
    p50 = pct(dms, .5)
    print(f"[flight] {args.label}: {len(dms)} paints over "
          f"{play_t / 1000.0:.0f}s playback")
    print(f"[flight] frame ms p50={p50:.1f} p95={pct(dms, .95):.1f} "
          f"max={max(dms) if dms else 0:.1f} -> {1000.0 / p50 if p50 else 0:.1f} fps")
    if snap_rows:
        imp = ("t", "drawn_s", "want_s", "stuck", "prefetch", "inflight",
               "placed", "blend", "fade", "q", "atlas_used", "tight", "gov",
               "splat_sort_gpu_ms", "splat_draw_gpu_ms", "atlas_sort_ms",
               "atlas_draw_ms", "atlas_mirror_ms", "atlas_refine_ms", "flags")
        print("[flight] " + "  ".join(
            f"{k}={np.median([r.get(k) or 0 for r in snap_rows]):.1f}"
            for k in imp if k not in ("t", "flags")))
    if args.out:
        import csv as _csv
        with open(args.out + "_series.csv", "w", newline="", encoding="utf-8") as fh:
            w = _csv.writer(fh)
            w.writerow(["t_ms", "frame_ms"])
            w.writerows([[round(a), round(b, 3)] for a, b in series])
        keys = ["t", "frame", *SERIES_KEYS]
        with open(args.out + "_snap.csv", "w", newline="", encoding="utf-8") as fh:
            w = _csv.DictWriter(fh, fieldnames=list(snap_rows[0].keys())
                                if snap_rows else keys, extrasaction="ignore")
            w.writeheader()
            w.writerows(snap_rows)
        print(f"[flight] csv -> {args.out}_series.csv / {args.out}_snap.csv "
              f"({len(series)} frames, {len(snap_rows)} snaps)")
    print(f"[flight] gpu={gpu_state()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

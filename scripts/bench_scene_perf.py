"""Scene performance benchmark: save perf.json + load + real-time FPS.

What it measures (live GUI — needs a GL-capable session; refuses offscreen):

  1. BUILD   every *.glb in --assets is replicated --per-glb (default 500)
             times on a ground grid (4 files x 500 = 2000 asset nodes), then
             streamed through the paint-time pump: build_ready_ms = wall time
             until every node left "pending", plus fps_streaming while it ran.
  2. SAVE    --cycles timed passes of viewport.save_state() -> JSON ->
             perf.json (encode / serialise / write split out).
  3. LOAD    --cycles timed passes of read + json parse + load_state(), plus
             restream_ms until the asset pump re-resolves every node; the
             last cycle is COLD (payload caches purged) unless --cold none.
  4. FPS     --frames real paint-to-paint timestamps collected by hooking
             viewport.paintGL: steady-state fps/p50/p95/max after warm-up,
             plus the in-paint frame_ms_avg + GPU cache counters from on_perf.
             The camera is framed against the grid edge first (the spec far
             plane is 1000 units), so all phases run on visible geometry.

Results are written tidy-style to --out perf.csv (group,metric,cycle,value,
unit,notes) and summarised on stdout.

Usage
    python scripts/bench_scene_perf.py [--assets assets] [--per-glb 500]
        [--cycles 3] [--frames 240] [--cold last|none] [--out perf.csv]
        [--scene-out perf.json]

Notes
    * "500 times" is read as 500 INSTANCES PER GLB file. For 500 instances
      in TOTAL across the folder, pass --per-glb <ceil(500/files)>.
    * A cold cycle leaks its previous VRAM records by design (purging them
      safely needs a current GL context; the process exits after the bench).
"""

from __future__ import annotations

import argparse
import csv
import json
import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


# --------------------------------------------------------------------- helpers
def now_ms(t0: float) -> float:
    return (time.perf_counter() - t0) * 1000.0


def pump_events(app, pred, timeout_s: float) -> bool:
    """Spin the Qt event loop until pred() is true or timeout. Timers and
    paints keep running, which is exactly what the asset pump / frame loop
    need. True if the predicate won."""
    t0 = time.perf_counter()
    while not pred():
        if time.perf_counter() - t0 > timeout_s:
            return False
        app.processEvents()
        time.sleep(0.005)
    app.processEvents()
    return True


class FrameSampler:
    """Real paint-to-paint clock: instance-wraps Viewport.paintGL and records
    perf_counter stamps while enabled."""

    def __init__(self, vp):
        self._orig = vp.paintGL
        self.stamps: list[float] = []
        self.enabled = False
        vp.paintGL = self._hook

    def _hook(self):
        if self.enabled:
            self.stamps.append(time.perf_counter())
        self._orig()

    def start(self):
        self.stamps = []
        self.enabled = True

    def stop(self):
        self.enabled = False
        return self.stamps

    def restore(self):
        self.enabled = False

    @staticmethod
    def frame_ms(stamps) -> list[float]:
        return [(b - a) * 1000.0 for a, b in zip(stamps, stamps[1:])]

    @staticmethod
    def summary(stamps, warmup=0):
        deltas = sorted(FrameSampler.frame_ms(stamps)[warmup:])
        if not deltas:
            return {"frames": len(stamps), "fps_avg": 0.0, "frame_ms_p50": 0.0,
                    "frame_ms_p95": 0.0, "frame_ms_max": 0.0}
        mean = sum(deltas) / len(deltas)
        def pct(q):
            return deltas[min(len(deltas) - 1, int(q * len(deltas)))]
        return {"frames": len(deltas) + 1, "fps_avg": round(1000.0 / mean, 2),
                "frame_ms_p50": round(pct(0.50), 2),
                "frame_ms_p95": round(pct(0.95), 2),
                "frame_ms_max": round(deltas[-1], 2)}


def build_entries(files, per_glb, per_row=25, spacing=320.0):
    """per_glb instances of every file on one ground grid (y=0; the loader
    seats each node on its bbox floor). Files are INTERLEAVED cell-by-cell so
    the rows nearest the camera — the only ones inside the 1000-unit far
    plane — draw every model, not just the first."""
    total = per_glb * len(files)
    entries = []
    for i in range(total):
        r, c = divmod(i, per_row)
        f = files[i % len(files)]
        entries.append({
            "file": str(f).replace("\\", "/"),
            "name": Path(f).stem,
            "transform": {"position": [(c - (per_row - 1) / 2.0) * spacing,
                                       0.0, r * spacing],
                          "rotation": [0.0, 0.0, 0.0], "scale": 100.0},
            "visible": True, "cullable": True,
        })
    return entries


def purge_payloads(vp):
    """Cold-cache: forget parsed files/payloads and GPU records so the next
    load re-parses and re-uploads from disk (see module notes on the leak)."""
    vp._asset_files.clear()
    vp._asset_payloads.clear()
    vp._asset_gpu.entries.clear()


def all_assets_resolved(vp) -> bool:
    return (not vp._asset_queue and
            all(n["state"] != "pending" for n in vp.asset_nodes))


# ---------------------------------------------------------------------- bench
def run(args) -> int:
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication

    fmt = QSurfaceFormat()
    fmt.setVersion(3, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication(sys.argv[:1])
    if QGuiApplication.platformName() == "offscreen":
        print("[bench] offscreen platform has no QOpenGLWidget support — "
              "real-time FPS needs a GL-capable session. Aborting.")
        return 3

    rows: list[tuple] = []

    def emit(group, metric, value, unit="", cycle="", notes=""):
        rows.append((group, metric, cycle, value, unit, notes))
        print(f"[bench] {group:<6} {metric:<22} {str(value):>12} {unit:<8} {notes}")

    files = sorted(Path(args.assets).glob("*.glb"))
    if not files:
        print(f"[bench] no *.glb under {args.assets}")
        return 2

    from mindmap.app.window import MainWindow
    win = MainWindow()                       # default boot map + skyline stay in
    win.resize(1280, 760)
    win.show()
    vp = win.viewport
    sampler = FrameSampler(vp)
    if not pump_events(app, lambda: vp.ctx is not None, 30):
        print("[bench] viewport never got a GL context")
        sampler.restore()
        return 3
    time.sleep(0.3)                          # let the first real frames land
    app.processEvents()

    py = platform.python_version()
    emit("meta", "timestamp", time.strftime("%Y-%m-%dT%H:%M:%S%z"))
    emit("meta", "python", py)
    import PySide6
    emit("meta", "qt", PySide6.__version__, notes=QGuiApplication.platformName())
    try:
        emit("meta", "renderer", vp.ctx.info["GL_RENDERER"], notes="moderngl")
    except Exception:
        emit("meta", "renderer", "unknown")
    emit("meta", "assets_dir", str(Path(args.assets).resolve()))
    emit("meta", "glb_files", len(files), "count")
    emit("meta", "per_glb", args.per_glb, "instances")
    emit("meta", "asset_nodes", args.per_glb * len(files), "nodes")
    emit("meta", "cycles", args.cycles)
    emit("meta", "fps_frames", args.frames)

    # ---- 1. BUILD: replicate + stream -------------------------------------------------
    entries = build_entries(files, args.per_glb)
    t0 = time.perf_counter()
    sampler.start()
    n_nodes = vp.set_assets(entries)
    tq = round(now_ms(t0), 1)
    ok = pump_events(app, lambda: all_assets_resolved(vp), args.stream_timeout)
    emit("build", "set_assets_ms", tq, "ms",
         notes=f"{n_nodes} manifest entries queued")
    emit("build", "build_ready_ms", round(now_ms(t0), 1), "ms",
         notes="stream complete" if ok else f"TIMEOUT after {args.stream_timeout}s")
    stats = sampler.summary(sampler.stop(), warmup=min(10, len(sampler.stamps) // 4))
    emit("build", "fps_streaming", stats["fps_avg"], "fps",
         notes=f"{stats['frames']} frames during stream, p95 {stats['frame_ms_p95']}ms")
    quarantined = len(vp.asset_stats["quarantined"])
    emit("build", "quarantined", quarantined, "count")
    if quarantined:
        print("[bench] quarantine:", vp.asset_stats["quarantined"][-3:])

    # Frame the grid edge-on so SAVE / LOAD / FPS all run against VISIBLE
    # geometry: the spec's far plane is 1000 units, and the nearest rows of
    # the interleaved grid carry instances of every model. The pose rides
    # into perf.json, so the load cycles and the FPS run share one view.
    if args.cam_view == "grid":
        vp.camera.set_state([0.0, 520.0, -560.0], [0.0, 40.0, 260.0])
        vp.update()
        app.processEvents()
        emit("build", "cam_framing", "grid-edge",
             notes="saved pose -> reused by load cycles + FPS run")

    # ---- 2. SAVE: perf.json, N cycles -------------------------------------------------
    out_scene = Path(args.scene_out)
    saved_bytes = 0
    for c in range(1, args.cycles + 1):
        t0 = time.perf_counter()
        state = vp.save_state()
        t1 = time.perf_counter()
        text = json.dumps(state, indent=4)
        t2 = time.perf_counter()
        out_scene.write_text(text, encoding="utf-8")
        t3 = time.perf_counter()
        saved_bytes = len(text.encode("utf-8"))
        emit("save", "encode_ms", round((t1 - t0) * 1000, 1), "ms", cycle=c)
        emit("save", "json_ms", round((t2 - t1) * 1000, 1), "ms", cycle=c)
        emit("save", "write_ms", round((t3 - t2) * 1000, 1), "ms", cycle=c)
        emit("save", "save_total_ms", round(now_ms(t0), 1), "ms", cycle=c,
             notes=f"{saved_bytes / 1e6:.2f} MB")

    # ---- 3. LOAD: read perf.json back, N cycles (last one cold) -----------------------
    for c in range(1, args.cycles + 1):
        cold = args.cold == "last" and c == args.cycles
        if cold:
            purge_payloads(vp)
        t0 = time.perf_counter()
        raw = out_scene.read_text(encoding="utf-8")
        t1 = time.perf_counter()
        doc = json.loads(raw)
        t2 = time.perf_counter()
        n_topics = vp.load_state(doc)
        t3 = time.perf_counter()
        sampler.start()
        ok = pump_events(app, lambda: all_assets_resolved(vp), args.stream_timeout)
        emit("load", "read_ms", round((t1 - t0) * 1000, 1), "ms", cycle=c,
             notes="COLD caches purged" if cold else "warm caches")
        emit("load", "json_ms", round((t2 - t1) * 1000, 1), "ms", cycle=c)
        emit("load", "apply_ms", round((t3 - t2) * 1000, 1), "ms", cycle=c,
             notes=f"{n_topics} topics re-armed")
        emit("load", "restream_ms", round(now_ms(t3), 1), "ms", cycle=c,
             notes="all asset nodes resolved" if ok else "TIMEOUT")

    # ---- 4. FPS: real paint-to-paint frames at the default camera ----------------------
    perf_stats: dict = {}

    def on_perf(stats):
        perf_stats.update(stats)

    vp.on_perf = on_perf
    sampler.start()
    vp.perf_frames = args.frames             # forces continuous repaints
    deadline = args.frames * 0.5 + 120.0
    pump_events(app, lambda: bool(perf_stats), deadline)
    stamps = sampler.stop()
    st = sampler.summary(stamps, warmup=min(30, max(1, len(stamps) // 4)))
    emit("fps", "fps_avg", st["fps_avg"], "fps",
         notes=f"{st['frames']} frames, first 25% warm-up excluded")
    emit("fps", "frame_ms_p50", st["frame_ms_p50"], "ms")
    emit("fps", "frame_ms_p95", st["frame_ms_p95"], "ms")
    emit("fps", "frame_ms_max", st["frame_ms_max"], "ms")
    emit("fps", "frame_ms_avg_paint", perf_stats.get("frame_ms_avg", 0), "ms",
         notes="in-paint cost only (on_perf)")
    for k in ("drawn_parts", "culled_nodes", "pending", "loaded"):
        if k in perf_stats:
            emit("fps", f"scene_{k}", perf_stats[k], "count")
    if "quarantined" in perf_stats:
        emit("fps", "scene_quarantined", len(perf_stats["quarantined"]), "count")
    cache = perf_stats.get("cache") or {}
    for k in ("resident_bytes", "keys", "uploads", "evictions"):
        if k in cache:
            emit("fps", f"gpu_{k}", cache[k])

    sampler.restore()

    # ---- 5. CSV -------------------------------------------------------------------------
    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["group", "metric", "cycle", "value", "unit", "notes"])
        w.writerows(rows)
    print(f"[bench] results -> {out_csv}   scene -> {out_scene}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="bench_scene_perf")
    ap.add_argument("--assets", default="assets", help="folder of *.glb to replicate")
    ap.add_argument("--per-glb", type=int, default=500,
                    help="instances of each GLB file (500 x files = scene nodes)")
    ap.add_argument("--cycles", type=int, default=3, help="timed save+load passes")
    ap.add_argument("--frames", type=int, default=240, help="FPS sample frames")
    ap.add_argument("--cold", choices=("last", "none"), default="last",
                    help="purge parse/GPU caches before the final load cycle")
    ap.add_argument("--cam-view", choices=("grid", "home"), default="grid",
                    help="frame the asset grid before save (default) or keep the boot camera")
    ap.add_argument("--stream-timeout", type=float, default=600.0,
                    help="max seconds to wait for asset streaming per phase")
    ap.add_argument("--scene-out", default="perf.json")
    ap.add_argument("--out", default="perf.csv")
    args = ap.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())

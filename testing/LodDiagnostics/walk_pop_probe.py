"""Walk-mode pop probe: reproduce "chunks disappear and reappear at the L6 cap
while standing still and looking around", with per-block truth and pixel A/B.

Loads heavySplatsLOD.json in the real window, caps the LOD, parks the eye
inside the cloud (walk mode), then runs three phases:

    holdA  settle on N absolute yaw marks, grab a PNG at each (baseline view)
    spin   continuous yaw sweep for --spin frames, sampling per paint:
             holes = visible && (drawn record missing | not resident | not ready)
             switches = blocks whose drawn level changed since last paint
    holdB  settle on the SAME yaw marks again, grab PNGs

holdA vs holdB at IDENTICAL cameras isolates state-dependent popping (a chunk
gone or changed after a lap = a real bug, not parallax). --mode tilt keeps the
original oscillating-pitch protocol.

    .\\.venv\\Scripts\\python.exe -X utf8 testing\\LodDiagnostics\\walk_pop_probe.py ^
        --cap 6 --mode spin --yawpx 10 --marks 8 --spin 500

"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

TWO_PI = 2.0 * math.pi


def run(args):
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication

    fmt = QSurfaceFormat()
    fmt.setVersion(4, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication.instance() or QApplication(sys.argv[:1])

    from mindmap.app.window import MainWindow
    win = MainWindow(boot_scene=False)
    win.resize(1400, 800)
    win.show()
    vp = win.viewport

    scene = json.loads(Path(args.scene).read_text(encoding="utf-8"))
    marks = [k * TWO_PI / args.marks for k in range(args.marks)]
    S = {"t0": time.perf_counter(), "phase": "load", "rows": [], "done": False,
         "prev_drawn": None, "n": 0, "mark": 0, "side": "A", "waiting": False}
    bundle_file = next(a["file"] for a in scene.get("assets", [])
                       if a["file"].endswith("lod-meta.json"))

    def sample():
        st = vp._splat_bundles.get(bundle_file)
        if st is None or not st.complete() or st.visible is None:
            return None
        vb = np.flatnonzero(st.visible)
        miss_cpu, uploading, not_res, holes = 0, 0, 0, 0
        for b in vb:
            p = st.chunks.get((int(b), int(st.drawn[b])))
            if p is None:
                miss_cpu += 1
                holes += 1
                continue
            # P1: one residency gate for both paths (atlas draw mode has no
            # per-record entries; the viewport routes chunk_ready itself)
            if not vp.chunk_ready(p["sha"]):
                if vp._splat_gpu.entries.get(p["sha"]) is None:
                    not_res += 1
                else:
                    uploading += 1
                holes += 1
        sw = 0
        if S["prev_drawn"] is not None:
            sw = int(np.count_nonzero(st.drawn != S["prev_drawn"]))
        S["prev_drawn"] = st.drawn.copy()
        a = vp.asset_stats
        return {"ticks": S["n"], "yaw": round(float(vp.walk.yaw % TWO_PI), 4),
                "elev": round(float(vp.camera.elevation), 3),
                "vis": int(len(vb)), "holes": holes, "miss_cpu": miss_cpu,
                "not_resident": not_res, "uploading": uploading,
                "switches": sw, "splat_drawn": a.get("splat_drawn"),
                "refining": a.get("lod_refining"),
                "fading": a.get("lod_fading"),
                "atlas_fade": a.get("atlas_fade_ranges"),
                "atlas_live": a.get("atlas_live"),
                "atlas_holes": a.get("atlas_holes"),
                "atlas_hole_n": a.get("atlas_hole_n"),
                "ambiguous": a.get("lod_order_ambiguous"),
                "pruned": a.get("lod_gpu_pruned", 0),
                "cache": vp._splat_gpu.stats()}

    def set_mark(k):
        vp.walk.yaw = marks[k]
        vp.walk.elev = 0.0
        vp.walk._write_camera()

    def grab_done(_path, _ok):
        S["waiting"] = False

    def tick():
        if S["done"]:
            return
        now = time.perf_counter()
        if now - S["t0"] > args.timeout:
            print("[probe] TIMEOUT in phase", S["phase"], flush=True)
            finish(3)
            return

        if S["phase"] == "load":
            vp.load_state(scene)
            S["phase"] = "stage_a"
            return
        if S["phase"] == "stage_a":
            st = vp._splat_bundles.get(bundle_file)
            if st is not None and st.complete() and vp.asset_nodes:
                node = next(n for n in vp.asset_nodes
                            if n.get("file") == bundle_file)
                vp.set_splat_lod_cap(args.cap)
                cx, cy, cz = (float(v) for v in node["center"])
                vp.walk.enter()
                vp.walk.eye = [cx, cy, cz]
                vp.walk.yaw = 0.0
                vp.walk.elev = 0.0
                vp.walk._write_camera()
                S["phase"] = "warm" if args.mode == "spin" else "tilt"
                S["t1"] = now
                S["n"] = 0
                print(f"[probe] stage A done, cap={args.cap}, eye inside cloud "
                      f"({cx:.0f},{cy:.0f},{cz:.0f}) mode={args.mode}", flush=True)
            return

        if S["phase"] == "tilt":
            if now - S["t1"] > args.warm:
                r = sample()
                if r and S["n"] == 0:
                    print("[probe] baseline:", json.dumps(r, default=str), flush=True)
                S["n"] += 1
                if S["n"] > args.ticks:
                    finish(0)
                    return
            dir_p = 1 if (S["n"] // max(1, args.flip)) % 2 == 0 else -1
            dir_y = 1 if args.yflip <= 0 or (S["n"] // args.yflip) % 2 == 0 else -1
            vp.walk.look_pixels(args.yawpx * dir_y, args.tilt * dir_p)
            r = sample()
            if r and now - S["t1"] > args.warm:
                S["rows"].append(r)
                if r["holes"] or r["switches"]:
                    print("[probe] event-frame:", json.dumps(r, default=str),
                          flush=True)
            return

        # ---------------- spin mode: holdA -> spin -> holdB
        if S["phase"] == "warm":
            if now - S["t1"] > args.warm:
                S["phase"] = "holdA"
                S["mark"] = 0
                print("[probe] warm done -> holdA baseline marks", flush=True)
            return
        if S["phase"] in ("holdA", "holdB"):
            side = S["phase"][-1]
            if S["waiting"]:
                return
            if S.get("mk_set") != (side, S["mark"]):
                S["mk_set"] = (side, S["mark"])
                set_mark(S["mark"])
                S["mk_t"] = now
                return
            if now - S["mk_t"] < args.settle:
                return
            r = sample()
            if r and (r["holes"] or r["switches"]):
                print(f"[probe] hold{side} unstable at mark {S['mark']}:",
                      json.dumps(r, default=str), flush=True)
            vp.grab_next(str(out_dir / f"hold{side}_{S['mark']:02d}.png"), grab_done)
            S["waiting"] = True
            S["mark"] += 1
            if S["mark"] >= len(marks):
                if side == "A":
                    S["phase"] = "spin"
                    S["n"] = 0
                    print("[probe] holdA grabbed -> continuous yaw spin", flush=True)
                else:
                    S["phase"] = "finish"   # after the last grab callback lands
                return
            return
        if S["phase"] == "finish":
            if not S["waiting"]:
                finish(0)
            return
        if S["phase"] == "spin":
            vp.walk.look_pixels(args.yawpx, 0.0)   # one-way look-around
            S["n"] += 1
            r = sample()
            if r:
                S["rows"].append(r)
                if r["holes"] or r["switches"]:
                    print("[probe] spin event:", json.dumps(r, default=str), flush=True)
            if S["n"] >= args.spin:
                S["phase"] = "holdB"
                S["mark"] = 0
                S["mk_set"] = None
                wh = [x for x in S["rows"] if x["holes"]]
                print(f"[probe] spin done ({len(S['rows'])} frames, "
                      f"{len(wh)} with holes) -> holdB", flush=True)
            return

    def finish(code):
        S["done"] = True
        wh = [x for x in S["rows"] if x["holes"]]
        sw = sum(x["switches"] for x in S["rows"])
        print(f"[probe] SUMMARY event: frames={len(S['rows'])} hole_frames={len(wh)} "
              f"max_holes={max((x['holes'] for x in S['rows']), default=0)} "
              f"switch_frames={sum(1 for x in S['rows'] if x['switches'])} "
              f"total_switches={sw}", flush=True)
        try:
            (out_dir / "rows.json").write_text(json.dumps(S["rows"], default=str),
                                               encoding="utf-8")
        except Exception as ex:                       # noqa: BLE001
            print("[probe] rows dump failed:", ex, flush=True)
        app.exit(code)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    timer = QTimer()
    timer.timeout.connect(tick)
    timer.start(16)
    return app.exec()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--scene", default=str(ROOT / "heavySplatsLOD.json"))
    ap.add_argument("--cap", default="6")
    ap.add_argument("--mode", choices=("spin", "tilt"), default="spin")
    ap.add_argument("--marks", type=int, default=8, help="yaw holds per side")
    ap.add_argument("--settle", type=float, default=0.6, help="s to hold a mark")
    ap.add_argument("--spin", type=int, default=500, help="spin frames (>=1 lap)")
    ap.add_argument("--yawpx", type=float, default=10.0, help="px of yaw per frame")
    ap.add_argument("--tilt", type=float, default=6.0, help="tilt mode: px per frame")
    ap.add_argument("--flip", type=int, default=40, help="tilt mode: flip frames")
    ap.add_argument("--yflip", type=int, default=0, help="tilt mode: yaw flip (0=none)")
    ap.add_argument("--ticks", type=int, default=300, help="tilt mode: frames")
    ap.add_argument("--warm", type=float, default=3.0, help="s to settle after cap")
    ap.add_argument("--out", default=str(ROOT / "testing" / "LodDiagnostics" /
                                         "walk_pop"))
    ap.add_argument("--timeout", type=float, default=420.0)
    a = ap.parse_args()
    return run(a)


if __name__ == "__main__":
    sys.exit(main())

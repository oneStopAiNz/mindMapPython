"""LOD diagnostic driver: import one splat asset (full .ply or lod-meta.json),
rotate upright, sit the camera in the middle of the asset, wait until every
GPU record is uploaded AND the bundle refinement has settled, then save the
scene json + grab the viewport frame.

Run from the repo root, one asset per process (clean viewport/GL caches):

    .\\.venv\\Scripts\\python.exe testing\\LodDiagnostics\\lod_diag.py ^
        --file assets/splats/piazzo.ply ^
        --scene-out testing/LodDiagnostics/full.json ^
        --png-out testing/LodDiagnostics/full.png

The script exits 0 once the PNG is on disk; it writes a sidecar
``<stem>_diag.json`` with the placement numbers and the live LOD stats
(level histograms, ramp q, refining/fading/blending counts) for each settle
check, which is what you want when comparing full vs lod behaviour.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def _qapp():
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication

    fmt = QSurfaceFormat()
    fmt.setVersion(4, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    app = QApplication.instance() or QApplication(sys.argv[:1])
    return app, QTimer


def _snap(vp, node, st):
    """Placement + LOD snapshot for the diag sidecar / console."""
    a = vp.asset_stats
    out = {
        "file": node["file"],
        "state": node["state"],
        "transform": {k: list(map(float, v)) for k, v in node["transform"].items()},
        "auto_fitted": bool(node.get("auto_fitted")),
        "seat": vp._asset_seat(node),
        "center": node.get("center"),
        "half": node.get("half"),
        "pending": vp.asset_report()["pending"],
        "uploads_done": vp.splat_uploads_done(),
        "quarantined": list(a.get("quarantined", []))[:6],
        "splat_drawn": a.get("splat_drawn"),
        "splat_upload": a.get("splat_upload"),
    }
    if st is not None:
        out["bundle"] = {
            "complete": st.complete(),
            "blocks": st.blocks.n,
            "coarse_level": st.level,
            "counts": list(st.counts),
            "stage_a_splats": int(st.summary["n"]) if st.summary else None,
            "inflight": len(st.futures),
            "placed": len(st.chunks),
            "failed": sorted(st.failed),
            "lod_selected_splats": a.get("lod_selected_splats"),
            "lod_ramp_q": a.get("lod_ramp_q"),
            "lod_visible_blocks": a.get("lod_visible_blocks"),
            "lod_refining": a.get("lod_refining"),
            "lod_fading": a.get("lod_fading"),
            # stats key counts blend pairs only; blend_prefetch adds placed-not-resident
            "lod_blending": int(a.get("lod_blending") or 0)
                            + len(getattr(st, "blend_prefetch", {})),
            "lod_prefetch": len(st.prefetch),
            "lod_hist": a.get("lod_hist"),
            "lod_drawn_hist": a.get("lod_drawn_hist"),
            "lod_switch_total": a.get("lod_switch_total"),
            "lod_failed": len(st.failed),
        }
    # which resident GPU records are still incomplete? (the cache-wide
    # splat_uploads_done() gate counts ALL of them, so one record abandoned
    # mid-upload — its block wanted another level when the camera moved —
    # blocks "fully uploaded" forever). Classify each pending record against
    # the bundle's live record set: a record nobody references can never
    # progress again = STRANDED evidence, not "still streaming".
    pend = []
    live_shas = set()
    if st is not None:
        vis = (range(st.blocks.n) if st.visible is None
               else np.flatnonzero(st.visible))
        for b in vis:
            for k in [(b, int(st.drawn[b]))] + \
                     ([ (b, st.prefetch[b]) ] if b in st.prefetch else []) + \
                     ([ (b, st.blend[b][0]) ] if b in st.blend else []) + \
                     ([ (b, st.blend_prefetch[b]) ] if b in st.blend_prefetch else []) + \
                     ([ (b, getattr(st, "fade", {}).get(b, (None,))[0]) ]
                      if b in getattr(st, "fade", {}) else []):
                p = st.chunks.get(k)
                if p is not None:
                    live_shas.add(p["sha"])
    elif node.get("sha"):
        live_shas.add(node["sha"])       # single payload: the node owns the record
    for key, e in vp._splat_gpu.entries.items():
        if e["resident"] and e["rec"] is not None and not e["rec"].ready:
            rec = e["rec"]
            pend.append({"sha": key[-12:], "block": key.split(":")[-2:],
                         "n": int(rec.n), "progress": round(rec.progress(), 3),
                         "live": key in live_shas})
    out["pending_uploads"] = pend
    out["stranded_uploads"] = sum(1 for p in pend if not p["live"])
    out["gpu_cache"] = vp._splat_gpu.stats()
    return out


def _settled(vp, node, st):
    """(bool, why-not-string) — every loader drained, and the picture final:
    for a bundle that means every LIVE record (drawn/prefetch/blend/fade) is
    uploaded; for a single PLY payload the cache-wide splat_uploads_done() is
    the right gate. Resident-but-unreferenced records are reported as
    stranded (they can never progress: nothing iterates them any more)."""
    snap = _snap(vp, node, st)
    if node["state"] != "ready":
        return False, "node not ready"
    if snap["pending"]:
        return False, f"pending {snap['pending']}"
    if st is not None:
        if not st.complete():
            return False, "stage A incomplete"
        b = snap["bundle"]
        # Blend + fade are the STEADY STATE for any block sitting on an LOD
        # boundary (a spatial/temporal cross-fade that persists while still),
        # so they never gate settle. Only in-flight decodes, blocks still
        # wanting a finer level than they draw, and placed-but-not-resident
        # prefetch records mean the picture is not final yet.
        if b["inflight"] or b["lod_refining"] or b["lod_prefetch"]:
            return False, (f"refining={b['lod_refining']} inflight={b['inflight']} "
                           f"prefetch={b['lod_prefetch']}")
        if (b["lod_drawn_hist"] or []) != (b["lod_hist"] or []):
            return False, f"drawn {b['lod_drawn_hist']} != wanted {b['lod_hist']}"
        live_pend = [p for p in snap["pending_uploads"] if p["live"]]
        if live_pend:
            return False, f"live records uploading {len(live_pend)}"
        return True, "settled"
    if not snap["uploads_done"]:
        pu = snap["pending_uploads"]
        sample = ", ".join(f"{p['sha']}…{p['progress']:.0%}" for p in pu[:4])
        return False, f"{len(pu)} records uploading [{sample}]"
    return True, "settled"


def _v3(v):
    """A scene-json Vector3 (either {x,y,z} from encode_scene or a [x,y,z] list)."""
    if isinstance(v, dict):
        return [float(v["x"]), float(v["y"]), float(v["z"])]
    return [float(x) for x in v]


def run(args):
    app, QTimer = _qapp()
    from mindmap.app.refine_status import RefineStatus
    from mindmap.app.window import MainWindow

    out_dir = Path(args.png_out).parent
    out_dir.mkdir(parents=True, exist_ok=True)

    win = MainWindow(boot_scene=False)
    win.resize(args.size[0], args.size[1])
    win.show()
    win.refine_status = RefineStatus(win, win.viewport)
    vp = win.viewport

    S = {"t0": time.perf_counter(), "stable": 0, "done": False,
         "phase": "add", "node": None, "snaps": []}

    def fail(msg, code):
        # Best-effort artifacts even on failure, so we always get something
        # to compare (scene may already be saved; grab a frame if GL is alive).
        print(f"[lod-diag] FAILED: {msg}", flush=True)
        node = S.get("node")
        if node is not None:
            try:
                st = vp._splat_bundles.get(node["file"])
                (out_dir / "failure_diag.json").write_text(
                    json.dumps(_snap(vp, node, st), indent=2, default=str),
                    encoding="utf-8")
                if node["state"] == "ready":       # best-effort scene too
                    Path(args.scene_out).write_text(
                        json.dumps(vp.save_state(), indent=4), encoding="utf-8")
            except Exception as ex:                       # noqa: BLE001
                print(f"[lod-diag] diag failed: {ex}", flush=True)
        app.exit(code)

    def tick():
        if S["done"]:
            return
        if time.perf_counter() - S["t0"] > args.timeout:
            return fail(f"timeout in phase {S['phase']}", 3)
        vp._splat_pump(budget=24 << 20, ms=400.0)   # keep the PLY stream moving
        vp._asset_pump(budget=4)

        node = S["node"]
        if node is None:
            vp.add_asset_paths([args.file])
            node = S["node"] = vp.asset_nodes[-1]
            print(f"[lod-diag] queued {node['file']} (kind={node['kind']})", flush=True)
            return

        st = vp._splat_bundles.get(node["file"])
        ok, why = _settled(vp, node, st)
        if S["phase"] == "add" and node["state"] == "ready":
            # first paint-ready moment: author the upright rotation + the
            # in-the-middle camera once (the app's own transform + camera api)
            if args.match_scene:
                # frame-match mode: take the WHOLE asset transform AND camera
                # from a reference scene (kills the auto-fit scale/seat drift
                # between the PLY path and the Stage-A coarse fit, so a pixel
                # diff of the two frames isolates pure chunk-loading quality)
                ref = json.loads(Path(args.match_scene).read_text(encoding="utf-8"))
                rt = ((ref.get("assets") or [{}])[0]).get("transform") or {}
                node["transform"]["rotation"] = [float(v) for v in rt["rotation"]]
                node["transform"]["scale"] = [float(v) for v in rt["scale"]]
                node["transform"]["position"] = [float(v) for v in rt["position"]]
                node["auto_fitted"] = True      # and keep it on reload
                vp._asset_recompute(node)
                rp = _v3(ref["camera"]["position"])
                tgt = ref.get("target")
                rc = _v3(tgt["position"] if isinstance(tgt, dict) and "position" in tgt
                         else tgt) if tgt else [rp[0], rp[1], rp[2] + args.dist]
                # compensate the bundle's pivot/seat drift: slide the node so
                # its (new) world centre lands exactly on the reference eye,
                # which WAS the reference asset's centre. Framing now matches
                # the reference frame 1:1; residual pixel diffs are pure
                # content (chunk) quality.
                d0 = np.subtract(rp, node["center"])
                node["transform"]["position"] = [
                    node["transform"]["position"][i] + float(d0[i]) for i in range(3)]
                vp._asset_recompute(node)
                vp.camera.set_state(rp, rc)
                S["phase"] = "settle"
                print(f"[lod-diag] matched -> {args.match_scene}: "
                      f"scale={node['transform']['scale'][0]:.4f} "
                      f"eye={list(vp.camera.position())}", flush=True)
            else:
                node["transform"]["rotation"] = [args.rot_x, 0.0, 0.0]
                vp._asset_recompute(node)
                cx, cy, cz = node["center"]
                c = vp.camera
                c.azimuth = 0.0        # eye -> target = world +Z (the capture's forward)
                c.elevation = 0.0
                c.distance = args.dist  # >= CONTROLS.min_distance so set_state keeps it
                c.target = [cx, cy, cz + args.dist]   # eye lands exactly on center
                S["phase"] = "settle"
                print(f"[lod-diag] placed: center={node['center']} seat={vp._asset_seat(node):.3f} "
                      f"scale={node['transform']['scale'][0]:.4f} rot_x={args.rot_x:.4f}",
                      flush=True)
        if S["phase"] == "settle":
            if ok:
                S["stable"] += 1
            else:
                S["stable"] = 0
            now = time.perf_counter()
            if (ok and S["stable"] % 10 == 1) or (not ok and now - S.get("tl", 0) > 10):
                S["tl"] = now
                print(f"[lod-diag] settle {S['stable']}/{args.stable_frames}: {why} "
                      f"({now - S['t0']:.1f}s)", flush=True)
            if S["stable"] >= args.stable_frames:
                S["snaps"].append(_snap(vp, node, st))
                last = S["snaps"][-1]
                stranded = [p for p in last["pending_uploads"] if not p["live"]]
                if stranded:
                    print(f"[lod-diag] NOTE {len(stranded)} resident GPU records "
                          f"stranded mid-upload (cache-wide splat_uploads_done() "
                          f"can never clear): "
                          + ", ".join(f"blk{p['block'][0]}@L{p['block'][1]} "
                                      f"{p['progress']:.0%}" for p in stranded[:8]),
                          flush=True)
                scene = vp.save_state()
                Path(args.scene_out).write_text(json.dumps(scene, indent=4),
                                                encoding="utf-8")
                print(f"[lod-diag] scene -> {args.scene_out}", flush=True)
                S["phase"] = "grab"
        if S["phase"] == "grab":
            def on_done(path, img_ok):
                S["done"] = True
                print(f"[lod-diag] frame {path}: {img_ok}", flush=True)
                stem = Path(args.png_out).stem
                diag = {"final": _snap(vp, node, st), "history": S["snaps"][-3:],
                        "seconds": round(time.perf_counter() - S["t0"], 1)}
                p = out_dir / f"{stem}_diag.json"
                p.write_text(json.dumps(diag, indent=2, default=str), encoding="utf-8")
                print(f"[lod-diag] diag -> {p}", flush=True)
                app.exit(0 if img_ok else 2)

            vp.grab_next(str(Path(args.png_out).resolve()), on_done)
        # Keep a fresh paint every tick so refine stats (drawn vs wanted
        # histograms) reflect the current camera, not a stale frame.
        vp.update()

    timer = QTimer()
    timer.timeout.connect(tick)
    timer.start(80)
    return app.exec()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--file", required=True, help="ply or lod-meta.json to import")
    ap.add_argument("--scene-out", required=True)
    ap.add_argument("--png-out", required=True)
    ap.add_argument("--rot-x", type=float, default=0.0,
                    help="rotation about X (radians) applied once the asset is ready")
    ap.add_argument("--match-scene", default=None,
                    help="scene json whose asset transform to copy instead of "
                         "authoring rot-x (frame-matched A/B render)")
    ap.add_argument("--dist", type=float, default=120.0,
                    help="orbit distance behind the eye; eye lands on the asset centre")
    ap.add_argument("--size", type=int, nargs=2, default=(1600, 900))
    ap.add_argument("--stable-frames", type=int, default=12,
                    help="consecutive settle checks required before capture")
    ap.add_argument("--timeout", type=float, default=900.0)
    args = ap.parse_args()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())

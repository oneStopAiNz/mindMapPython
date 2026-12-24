"""Qt-free LOD OSD text: the numbers snapshot + the panel line formatter.

Split out of app/viewport_lod_osd.py (module-size rule) so the SAME formatter
renders (a) the live panel from the viewport's state and (b) the panel
reconstructed from a recorded camera/telemetry capture
(app/lod_recorder.py) during playback — the recorded playback is then
guaranteed to show exactly the numbers the user saw, not a re-derivation
against a mutated scene.

    snap_from_viewport(vp) -> dict      live snapshot of every OSD number
    lines_for_snap(snap, playback=None) -> [(text, tone)]

The snapshot is JSON-safe (ints/floats/strings/None/lists) and is stored
verbatim per sample in lodRecordings/*.json captures.
"""

from __future__ import annotations

import numpy as np

from mindmap.app.viewport_splat_lod import SPLAT_BUDGET_FLOOR

BUDGET_FLOOR = 100_000     # absolute ramp-budget floor (viewport_splat_refine)

# keys of asset_stats mirrored into a capture snapshot (stable names matter:
# they are the on-disk evidence schema)
ATLAS_KEYS = ("atlas_used", "atlas_capacity", "atlas_resident", "atlas_hole_n",
              "atlas_tight", "atlas_vram_clamped", "atlas_live_bytes")


def _fmt_n(v) -> str:
    """6_000_000 -> '6.00M', 486_000 -> '486k', 940 -> '940'."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "?"
    a = abs(v)
    if a >= 1e6:
        return f"{v / 1e6:.2f}M"
    if a >= 1e3:
        return f"{v / 1e3:.0f}k"
    return f"{v:.0f}"


def _fmt_b(v) -> str:
    """bytes -> '1.30G' / '312M' / '4.0k'."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "?"
    for unit, div in (("G", 1024 ** 3), ("M", 1024 ** 2), ("k", 1024)):
        if abs(v) >= div:
            return f"{v / div:.2f}{unit}"
    return f"{v:.0f}"


def _hist_list(lv, mask, minlength: int) -> list:
    """Level counts per index over masked blocks (JSON-safe hist)."""
    lv = np.asarray(lv, np.int64)
    ok = lv >= 0
    if mask is not None:
        ok &= np.asarray(mask, bool)
    idx = np.flatnonzero(ok)
    if not idx.size:
        return []
    return [int(v) for v in np.bincount(lv[idx], minlength=minlength)]


def _hist_str(hist) -> str:
    if not hist:
        return "[-]"
    return "[" + " ".join(str(int(v)) for v in hist) + "]"


def _slice_splats(counts, lv, mask=None) -> int:
    """Splats of the (masked) per-block level choice; -1 = no slice, skipped."""
    counts = np.asarray(counts, np.int64)
    if counts.ndim != 2:
        return 0
    lv = np.asarray(lv, np.int64)
    ok = lv >= 0
    if mask is not None:
        ok &= np.asarray(mask, bool)
    idx = np.flatnonzero(ok)
    if not idx.size or counts.shape[0] <= int(idx.max()):
        return 0
    return int(np.maximum(counts[idx, lv[idx]], 0).sum())


def _bundle_name(st) -> str:
    from pathlib import PurePosixPath
    p = PurePosixPath(str(getattr(st, "key", "?")).replace("\\", "/"))
    return p.parent.name or p.stem


def _bundle_facts(st) -> dict:
    """One bundle's LOD numbers, read straight off the live ``_Bundle`` state
    (viewport_splat_bundle) — not the asset_stats mirror, which the refine
    loop overwrites once per bundle (only the LAST bundle survives there)."""
    counts = np.asarray(getattr(st, "counts", np.zeros((0, 0))), np.int64)
    n = int(counts.shape[0]) if counts.ndim == 2 else 0
    levels = int(counts.shape[1]) if counts.ndim == 2 else 0
    drawn = (np.asarray(st.drawn, np.int64)
             if getattr(st, "drawn", None) is not None
             else np.full(max(n, 1), -1, np.int64))
    vis = (np.asarray(st.visible, bool)
           if getattr(st, "visible", None) is not None else np.zeros(n, bool))
    lo = (np.asarray(st.prev, np.int64)
          if getattr(st, "prev", None) is not None else None)
    blend_s = 0
    for b, (lv, wt) in (getattr(st, "blend", {}) or {}).items():
        if wt > 0 and 0 <= b < n and 0 <= lv < levels:
            c = int(counts[b, lv])
            if c >= 0:
                blend_s += c
    drawn_s = _slice_splats(counts, drawn, vis) + blend_s
    want_s = _slice_splats(counts, lo, vis) if lo is not None else drawn_s
    stuck = 0
    if lo is not None:
        live = set(st.chunks) | set(st.futures) | set(st.failed)
        for b in np.flatnonzero(lo >= 0):
            if (int(b), int(lo[b])) not in live and int(b) not in st.prefetch:
                stuck += 1
    q = st.ramp_q
    slack = getattr(st, "pin_slack", 0.0)
    return {
        "name": _bundle_name(st), "blocks": n, "levels": levels,
        "vis": int(np.count_nonzero(vis)), "drawn_s": drawn_s,
        "want_s": want_s, "placed": len(st.chunks), "inflight": len(st.futures),
        "prefetch": len(st.prefetch) + len(st.blend_prefetch),
        "blend": len(st.blend), "fade": len(getattr(st, "fade", {}) or {}),
        "failed": len(st.failed), "stuck": stuck,
        "cpu": int(sum(getattr(st, "cpu_bytes", {}).values())),
        "q": float(q) if isinstance(q, (int, float)) else None,
        "slack": float(slack) if isinstance(slack, (int, float)) else 0.0,
        "over": bool(getattr(st, "over_budget", False)),
        "budget": int(getattr(st, "budget", 0) or 0),
        "complete": bool(st.complete()), "progress": float(st.progress()),
        "error": None if st.error is None else str(st.error),
        "want_hist": _hist_list(lo, vis, levels) if lo is not None else [],
        "drawn_hist": _hist_list(drawn, vis, levels),
    }


def snap_from_viewport(vp) -> dict:
    """JSON-safe snapshot of every number the OSD shows, read live."""
    s = getattr(vp, "asset_stats", None) or {}
    bundles = list((getattr(vp, "_splat_bundles", None) or {}).values())
    cfg = int(getattr(vp, "splat_lod_budget", 0) or 0)
    scale = float(getattr(vp, "_splat_budget_scale", 1.0))
    eff = max(BUDGET_FLOOR, int(cfg * scale)) if cfg else 0
    cap = getattr(vp, "splat_lod_max_level", None)
    nodes = [x for x in getattr(vp, "asset_nodes", []) if x.get("kind") == "splat"]
    atlas = ({k: s.get(k) for k in ATLAS_KEYS} if "atlas_used" in s else None)
    gpu = None
    if s.get("lod_gpu_pruned") or s.get("splat_upload") is not None \
            or s.get("splat_kept"):
        gpu = {"kept": s.get("splat_kept", 0),
               "switches": s.get("lod_switches", 0),
               "switch_total": s.get("lod_switch_total", 0),
               "pruned": s.get("lod_gpu_pruned", 0),
               "ambiguous": s.get("lod_order_ambiguous", 0),
               "upload": s.get("splat_upload")}
    return {
        "frame": int(getattr(vp, "_frame_no", 0)),
        "mode": str(getattr(vp, "splat_detail_mode", "?")),
        "gate": round(float(getattr(vp, "splat_min_px", 0.0)), 2),
        "cap": None if cap is None else int(cap),
        "budget_cfg": cfg, "gov": round(scale, 3), "eff": eff,
        "bundles": [_bundle_facts(st) for st in bundles],
        "atlas": atlas, "gpu": gpu,
        "kept_bare": bool(s.get("splat_kept")) and not bundles,
        "nodes": {"splat": len(nodes),
                  "hidden": sum(1 for x in nodes if not x.get("visible", True)),
                  "error": sum(1 for x in nodes if x.get("state") == "error"),
                  "pending": sum(1 for x in nodes if x.get("state") == "pending"),
                  "queued": len(getattr(vp, "_splat_queue", [])),
                  "decoding": len(getattr(vp, "_splat_decoders", {}))},
        "assets": {"loaded": s.get("loaded", 0),
                   "quarantined": len(s.get("quarantined", [])),
                   "healed": len(s.get("healed", [])),
                   "pending": s.get("pending", 0),
                   "cpu": int(sum(sum(getattr(st, "cpu_bytes", {}).values())
                                  for st in bundles)),
                   "cpu_cap": int(getattr(vp, "splat_lod_cpu_bytes", 0))},
    }


def flags_for_snap(snap: dict) -> list:
    """The disappearance flags, (name, tone) — same derivation live and on
    playback (the capture stores raw numbers, so a formatter fix shows up in
    old captures too)."""
    flags = []
    for f in snap["bundles"]:
        if f["over"]:
            flags.append(("over-budget", "bad"))
        if f["failed"]:
            flags.append((f"decode-failed:{f['failed']}", "bad"))
        if f["stuck"]:
            flags.append((f"stuck:{f['stuck']}", "bad"))
        if not f["complete"]:
            flags.append((f"stage-A:{f['progress'] * 100:.0f}%", "warn"))
        if f["error"] is not None:
            flags.append(("bundle-error", "bad"))
    a = snap.get("atlas") or {}
    if a.get("atlas_hole_n"):
        flags.append(("atlas-holes", "bad"))
    if a.get("atlas_tight"):
        flags.append(("atlas-tight", "warn"))
    n = snap["nodes"]
    if n["hidden"]:
        flags.append(("hidden-node", "warn"))
    if n["error"]:
        flags.append(("node-error", "bad"))
    return flags


def bundle_lines(f: dict, eff: int) -> list:
    """The three per-bundle panel rows (name comes from the capture too)."""
    pct = 100.0 * f["drawn_s"] / eff if eff else 0.0
    q = f["q"]
    slack = f.get("slack") or 0.0
    out = [(f"[{f['name']}] vis {f['vis']}/{f['blocks']} blocks  drawn "
            f"{_fmt_n(f['drawn_s'])} = {pct:.0f}% of eff  want "
            f"{_fmt_n(f['want_s'])}  q "
            + (f"{q:.2f}" if q is not None else "-")
            + (f"  pin {slack:.1f}" if slack else ""),
            "bad" if f["over"] else "warn" if pct >= 85 else "val")]
    out.append((f"   placed {f['placed']}  inflight {f['inflight']}  "
                f"prefetch {f['prefetch']}  blend {f['blend']}  fade "
                f"{f['fade']}  failed {f['failed']}  stuck {f['stuck']}  "
                f"cpu {_fmt_b(f['cpu'])}",
                "bad" if f["failed"] or f["stuck"] else "val"))
    out.append((f"   want L {_hist_str(f['want_hist'])}  drawn L "
                f"{_hist_str(f['drawn_hist'])}"
                + ("" if f["complete"] else f"  stage-A {f['progress'] * 100:.0f}%")
                + ("" if f["error"] is None else f"  ERROR {f['error']}"),
                "val"))
    return out


def lines_for_snap(snap: dict, playback=None) -> list:
    """The panel body. ``playback`` = (index, count, t_ms) renders the capture
    header instead of the live one; every number below it is the recorded
    snapshot either way."""
    eff = snap["eff"]
    cap = snap["cap"]
    L = []
    head = (f"LOD OSD  frame {snap['frame']}   mode={snap['mode']}"
            f"  gate={snap['gate']}px  "
            f"cap={'none' if cap is None else 'L' + str(cap)}")
    if playback is not None:
        i, n, t_ms = playback
        head = (f"PLAYBACK {i + 1}/{n}  t +{t_ms / 1000.0:.1f}s  "
                f"mode={snap['mode']}  gate={snap['gate']}px  "
                f"cap={'none' if cap is None else 'L' + str(cap)}")
    L.append((head, "head"))
    if eff:
        scale = snap["gov"]
        L.append((f"budget cfg {_fmt_n(snap['budget_cfg'])} x gov {scale:.2f}"
                  f" -> eff {_fmt_n(eff)}  (floor {_fmt_n(BUDGET_FLOOR)})",
                  "bad" if scale <= SPLAT_BUDGET_FLOOR + 1e-9
                  else "warn" if scale < 0.6 else "val"))
    flags = flags_for_snap(snap)
    total = 0
    if not snap["bundles"]:
        L.append(("no LOD bundles open (plain .ply/.splat scenes draw every "
                  "splat the min_px gate keeps)", "dim"))
    for f in snap["bundles"]:
        total += f["drawn_s"]
        L.extend(bundle_lines(f, eff))
    if snap["bundles"] and eff:
        pct = 100.0 * total / eff
        L.append((f"TOTAL drawn {_fmt_n(total)} / eff {_fmt_n(eff)} = "
                  f"{pct:.0f}% of the ramp budget",
                  "bad" if pct >= 100 else "warn" if pct >= 85 else "ok"))
    g = snap.get("gpu")
    if snap.get("kept_bare") and g:
        L.append((f"gpu kept {_fmt_n(g['kept'])} splats (adaptive survivor "
                  f"target)", "val"))
    a = snap.get("atlas")
    if a:
        cap_slots = a.get("atlas_capacity") or 0
        used = a.get("atlas_used") or 0
        ap = 100.0 * used / cap_slots if cap_slots else 0.0
        L.append((f"atlas {used}/{cap_slots} slots ({ap:.0f}%)  resident "
                  f"{a.get('atlas_resident', 0)}  holes {a.get('atlas_hole_n', 0)}"
                  f"  tight {a.get('atlas_tight', 0)}  vram-clamps "
                  f"{a.get('atlas_vram_clamped', 0)}  live "
                  f"{_fmt_b(a.get('atlas_live_bytes', 0))}",
                  "warn" if ap >= 90 else "val"))
    if g and (g["pruned"] or g["upload"] is not None):
        up = g["upload"]
        L.append((f"gpu  kept {_fmt_n(g['kept'])}  switches "
                  f"{g['switches']}/{g['switch_total']}  pruned {g['pruned']}"
                  f"  ambiguous {g['ambiguous']}"
                  + (f"  upload {up * 100:.0f}%" if up is not None else ""),
                  "warn" if up is not None and up < 1.0 else "val"))
    n_ = snap["nodes"]
    L.append((f"nodes splat {n_['splat']}  hidden {n_['hidden']}  error "
              f"{n_['error']}  pending {n_['pending']}  queued {n_['queued']}"
              f"  decoding {n_['decoding']}", "val"))
    as_ = snap["assets"]
    L.append((f"assets loaded {as_['loaded']}  quarantined {as_['quarantined']}"
              f"  healed {as_['healed']}  jobs pending {as_['pending']}"
              f"  lod-cpu {_fmt_b(as_['cpu'])}/{_fmt_b(as_['cpu_cap'])}", "val"))
    if flags:
        L.append(("flags: " + "  ".join(name for name, _t in flags),
                  "bad" if any(t == "bad" for _n, t in flags) else "warn"))
    else:
        L.append(("flags: none — budget fits, every wanted record is "
                  "placed/queued/resident", "ok"))
    if playback is not None:
        L.append(("'.' pause/resume   ',' step back   wheel scrub   "
                  "\\ ends playback", "dim"))
    return L

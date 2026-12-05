"""Asset manifest — placement records + scene.json additive persistence (Phase 12)."""

from __future__ import annotations

import glob
import os
from pathlib import Path


def default_layout(paths, per_row=10, spacing=320.0) -> list:
    """Ground-plane grid layout; assets sit on y=0 (bbox floor raised per node)."""
    out = []
    for i, p in enumerate(sorted(paths)):
        r, c = divmod(i, per_row)
        out.append({
            "file": str(p).replace(os.sep, "/"),
            "name": Path(p).stem,
            "transform": {"position": [(c - 4.5) * spacing, 0.0, r * spacing],
                          "rotation": [0.0, 0.0, 0.0], "scale": 100.0},
            "visible": True,
            "cullable": True,
        })
    return out


def scan(folder) -> list:
    return glob.glob(str(Path(folder) / "*.glb"))


def _xyz(v, default=(0.0, 0.0, 0.0)):
    if isinstance(v, dict):        # web THREE.Vector3 JSON shape
        return [float(v.get(k, d)) for k, d in zip("xyz", default)]
    return [float(x) for x in (v if v is not None else default)]


def _annotation(e: dict) -> dict:
    """Text / light / colour phase-13 fields an asset may carry. Missing keys
    fall back to 'off' defaults so old saves and foreign manifests stay valid."""
    color = e.get("color")
    if color is None:
        color = [1.0, 1.0, 1.0]
    return {
        "message": str(e.get("message") or ""),
        "has_light": bool(e.get("has_light", False)),
        "light_off": bool(e.get("light_off", False)),
        "brightness": float(e.get("brightness", 1.0)),
        "text_size": float(e.get("text_size", 1.0)),
        "text_offset": [float(v) for v in _xyz(e.get("text_offset"), (0.0, 0.0, 0.0))],
        "text_rotation": [float(v) for v in _xyz(e.get("text_rotation"), (0.0, 0.0, 0.0))],
        "color": [float(v) for v in _xyz(color, (1.0, 1.0, 1.0))],
        "overrides": dict(e.get("overrides") or {}),
        # 'o' sub-scene link (app only; the web never reads the assets list)
        "subscene": str(e.get("subscene") or ""),
    }


def normalize(entries) -> list:
    """Tolerant read of (possibly web/foreign) manifest entries."""
    out = []
    for e in entries or []:
        tr = e.get("transform", {})
        scale = tr.get("scale", 1.0)
        if isinstance(scale, dict):
            scale = [scale.get(k, 1.0) for k in "xyz"]
        if isinstance(scale, (int, float)):
            scale = [float(scale)] * 3
        out.append({
            "file": e["file"],
            "name": e.get("name") or Path(e["file"]).stem,
            "transform": {"position": _xyz(tr.get("position")),
                          "rotation": _xyz(tr.get("rotation")),
                          "scale": [float(s) for s in scale]},
            "visible": bool(e.get("visible", True)),
            "cullable": bool(e.get("cullable", True)),
            **_annotation(e),
        })
    return out

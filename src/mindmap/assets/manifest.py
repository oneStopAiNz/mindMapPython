"""Asset manifest — placement records + scene.json additive persistence (Phase 12).

Each asset carries a stable ``uid``. Image attachments (mindmap/images.py) link
their sidecars to an owner by that uid, so an asset MUST present the same uid
across save→reload, or its pictures appear detached from the selected entity.
Newer scene files store the uid explicitly; for anything saved before this
feature (and for foreign manifests) the uid is DERIVED deterministically from
``(file, name, occurrence)`` below — so legacy sub-scenes keep a stable identity
across reloads without needing an auto-save.
"""

from __future__ import annotations

import glob
import os
import uuid
from pathlib import Path

from mindmap.io import entity_meta

# fixed namespace for deterministic legacy uid derivation
_UID_NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "mindmap-asset-uid/v1")


def derive_uid(file, name, ordinal: int = 0) -> str:
    """Stable fallback uid for a manifest entry that has no saved one. Keyed by
    file + name + the ordinal of this occurrence, so the same asset in the same
    slot resolves to the same uid on every load (image links stay attached)."""
    return str(uuid.uuid5(_UID_NAMESPACE, f"{file}\0{name}\0{int(ordinal)}"))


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
    """Every loadable asset file in a folder: GLBs + Gaussian splats."""
    out = []
    for pat in ("*.glb", "*.ply", "*.splat"):
        out += glob.glob(str(Path(folder) / pat))
    return sorted(out)


def entry_kind(file, e=None) -> str:
    """'splat' | 'glb' — explicit manifest field wins; otherwise sniffed from
    the extension (splat plan D-a: additive 'kind' key, web loaders ignore it)."""
    k = str((e or {}).get("kind") or "").lower()
    if k in ("glb", "splat"):
        return k
    from mindmap.assets.sog_lod_tree import is_bundle_path     # Qt-free, lazy
    return "splat" if (str(file).lower().endswith((".ply", ".splat"))
                       or is_bundle_path(file)) else "glb"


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
        # stable identity: image attachments link to this uid across save/load
        "uid": str(e.get("uid") or ""),
        "message": str(e.get("message") or ""),
        "has_light": bool(e.get("has_light", False)),
        "light_off": bool(e.get("light_off", False)),
        # Ctrl+K selection lock (§6.23): shared with topics via SceneEntity.locked
        "locked": bool(e.get("locked", False)),
        "brightness": float(e.get("brightness", 1.0)),
        "gamma": float(e.get("gamma", 1.0)),
        "contrast": float(e.get("contrast", 1.0)),
        "saturation": float(e.get("saturation", 1.0)),
        "text_size": float(e.get("text_size", 1.0)),
        "text_offset": [float(v) for v in _xyz(e.get("text_offset"), (0.0, 0.0, 0.0))],
        "text_rotation": [float(v) for v in _xyz(e.get("text_rotation"), (0.0, 0.0, 0.0))],
        "color": [float(v) for v in _xyz(color, (1.0, 1.0, 1.0))],
        "overrides": dict(e.get("overrides") or {}),
        # 'o' sub-scene link (app only; the web never reads the assets list)
        "subscene": str(e.get("subscene") or ""),
        # knowledge fields (io/entity_meta): topics and assets share them
        "notes": entity_meta.read_notes(e),
        "tags": entity_meta.read_tags(e),
        "documents": entity_meta.read_documents(e),
    }


def normalize(entries) -> list:
    """Tolerant read of (possibly web/foreign) manifest entries."""
    out = []
    seen: dict[tuple, int] = {}
    for e in entries or []:
        tr = e.get("transform", {})
        scale = tr.get("scale", 1.0)
        if isinstance(scale, dict):
            scale = [scale.get(k, 1.0) for k in "xyz"]
        if isinstance(scale, (int, float)):
            scale = [float(scale)] * 3
        entry = {
            "file": e["file"],
            "name": e.get("name") or Path(e["file"]).stem,
            "kind": entry_kind(e["file"], e),               # D-a: "glb" | "splat"
            # splat import auto-fit already applied (splat plan M5): keeps a
            # fitted/hand-authored scale from being silently refit on reload
            "auto_fitted": bool(e.get("auto_fitted", False)),
            "transform": {"position": _xyz(tr.get("position")),
                          "rotation": _xyz(tr.get("rotation")),
                          "scale": [float(s) for s in scale]},
            "visible": bool(e.get("visible", True)),
            "cullable": bool(e.get("cullable", True)),
            **_annotation(e),
        }
        if not entry["uid"]:
            # legacy / foreign manifest with no saved identity: derive a stable
            # uid from (file, name, occurrence) so image links survive reloads
            key = (entry["file"], entry["name"])
            ordinal = seen.get(key, 0)
            seen[key] = ordinal + 1
            entry["uid"] = derive_uid(entry["file"], entry["name"], ordinal)
        out.append(entry)
    return out

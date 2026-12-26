"""scene.json codec — byte-shape-faithful to the deployed web app (spec §5).

Verified against the real corpus (tests/compat/corpus):
  * top-level key ORDER: fillers, topics, camera, target (saveScene pushes
    fillers/topics into the literal first, then assigns camera/target)
  * topic key ORDER: posList, colorList, scaleList, message, addLight, textMesh,
    light, topicBox, links, uid
  * THREE.Vector3 -> {"x","y","z"} ; THREE.Euler -> {"isEuler":true,
    "_x","_y","_z","_order"} (own enumerable props only)
  * QUIRK: `light.enabled` carries userData.overrideTurnOff — semantically
    INVERTED (enabled=false means the light shines). We mirror raw.
  * QUIRK: posList never updates after moves; true transform lives in
    topicBox.position/rotation (= pos + box_y_offset in y).
  * *HexColorOverride always present; override wins over colorList on load.
  * links serialized only on the START topic: {parent, child, helperPosition}.
    A missing helperPosition decodes to helper=None (app re-centres the arrow
    on the live chord midpoint until the user drags it; encode always writes a
    concrete helperPosition back out).
  * Additive-only extension: "assets": [...] (ignored by the web loader).
  * Additive-only extension: textMesh.size / textMesh.offset / textMesh.rotation
    carry the app's T-popup baked absolute label transform (1.0 / [0,0,0] /
    [0,0,0] = auto). The web reads only textMesh.position and ignores the rest;
    every kind (topic + asset) shares them through SceneEntity.
  * Additive-only extension: topic "subscene" (path string) and asset
    "subscene" carry the 'o' sub-scene link (app only; the web never reads
    them, and the frozen topic key order holds while the link is empty).
  * Additive-only extension: topic "time" (seconds, float) and the top-level
    "video" (path string) carry the video-distill seek point (§6.14) — a
    double-click on a stamped topic opens the source video there. The web
    ignores both; the frozen topic key order holds when "time" is absent.
  * Additive-only extension: entity "notes" ([str]) / "tags" ([str]) /
    "documents" ([{name, file|url}]) — knowledge fields every entity kind
    (topic + asset/splat) shares through SceneEntity (io/entity_meta shapes the
    values, only writes them when non-empty). The web never reads them; the
    frozen topic key order holds when all three are absent.
  * Additive-only extension: "image_plane" ({uid, file, name, opacity, visible,
    w, h} + optional knowledge fields) carries the single Maya-style imagePlane
    entity parented to the render camera (app/image_plane.py, §6.19). The file
    path is scene-relative posix like assets/documents; the web ignores it.
   * Additive-only extension: "triggers" ([rule dicts], mindmap/game/triggers.py
     §6.20) carries the scene trigger rules — events/conditions/actions for the
     game-mode layer (§6.20). norm_triggers() sanitises on decode; encode emits
     the key only when rules exist, so untouched scenes stay byte-stable.
   * Additive-only extension: topic "visible" (bool) carries the `h` hide/show
     flag shared by every SceneEntity kind (entities.read_visible). Emitted
     ONLY when the topic is hidden, so untouched scenes keep their exact byte
     shape; a missing key means visible, and the web ignores the flag. Asset
     manifest entries have carried "visible" since Phase 12 (unchanged).
   * Additive-only extension: "locked" (bool) carries the Ctrl+K selection
     lock shared by every SceneEntity kind + trigger-zone rules
     (entities.read_locked): a locked entity is skipped by the viewport
     ray-pick but stays selectable from the outliner. Emitted ONLY when
     locked (topic key, asset-manifest and zone-rule entries), so untouched
     scenes keep their exact byte shape; a missing key means unlocked and
     the web ignores the flag.
   * Additive-only extension: "camera_view" ({near, far, fov, fog:{enabled,
     color, density, falloff, opacity, min_distance, max_distance}}) persists
     the render camera's clip planes + focal length and the full fog shaping
     (Camera menu, 2026-12-26). App-only record — the web ignores it and
     rebuilds its own FogExp2 from spec values. Emitted ONLY when something
     differs from the defaults, so untouched scenes stay byte-identical;
     a missing or malformed key decodes to the defaults, i.e. old scenes
     render exactly as they did before the feature existed.
"""

from __future__ import annotations

import json
import math

from mindmap.game.triggers import norm_triggers
from mindmap.io import entity_meta

BOX_Y_OFFSET = -20.0


def _num_or_none(v):
    """Coerce a stored number (or numeric string) to float, else None."""
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# --------------------------------------------------------------------- helpers
def _v(xyz) -> dict:
    return {"x": float(xyz[0]), "y": float(xyz[1]), "z": float(xyz[2])}


def _uv3(obj, default=(0.0, 0.0, 0.0)) -> list:
    if obj is None:
        return list(default)
    return [float(obj["x"]), float(obj["y"]), float(obj["z"])]


def _euler(xyz, order="XYZ") -> dict:
    return {
        "isEuler": True,
        "_x": float(xyz[0]), "_y": float(xyz[1]), "_z": float(xyz[2]),
        "_order": order,
    }


def _ueuler(obj) -> list:
    if obj is None:
        return [0.0, 0.0, 0.0]
    return [float(obj.get("_x", 0.0)), float(obj.get("_y", 0.0)),
            float(obj.get("_z", 0.0))]


def rgb01_to_hex(c) -> str:
    # JS Math.round semantics (half-up) to match THREE.Color.getHexString exactly
    q = [max(0.0, min(1.0, float(x))) for x in c[:3]]
    return "#" + "".join(f"{int(q[i] * 255.0 + 0.5):02x}" for i in range(3))


def hex_to_rgb01(h) -> list | None:
    if not h or not h.startswith("#") or len(h) < 7:
        return None
    return [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]


def as_rgb01(c) -> tuple:
    """Normalise any colour representation the app moves around into rgb01:
    an rgb01 triple, a '#rrggbb' string, or a Qt colour with redF/greenF/blueF.

    Colour values cross the Qt boundary (QColorDialog / panels) and the codec
    boundary (hex overrides), and a mismatch used to silently collapse the
    three topic components onto one colour — so the conversion lives here.
    """
    if isinstance(c, str):
        rgb = hex_to_rgb01(c)
        if rgb is None:
            raise ValueError(f"not a colour hex string: {c!r}")
        return tuple(rgb)
    if isinstance(c, (tuple, list)):
        if len(c) < 3:
            raise ValueError(f"colour needs 3 components, got {c!r}")
        return tuple(max(0.0, min(1.0, float(v))) for v in c[:3])
    if all(hasattr(c, a) for a in ("redF", "greenF", "blueF")):
        return tuple(max(0.0, min(1.0, float(getattr(c, a)())))
                     for a in ("redF", "greenF", "blueF"))
    raise TypeError(f"unsupported colour type {type(c).__name__}: {c!r}")


# ------------------------------------------------- per-component topic colours
# spec §3.5: the color popup has THREE independent rows (Light / Text / Box);
# each component follows its own *HexColorOverride and the topic's base colour
# otherwise. `color` stays the box/base colour so the codec's
# "boxHexColorOverride wins over colorList" rule keeps holding.
COLOR_KINDS = ("light", "text", "box")
OVERRIDE_KEY = {"light": "lightHexColorOverride",
                "text": "textHexColorOverride",
                "box": "boxHexColorOverride"}


def component_colors(t: dict) -> dict:
    """Effective {light, text, box} rgb01 tuples for a runtime topic dict."""
    base = as_rgb01(t.get("color", (1.0, 1.0, 1.0)))
    ovr = t.get("overrides") or {}
    out = {}
    for kind in COLOR_KINDS:
        rgb = hex_to_rgb01(ovr.get(OVERRIDE_KEY[kind]))
        out[kind] = tuple(rgb) if rgb is not None else base
    return out


def set_component_color(t: dict, kind: str, rgb) -> None:
    """Record one component's colour as its hex override. `rgb` may be an rgb01
    triple, a '#rrggbb' string, or a Qt colour exposing redF/greenF/blueF."""
    if kind not in COLOR_KINDS:
        raise ValueError(f"unknown colour component {kind!r} "
                         f"(expected one of {COLOR_KINDS})")
    rgb = as_rgb01(rgb)
    t.setdefault("overrides", {})[OVERRIDE_KEY[kind]] = rgb01_to_hex(rgb)
    if kind == "box":
        t["color"] = list(rgb)


# --------------------------------------------------------------------- decode
def decode_scene(d: dict) -> dict:
    """Normalizes a web-shaped scene.json into a runtime-friendly dict."""
    cam = d.get("camera", {})
    out = {
        "camera": {"position": _uv3(cam.get("position")),
                   "rotation": _ueuler(cam.get("rotation"))},
        "target": _uv3((d.get("target") or {}).get("position")),
        "video": str(d.get("video") or ""),
        # additive-only: the Maya-style camera-parented PNG backdrop (§6.19)
        "image_plane": norm_plane(d.get("image_plane")),
        # additive-only: persisted clip planes / focal length / fog (Camera
        # menu, 2026-12-26) — always a full record; absent key = spec defaults
        "camera_view": norm_camera_view(d.get("camera_view")),
        "topics": [], "links": [], "fillers": [], "assets": d.get("assets") or [],
        # additive-only game rules (mindmap.game.triggers); the web ignores it,
        # old scenes without the key decode to [] exactly as before
        "triggers": norm_triggers(d.get("triggers")),
    }
    for t in d.get("topics", []):
        tb = t.get("topicBox") or {}
        box_pos = _uv3(tb.get("position"))
        pos = [box_pos[0], box_pos[1] - BOX_Y_OFFSET, box_pos[2]] if box_pos != [0, 0, 0] \
            else list(map(float, t["posList"]))
        if tb.get("position") is None:
            pos = [float(v) for v in t["posList"]]
        color = hex_to_rgb01(tb.get("boxHexColorOverride")) or list(
            map(float, t.get("colorList", [1, 1, 1])))
        light = t.get("light") or {}
        out["topics"].append({
            "uid": t.get("uid"),
            "pos": pos, "spawn": [float(v) for v in t.get("posList", pos)],
            "rot": _ueuler(tb.get("rotation")),
            "scale": [float(v) for v in t.get("scaleList", [50, 100, 50])],
            "color": color,
            "message": t.get("message", ""),
            # raw inverted semantics: 'enabled' == overrideTurnOff == light OFF
            "light_off": bool(light.get("enabled", False)),
            "light_intensity": float(light.get("intensity", 10.0)),
            # additive: the `h` hide/show flag (SceneEntity.visible); a scene
            # saved before the feature simply has no key -> visible.
            "visible": bool(t.get("visible", True)),
            # additive: the Ctrl+K selection lock (SceneEntity.locked); a scene
            # saved before the feature simply has no key -> unlocked.
            "locked": bool(t.get("locked", False)),
            "overrides": {k: tb.get(k) for k in
                          ("boxHexColorOverride", "textHexColorOverride",
                           "lightHexColorOverride")},
            "text_position": _uv3((t.get("textMesh") or {}).get("position")),
            # additive: the app's T-popup font-size factor (web ignores it)
            "text_size": float((t.get("textMesh") or {}).get("size", 1.0)),
            # additive: the app's T-popup world nudge (x, y, z), web ignores it
            "text_offset": _uv3((t.get("textMesh") or {}).get("offset")),
            # additive: the app's T-popup local spin (euler x, y, z radians)
            "text_rotation": _uv3((t.get("textMesh") or {}).get("rotation")),
            # additive: sub-scene file linked with 'o' (app only, web ignores)
            "subscene": str(t.get("subscene") or ""),
            # additive: source-video timestamp in seconds (video distill, §6.14);
            # the web ignores it entirely — double-click here seeks the player.
            "time": _num_or_none(t.get("time")),
            # additive: knowledge fields (io/entity_meta) — the web ignores them.
            "notes": entity_meta.read_notes(t),
            "tags": entity_meta.read_tags(t),
            "documents": entity_meta.read_documents(t),
        })
        for l in t.get("links", []) or []:
            hp = l.get("helperPosition")
            out["links"].append({"parent": l.get("parent"), "child": l.get("child"),
                                 # app-anchor semantics: None = auto midpoint
                                 "helper": _uv3(hp) if hp is not None else None})
    for c in d.get("fillers", []) or []:
        out["fillers"].append({
            "gridPoint": float(c.get("gridPoint", 0.0)),
            "colors": tuple(float(x) for x in c.get("colors", (0.73, 0.73, 0.73))),
            "cubes": [{"pos": [float(v) for v in q["position"]],
                       "scale": [float(v) for v in q["scale"]],
                       "rot": [float(v) for v in q.get("rotation", (0, 0, 0))]}
                      for q in c.get("cubes", [])],
        })
    return out


PLANE_OPACITY_DEFAULT = 0.5


def _dim_or_0(v):
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def norm_plane(rec):
    """Sanitize the additive 'image_plane' record (Maya-style camera-parented
    PNG backdrop, app/image_plane.py §6.19). TOTAL: anything unusable -> None,
    so old scenes (no key) keep their exact decoded shape. Keys: uid, file
    (scene-relative posix like documents/assets), name (PNG basename shown in
    the outliner), opacity 0..1, visible, w/h (pixels, 0 until decoded)."""
    if not isinstance(rec, dict) or not str(rec.get("file") or "").strip():
        return None
    file = str(rec["file"]).strip().replace("\\", "/")
    try:
        opacity = float(rec.get("opacity", PLANE_OPACITY_DEFAULT))
    except (TypeError, ValueError):
        opacity = PLANE_OPACITY_DEFAULT
    w, h = _dim_or_0(rec.get("w")), _dim_or_0(rec.get("h"))
    out = {"uid": str(rec.get("uid") or ""),
           "name": str(rec.get("name") or "").strip() or file.rsplit("/", 1)[-1],
           "file": file, "opacity": max(0.0, min(1.0, opacity)),
           "visible": bool(rec.get("visible", True)), "w": max(0, w), "h": max(0, h)}
    notes = entity_meta.read_notes(rec)
    if notes:
        out["notes"] = notes
    tags = entity_meta.read_tags(rec)
    if tags:
        out["tags"] = tags
    docs = entity_meta.read_documents(rec)
    if docs:
        out["documents"] = docs
    return out


# ------------------------------------------------- camera view + fog record
# Defaults mirror the app: spec_constants CAMERA (near/far/fov) and
# render/fog.py FOG_DEFAULTS (built from WORLD). render/camera.py re-clips
# on apply and app/viewport_view.FOG_CLAMPS guards the fog knobs; this
# sanitiser only needs to hand on sane types — TOTAL by construction.


def camera_view_defaults() -> dict:
    from mindmap.render.fog import FOG_DEFAULTS
    from mindmap.spec_constants import CAMERA
    return {"near": float(CAMERA.near), "far": float(CAMERA.far),
            "fov": float(CAMERA.fov),
            "fog": {k: (list(v) if isinstance(v, tuple) else v)
                    for k, v in FOG_DEFAULTS.items()}}


def _float_in(v, default, lo, hi):
    f = _num_or_none(v)
    if f is None:
        return float(default)
    return max(lo, min(hi, f))


def norm_fog(rec) -> dict:
    """Sanitise the fog half of camera_view: any shape -> full record.
    color accepts an rgb01 triple or a '#rrggbb' string (as_rgb01); garbage
    falls back to the WORLD default, so a hand-edited file never crashes load."""
    d = camera_view_defaults()["fog"]
    if not isinstance(rec, dict):
        return d
    out = {"enabled": bool(rec.get("enabled", d["enabled"]))}
    try:
        out["color"] = list(as_rgb01(rec.get("color", d["color"])))
    except (TypeError, ValueError):
        out["color"] = list(d["color"])
    out["density"] = _float_in(rec.get("density"), d["density"], 0.0, 1.0)
    out["falloff"] = _float_in(rec.get("falloff"), d["falloff"], 0.05, 8.0)
    out["opacity"] = _float_in(rec.get("opacity"), d["opacity"], 0.0, 1.0)
    out["min_distance"] = _float_in(rec.get("min_distance"), d["min_distance"],
                                    0.0, 20000.0)
    out["max_distance"] = _float_in(rec.get("max_distance"), d["max_distance"],
                                    0.0, 20000.0)
    return out


def norm_camera_view(rec) -> dict:
    """Sanitise the additive 'camera_view' record (Camera menu, 2026-12-26):
    clip planes, vertical FOV (the dialog's focal length) and the fog shaping.
    Missing/malformed -> spec defaults, so pre-feature scenes decode to exactly
    the state they rendered with. The near<far guard keeps the frustum sane:
    near >= far pulls near to half the far plane (same rule as camera.py)."""
    d = camera_view_defaults()
    if not isinstance(rec, dict):
        return d
    near = _float_in(rec.get("near"), d["near"], 0.01, 100.0)
    far = _float_in(rec.get("far"), d["far"], 100.0, 20000.0)
    if near >= far:
        near = far * 0.5
    fov = _float_in(rec.get("fov"), d["fov"], 5.0, 150.0)
    return {"near": near, "far": far, "fov": fov, "fog": norm_fog(rec.get("fog"))}


def camera_view_is_default(cv) -> bool:
    """True when the record matches the spec defaults (then encode_scene omits
    the key entirely — the byte-stability rule for additive extensions)."""
    d = camera_view_defaults()
    for key in ("near", "far", "fov"):
        if abs(float(cv.get(key, d[key])) - d[key]) > 1e-9:
            return False
    fog, fgd = cv.get("fog") or {}, d["fog"]
    if bool(fog.get("enabled", fgd["enabled"])) != fgd["enabled"]:
        return False
    for key in ("density", "falloff", "opacity", "min_distance", "max_distance"):
        if abs(float(fog.get(key, fgd[key])) - fgd[key]) > 1e-9:
            return False
    if [round(float(x), 6) for x in fog.get("color", fgd["color"])] != \
            [round(float(x), 6) for x in fgd["color"]]:
        return False
    return True


# --------------------------------------------------------------------- encode
def link_helper(start_pos, end_pos, mid_raise=10.0) -> list:
    """Curve midpoint (+y raise) matching the web sl.createLine helper anchor."""
    my = (start_pos[1] + end_pos[1]) / 2.0 + mid_raise
    return [(start_pos[0] + end_pos[0]) / 2.0, my, (start_pos[2] + end_pos[2]) / 2.0]


def encode_scene(state: dict) -> dict:
    """Accepts the decode_scene-normalized runtime dict (or runtime-viewport
    equivalent) and emits the web's exact key names/order."""
    topics = state["topics"]
    by_uid = {t["uid"]: t for t in topics}

    def box_pos(t):
        return [t["pos"][0], t["pos"][1] + BOX_Y_OFFSET, t["pos"][2]]

    topic_payload = []
    for t in topics:
        ovr = t.get("overrides") or {}
        bp = box_pos(t)
        hexc = ovr.get("boxHexColorOverride") or rgb01_to_hex(t["color"])
        tpos = t.get("text_position") or [bp[0], bp[1] + 0.16 * t["scale"][1], bp[2]]
        links = []
        for l in state.get("links", []):
            parent = l.get("parent") or l.get("a")
            child = l.get("child") or l.get("b")
            if parent != t["uid"]:
                continue
            ct = by_uid.get(child)
            helper = l.get("helper")
            if helper is None and ct is not None:
                helper = link_helper(bp, box_pos(ct))
            links.append({"parent": parent, "child": child, "helperPosition": _v(helper)})
        entry = {
            "posList": [float(v) for v in t.get("spawn", t["pos"])],
            "colorList": [float(v) for v in t["color"]],
            "scaleList": [float(v) for v in t["scale"]],
            "message": t.get("message", ""),
            "addLight": not t.get("light_off", False),
            "textMesh": {"position": _v(tpos),
                         "size": float(t.get("text_size", 1.0)),
                         "offset": _v(t.get("text_offset") or (0.0, 0.0, 0.0)),
                         "rotation": _v(t.get("text_rotation") or (0.0, 0.0, 0.0))},
            "light": {"intensity": float(t.get("light_intensity", 10.0)),
                      "enabled": bool(t.get("light_off", False))},  # raw inverted
            "topicBox": {
                "position": _v(bp),
                "rotation": _euler(t.get("rot", (0, 0, 0))),
                "lightHexColorOverride": ovr.get("lightHexColorOverride") or hexc,
                "textHexColorOverride": ovr.get("textHexColorOverride") or hexc,
                "boxHexColorOverride": hexc,
            },
            "links": links,
            "uid": t["uid"],
        }
        if t.get("subscene"):
            # additive-only (app's 'o' sub-scene link); the frozen web key
            # order above holds whenever the link is absent or empty.
            entry["subscene"] = str(t["subscene"])
        if t.get("time") is not None:
            # additive-only (video distill seek point, §6.14)
            entry["time"] = float(t["time"])
        if t.get("visible") is False:
            # additive-only (`h` hide/show, §6.21); emitted ONLY while hidden so
            # the frozen web topic shape stays byte-identical otherwise.
            entry["visible"] = False
        if t.get("locked"):
            # additive-only (Ctrl+K lock, §6.23); emitted ONLY while locked —
            # same byte-stability rule as the hidden flag above.
            entry["locked"] = True
        # additive-only knowledge fields (io/entity_meta); the frozen web key
        # order above holds while all three are absent / empty.
        notes = entity_meta.read_notes(t)
        if notes:
            entry["notes"] = notes
        tags = entity_meta.read_tags(t)
        if tags:
            entry["tags"] = tags
        docs = entity_meta.read_documents(t)
        if docs:
            entry["documents"] = docs
        topic_payload.append(entry)
    out = {
        "fillers": [{"gridPoint": c["gridPoint"], "colors": list(c["colors"]),
                     "cubes": [{"position": q["pos"], "scale": q["scale"],
                                "rotation": q.get("rot", [0, 0, 0])}
                               for q in c["cubes"]]}
                    for c in state.get("fillers", [])],
        "topics": topic_payload,
        "camera": {"position": _v(state["camera"]["position"]),
                   "rotation": _euler(state["camera"].get("rotation", (0, 0, 0)))},
        "target": {"position": _v(state.get("target", [0, 0, 0]))},
    }
    if state.get("assets"):
        out["assets"] = state["assets"]          # additive-only, web ignores it
    if state.get("video"):
        out["video"] = str(state["video"])       # additive-only: source video path
    if state.get("image_plane"):
        # additive-only, web ignores it: camera-parented PNG backdrop (§6.19)
        out["image_plane"] = norm_plane(state["image_plane"])
    if state.get("triggers"):
        # additive-only, web ignores it: scene trigger rules (§6.20)
        out["triggers"] = norm_triggers(state["triggers"])
    cv = norm_camera_view(state.get("camera_view"))
    if not camera_view_is_default(cv):
        # additive-only, web ignores it: persisted clip planes, focal length
        # (fov) and fog shaping — the Camera menu record (2026-12-26). Omitted
        # while everything sits on the defaults, so untouched files stay byte-
        # identical to pre-feature saves.
        out["camera_view"] = cv
    return out


def dump_scene(state: dict) -> str:
    return json.dumps(encode_scene(state), indent=4)

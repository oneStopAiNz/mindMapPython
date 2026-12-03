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
  * Additive-only extension: "assets": [...] (ignored by the web loader).
"""

from __future__ import annotations

import json
import math

BOX_Y_OFFSET = -20.0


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


# --------------------------------------------------------------------- decode
def decode_scene(d: dict) -> dict:
    """Normalizes a web-shaped scene.json into a runtime-friendly dict."""
    cam = d.get("camera", {})
    out = {
        "camera": {"position": _uv3(cam.get("position")),
                   "rotation": _ueuler(cam.get("rotation"))},
        "target": _uv3((d.get("target") or {}).get("position")),
        "topics": [], "links": [], "fillers": [], "assets": d.get("assets") or [],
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
            "overrides": {k: tb.get(k) for k in
                          ("boxHexColorOverride", "textHexColorOverride",
                           "lightHexColorOverride")},
            "text_position": _uv3((t.get("textMesh") or {}).get("position")),
        })
        for l in t.get("links", []) or []:
            out["links"].append({"parent": l.get("parent"), "child": l.get("child"),
                                 "helper": _uv3(l.get("helperPosition"))})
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
        topic_payload.append({
            "posList": [float(v) for v in t.get("spawn", t["pos"])],
            "colorList": [float(v) for v in t["color"]],
            "scaleList": [float(v) for v in t["scale"]],
            "message": t.get("message", ""),
            "addLight": not t.get("light_off", False),
            "textMesh": {"position": _v(tpos)},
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
        })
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
    return out


def dump_scene(state: dict) -> str:
    return json.dumps(encode_scene(state), indent=4)

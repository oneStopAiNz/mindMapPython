"""Runtime scene dict -> embedded viewer scene JSON.

One ``build_scene`` call turns the collect.py runtime state (topics/links/
fillers/assets + viewport flags) into the compact document the JS viewer
consumes. Heavy data (text meshes, GLB parts, splat texture packs, link
curves) is appended to the shared ``BinBuilder``; the JSON carries refs.
Everything the viewer
needs to PAINT and PICK is pre-derived here — effective component colours,
topic light list (24-cap, topics first, ready visible assets second, exactly
like ``Viewport._paint_topic_lights``), baked curves + arrow cones, healed +
seated asset AABBs — so the JS holds no scene math beyond camera/tween/splat
sort.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from mindmap.entities import TopicEntity
from mindmap.io.scene_json import component_colors
from mindmap.render.procedural import (arrow, box_edges, catmull, link_control)
from mindmap.spec_constants import TOPIC

from .bake import (AssetBaker, TextBaker, box_model, entity_text,
                   resolve_asset_nodes)

MAX_POINT_LIGHTS = 24         # viewport_paint uniform array size


def _f3(v) -> list:
    return [float(v[0]), float(v[1]), float(v[2])]


def _topic_payload(t: dict, tb: TextBaker, subkey) -> dict:
    ent = TopicEntity.of(dict(t))
    cols = component_colors(t)
    text_key, text_model = None, None
    if ent.has_text():
        text_key = tb.bake(ent.message())
        if text_key is not None:
            text_model = [float(v) for v in
                          np.asarray(ent.text_transform(), "f4").reshape(16)]
    return {
        "uid": t.get("uid"), "pos": _f3(t["pos"]),
        "rot": _f3(t.get("rot", (0, 0, 0))), "scale": _f3(t["scale"]),
        "boxY": float(t.get("_box_y", TOPIC.box_y_offset)),
        "model": _mat(box_model(t)),
        "message": str(t.get("message") or ""),
        "colors": {k: _f3(cols[k]) for k in ("light", "text", "box")},
        "lightOn": bool(ent.light_on()),
        "lightPos": _f3(ent.light_position()),
        "lightCol": _f3(ent.light_color()),
        "glitch": bool(t.get("glitch", False)),
        # Ctrl+K selection lock (§6.23): still painted, but mm-pick.js skips it
        "locked": bool(t.get("locked", False)),
        # knowledge fields (io/entity_meta) so the viewer card can show them
        "notes": list(t.get("notes") or []),
        "tags": list(t.get("tags") or []),
        "documents": list(t.get("documents") or []),
        "subKey": subkey,
        "textKey": text_key, "textModel": text_model,
    }


def _mat(m) -> list:
    return [float(v) for v in np.asarray(m, "f4").reshape(16)]


def _link_payloads(links, topics, bin_: BinBuilder) -> list:
    by_uid = {t["uid"]: t for t in topics}
    out = []
    for lk in links:
        a, b = by_uid.get(lk["a"]), by_uid.get(lk["b"])
        if a is None or b is None:
            continue                    # dangling link: not drawn, like the app
        pa = np.array([a["pos"][0], a["pos"][1] + float(a.get("_box_y", TOPIC.box_y_offset)),
                       a["pos"][2]], "f8")
        pb = np.array([b["pos"][0], b["pos"][1] + float(b.get("_box_y", TOPIC.box_y_offset)),
                       b["pos"][2]], "f8")
        ctrl = link_control(pa, pb, lk.get("helper"))
        pts = catmull(pa, ctrl, pb)
        line_pts = []
        for i in range(len(pts) - 1):
            line_pts.append(pts[i].tolist())
            line_pts.append(pts[i + 1].tolist())
        half = len(pts) // 2
        q = pts[half]
        direction = pts[min(half + 1, len(pts) - 1)] - q
        cone = arrow(direction, q, size=TOPIC.arrow_scale[0] * 0.9)
        bx = TOPIC.arrow_select_box
        edges = np.asarray(box_edges((bx, bx, bx)) + q, "f4").reshape(-1, 3)
        out.append({
            "a": lk["a"], "b": lk["b"],
            "pinned": lk.get("helper") is not None,
            "anchor": _f3(q),
            "curve": bin_.add_floats(line_pts),
            "cone": bin_.add_floats(cone),
            "edges": bin_.add_floats(edges),
        })
    return out


def _fillers_payload(fillers) -> list:
    out = []
    for c in fillers or []:
        cubes = []
        for q in c["cubes"]:
            p, s = q["pos"], q["scale"]
            r = q.get("rot", (0.0, 0.0, 0.0))
            cubes.append([float(p[0]), float(p[1]), float(p[2]),
                          float(r[0]), float(r[1]), float(r[2]),
                          float(s[0]), float(s[1]), float(s[2])])
        out.append({"colors": [float(v) for v in c["colors"]], "cubes": cubes})
    return out


def _asset_payloads(entries, baker: AssetBaker, scene_dir: Path,
                    tb: TextBaker, subkey_of, stats: dict) -> list:
    out = []
    nodes = resolve_asset_nodes(entries, baker, scene_dir)
    for node in nodes:
        if not node["visible"]:
            continue            # hidden in the app -> absent from the viewer
        text_key, text_model = entity_text(node, tb)
        cols = component_colors(node)
        out.append({
            "uid": node["uid"], "sha": node["sha"], "name": node["name"],
            "kind": node.get("kind") or "glb",
            "cullable": bool(node.get("cullable", True)),
            "effPos": _f3(node["effPos"]),
            "rot": _f3(node["transform"]["rotation"]),
            "scale": _f3(node["transform"]["scale"]),
            "center": _f3(node["center"]), "half": _f3(node["half"]),
            "tint": _f3(node["tint"]),
            # tone popup (b): [brightness, gamma, contrast, saturation] — the
            # JS tex/splat fragments drive u_tone from it (neutral all-1.0)
            "tone": [float(node.get(k, 1.0)) for k in
                     ("brightness", "gamma", "contrast", "saturation")],
            "message": node["message"],
            "subKey": subkey_of(node["subscene"]),
            "textKey": text_key, "textModel": text_model,
            "textColor": _f3(cols["text"]),
            "hasLight": bool(node["hasLight"]),
            "lightPos": _f3(node["lightPos"]), "lightCol": _f3(node["lightColor"]),
            "glitch": bool(node.get("glitch", False)),
            # Ctrl+K selection lock (§6.23): painted but mm-pick.js skips it
            "locked": bool(node.get("locked", False)),
            "notes": list(node.get("notes") or []),
            "tags": list(node.get("tags") or []),
            "documents": list(node.get("documents") or []),
        })
        stats["parts"] += len(baker.exported.get(node["sha"], {}).get("parts", []))
        if (node.get("kind") or "glb") == "splat":
            stats["splats"] += 1
    return out


def _light_payload(topics, assets) -> list:
    """Shared point-light pool, exact _paint_topic_lights order + cap."""
    lights = []
    for t in topics:
        if len(lights) >= MAX_POINT_LIGHTS:
            break
        if t["lightOn"]:
            lights.append({"pos": t["lightPos"], "col": t["lightCol"]})
    for a in assets:
        if len(lights) >= MAX_POINT_LIGHTS:
            break
        if a["hasLight"]:
            lights.append({"pos": a["lightPos"], "col": a["lightCol"]})
    return lights


def build_scene(rec: dict, runtime: dict, baker: AssetBaker, tb: TextBaker,
                subkey_of, stats: dict, default_dir=None) -> dict:
    """rec = library record (dir + name), runtime = collect.py state dict."""
    # hidden entities (h key, §6.21) drop out of the viewer: assets were always
    # skipped in _asset_payloads, topics the same rule here — no box, no label,
    # no point light. Their LINK curves still bake (runtime topics are passed
    # to _link_payloads directly): the app keeps drawing links to a hidden
    # topic, so the export does too.
    topics = [_topic_payload(t, tb, subkey_of(t.get("subscene")))
              for t in runtime["topics"] if t.get("visible", True)]
    links = _link_payloads(runtime["links"], runtime["topics"], baker.bin)
    assets = _asset_payloads(runtime["assets"], baker,
                             Path(rec["path"]).parent if rec.get("path")
                             else Path(default_dir or "."), tb, subkey_of, stats)
    fillers = _fillers_payload(runtime["fillers"])
    stats["topics"] += len(topics)
    stats["assets"] += len(assets)
    stats["fillerCubes"] += sum(len(c["cubes"]) for c in fillers)
    return {
        "name": Path(rec["path"]).name if rec.get("path") else rec["key"],
        "recreated": bool(rec.get("recreated")),
        "camera": {"position": [float(v) for v in runtime["camera"]["position"]],
                   "target": [float(v) for v in runtime["camera"]["target"]]},
        "marker": [float(v) for v in runtime.get("marker", (0.0, 0.0))],
        "topics": topics, "links": links, "fillers": fillers, "assets": assets,
        "lights": _light_payload(topics, assets),
    }

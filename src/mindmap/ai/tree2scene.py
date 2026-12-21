"""Distilled plan -> app runtime scene state (pure, Qt-free, deterministic).

The plan (mindmap.ai.distill.validate_plan output) becomes the same runtime
dict decode_scene()/load_state() work with, so it feeds encode_scene() and
lands in a web-compatible scene.json with no new keys. Topic craft follows the
session-mindmap skill's proven rules (helpers ported to mindmap.ai.topicbox):

  * every message is the title + note WORD-WRAPPED to stacked short lines, and
    the box is sized to FULLY BACKDROP that block (min per-role floors keep
    the hierarchy readable); the label anchors at the box-face centre and a
    textHexColorOverride keeps text legible against the dark neon world
  * sections fan out around the root in wedges whose ANGULAR SPAN and ring
    radius grow with subtree weight (leaf-proportional sectors, widening
    rings), so a dense long-form lecture no longer collapses onto itself
  * typed cross-links become CONNECTOR TOPICS: a small node labelled with the
    relation ("causes", "because", …) linked A -> connector -> B, so reasons,
    causalities, consequences and attributes ride the app's existing arrow
    machinery (no schema change, arrows stay draggable, undo works)
  * one placeholder GLB entry per section, parked just past the point ring,
    with a stable uuid5 so re-distilling the same video keeps entity identities
  * point-light budget granted SHALLOWEST-FIRST and the topic file stored
    breadth-first, so the viewport's fixed 24-entry pool awards its lights to
    exactly the topics this scene marked lit (root/sections/subsections;
    points/connectors never)

Layout is seeded (numpy default_rng): the same plan rebuilds identically,
which keeps save→reload diffs and re-runs honest.
"""

from __future__ import annotations

import colorsys
import math
import os
import re
import uuid
import zlib

from mindmap.ai import topicbox
from mindmap.ai.distill import RELATION_KEYS
from mindmap.io.scene_json import link_helper
from mindmap.spec_constants import TOPIC

_UID_NS = uuid.uuid5(uuid.NAMESPACE_URL, "mindmap-video-distill/v1")

# base ring increments; the actual radii grow with the map's leaf weight
R_SECTION, R_SUB, R_POINT = 320.0, 150.0, 108.0
RING_GROW = 12.0                  # extra radius per sqrt(total weight)
MAX_RING = 1150.0                 # world-radius clamp (far-clip-safe, as in the
                                  # session-mindmap skill's generated scenes)
PROP_PAD = 160.0                  # prop stubs park this far past the point ring
ROOT_Y, FLOOR_Y, Y_DROP = 120.0, 64.0, 12.0   # gentle per-depth descent

# minimum box per role (width, height, depth): text may grow a box beyond it
SCALES = {"root": [64.0, 128.0, 64.0], "section": [50.0, 100.0, 50.0],
          "sub": [42.0, 72.0, 42.0], "point": [34.0, 52.0, 34.0],
          "connector": [30.0, 38.0, 30.0]}

# reserved accents: relation connectors must read differently from any branch
RELATION_COLORS = {
    "causes": (1.0, 0.35, 0.25),
    "because": (0.30, 0.80, 0.70),
    "leads_to": (1.0, 0.75, 0.20),
    "contrasts_with": (0.75, 0.40, 1.00),
    "exemplifies": (0.45, 0.90, 0.40),
    "has_attribute": (0.40, 0.65, 1.00),
    "relates_to": (0.75, 0.75, 0.75),
}
RELATION_LABELS = {
    "causes": "causes", "because": "because", "leads_to": "leads to",
    "contrasts_with": "contrasts with", "exemplifies": "exemplifies",
    "has_attribute": "has attribute", "relates_to": "relates to",
}
LIGHT_BUDGET = 22                   # viewport carries ~24 point lights max
ROOT_COLOR = (0.92, 0.93, 0.96)


def _uid(subject: str, tag: str) -> str:
    return str(uuid.uuid5(_UID_NS, f"{subject}\0{tag}"))


def _hue(i: int, n: int) -> float:
    """Golden-angle spacing: neighbouring wedges are always far apart in hue,
    whatever the (clamped) section count."""
    return (0.58 + i * 0.3819660112501051) % 1.0


def _rgb(hue, sat, val):
    return list(colorsys.hsv_to_rgb(hue % 1.0, sat, val))


def _topic(subject, tag, role, pos, color, message, notes=(), tags=(),
           documents=()):
    """One runtime topic dict at `pos`: text-backed box, face-centred label,
    contrast override — the skill's craft, applied to any role. The knowledge
    fields (io/entity_meta) are written only when non-empty so untouched
    entities keep their exact shape."""
    from mindmap.io import entity_meta
    p = [float(v) for v in pos]
    floor = SCALES[role]
    t = {
        "uid": _uid(subject, tag),
        "pos": p, "spawn": list(p), "rot": [0.0, 0.0, 0.0],
        "scale": topicbox.box_scale(message, min_w=floor[0], min_h=floor[1],
                                    depth=floor[2]),
        "color": [float(c) for c in color], "message": message,
        "light_off": True,                        # set in the BFS lighting pass
        "light_intensity": float(TOPIC.light_intensity),
        "overrides": {"textHexColorOverride": topicbox.text_hexc(color)},
        # label pinned to the box-face centre so the sized box reads as a
        # backdrop (the codec default sits in the upper third)
        "text_position": [p[0], p[1] + TOPIC.box_y_offset, p[2]],
        "text_size": topicbox.text_size(message),
        "text_offset": [0.0, 0.0, 0.0], "text_rotation": [0.0, 0.0, 0.0],
    }
    entity_meta.write_notes(t, notes)
    entity_meta.write_tags(t, tags)
    entity_meta.write_documents(t, documents)
    return t


def scene_filename(subject: str) -> str:
    """analysis/<word_word_word>.json naming: 4-5 lower-case words joined by
    underscores, filesystem-safe (Windows rules, same spirit as subscene)."""
    words = [re.sub(r"[^\w-]+", "", w, flags=re.UNICODE).lower()
             for w in str(subject or "").split()][:5]
    stem = "_".join(w for w in words if w) or "video_mind_map"
    return f"{stem}.json"


def _rings(weight: int):
    """Ring radii for sections/subs/points: base spacing widened by the map's
    total leaf weight (more topics → more room), clamped inside the far-clip
    radius the skill's own scenes prove safe."""
    grow = RING_GROW * math.sqrt(max(weight, 1))
    r1 = min(MAX_RING - 2.0 * R_SUB, R_SECTION + grow)
    r2 = min(MAX_RING - R_POINT, r1 + R_SUB + grow)
    r3 = min(MAX_RING, r2 + R_POINT + grow)
    return r1, r2, r3


def _y(depth: int) -> float:
    """Gentle skill-style descent: the root crowns the fan, each depth steps
    down a little (floored so deep maps never tunnel under the grid)."""
    return ROOT_Y + Y_DROP if depth <= 0 else max(FLOOR_Y, ROOT_Y - Y_DROP * (depth - 1))


def _slots(weights, center: float, full: float) -> list:
    """Child slot angles: `full` arc around `center`, split into sectors
    proportional to each child's weight (a portal/leaf counts as one)."""
    tot = float(sum(weights)) or 1.0
    out, cur = [], center - full / 2.0
    for w in weights:
        share = full * w / tot
        out.append(cur + share / 2.0)
        cur += share
    return out


def _spread_no_overlap(topics, assets, root_uid: str) -> None:
    """Relax the freshly built fan until no two topic/prop footprints collide —
    the Re-Arrange Map collision engine (render/relayout.py footprint/_pack/
    _compact) reused WITHOUT its spring coordinates, so the wedge topology
    survives and the imported map needs no manual Ctrl+R pass. Root pins the
    centre; deeper (higher-rank, file is breadth-first) topics yield first."""
    from mindmap.render.relayout import (DEFAULT_GAP, _asset_extent, _compact,
                                         _pack, default_label_width, footprint)
    by = {t["uid"]: t for t in topics}
    rows = []
    for rank, t in enumerate(topics):
        rx, rz = footprint(t, default_label_width)
        rows.append([t["pos"][0], t["pos"][2], rx, rz,
                     0.0 if t["uid"] == root_uid else float(rank + 1),
                     t["uid"]])
    for i, a in enumerate(assets):
        p = (a.get("transform") or {}).get("position") or [0.0, 0.0, 0.0]
        ar = _asset_extent(a)
        rows.append([float(p[0]), float(p[2]), ar, ar,
                     float(len(topics) + 1000 + i),
                     ("asset", a["uid"], float(p[1]))])
    _pack(rows, DEFAULT_GAP, (0.0, 0.0))
    _compact(rows, DEFAULT_GAP, (0.0, 0.0))
    _pack(rows, DEFAULT_GAP, (0.0, 0.0))       # final no-overlap guarantee
    for it in rows:
        u = it[5]
        if isinstance(u, tuple):               # prop stub: keep its seated Y
            a = next(x for x in assets if x["uid"] == u[1])
            a["transform"]["position"] = [it[0], u[2], it[1]]
            continue
        t = by[u]
        dx, dz = it[0] - t["pos"][0], it[1] - t["pos"][2]
        t["pos"] = [it[0], t["pos"][1], it[1]]
        t["spawn"] = list(t["pos"])
        tp = t.get("text_position")
        if tp:
            # keep the persisted label anchor with its box (same rule as
            # app/viewport_relayout.rearrange_map)
            t["text_position"] = [tp[0] + dx, tp[1], tp[2] + dz]


def build_state(plan, *, seed: int = 0, subtitle: str = "", assets_dir: str = "assets",
                scene_dir: str | None = None, fillers: list | None = None,
                video: str = "", docs: list | None = None):
    """Return (runtime_state, counts). state matches the decode_scene shape;
    fillers defaults to the standard boot skyline; assets_dir/scene_dir only
    influence the stored asset file paths (posix, scene-relative). ``subtitle``
    is a second root-label line (e.g. the source video name). ``video`` is the
    source path stored scene-level for double-click seeking; ``docs`` are extra
    document references (e.g. the transcript/subtitle files) attached to the
    root topic's ``documents`` (io/entity_meta). Per-node ``t``
    seconds (from ai.timecode.attach_timestamps) become each topic's ``time``."""
    import numpy as np
    from mindmap.app.bootscene import boot_fillers

    subject = str(plan.get("subject") or "video map")
    sections = plan.get("sections") or []
    # process-independent seed (str hash is salted) so re-runs are identical
    rng = np.random.default_rng(seed or zlib.crc32(subject.encode("utf-8")))
    records, links, assets = [], [], []       # records: (depth, role, topic)
    by_tag, title_tag = {}, {}

    def add(depth, role, tag, color, title, note="", pos=None, time=None,
            name="", notes=(), tags=(), documents=()):
        t = _topic(subject, tag, role, pos or [0.0, 0.0, 0.0], color,
                   topicbox.message(title, note), notes=notes, tags=tags,
                   documents=documents)
        if time is not None:
            t["time"] = float(time)           # additive: double-click seeks here
        records.append((depth, role, t))
        by_tag[tag] = t
        if name:
            title_tag.setdefault(name.casefold(), tag)
        return t

    def sub_weight(sub):
        return 1 + len(sub.get("points") or [])

    sec_weight = [1 + sum(sub_weight(su) for su in (sec.get("subsections") or []))
                  for sec in sections] or [1]
    total_w = sum(sec_weight)
    r1, r2, r3 = _rings(total_w)

    # wedge spans: leaf-proportional sectors of the full circle, kept in plan
    # order and starting at the camera-facing -90° like the old fan
    sec_spans = [2.0 * math.pi * w / total_w for w in sec_weight]
    sec_angles, cursor = [], -math.pi / 2.0
    for sp in sec_spans:
        sec_angles.append(cursor + sp / 2.0)
        cursor += sp
    if len(sections) <= 1:
        sec_angles = [-math.pi / 2.0] * len(sections)

    root_docs = list(docs or [])
    if video and not any((d.get("file") or d.get("url")) == video
                         for d in root_docs if isinstance(d, dict)):
        root_docs.append({"name": str(video).replace("\\", "/").rsplit("/", 1)[-1],
                          "file": str(video).replace(os.sep, "/")})
    root_notes = [subtitle] if subtitle and subtitle != subject else []
    root = add(0, "root", "ROOT", ROOT_COLOR, subject, subtitle,
               [0.0, _y(0), 0.0], notes=root_notes, documents=root_docs)

    # tags: the relation kinds that touch each node — a section that "causes"
    # and "contrasts with" others wears both, so interlinking is visible offline
    kind_tags = {}
    for rel in plan.get("relations") or []:
        k = rel.get("kind") if rel.get("kind") in RELATION_KEYS else "relates_to"
        for end in (rel.get("from"), rel.get("to")):
            top = str(end).split(".")[0]
            kind_tags.setdefault(top, set()).add(k)

    for i, sec in enumerate(sections):
        ang, span = sec_angles[i], sec_spans[i]
        hue = _hue(i, len(sections))
        sec_id = str(sec["id"]).split(".")[0]
        sec_notes = [sec["summary"]] if sec.get("summary") else []
        sec_t = add(1, "section", sec["id"], _rgb(hue, 0.60, 0.95),
                    sec["title"], sec.get("summary", ""),
                    [r1 * math.cos(ang), _y(1), r1 * math.sin(ang)],
                    time=sec.get("t"), name=sec["title"],
                    notes=sec_notes, tags=sorted(kind_tags.get(sec_id, ())))
        links.append({"a": root["uid"], "b": sec_t["uid"], "helper": None})
        subs = sec.get("subsections") or []
        sub_ws = [sub_weight(su) for su in subs]
        # the section's own weight stays as breathing room inside its wedge
        arc = span * (sec_weight[i] - 1) / max(sec_weight[i], 1)
        sub_angles = _slots(sub_ws, ang, arc)
        for j, sub in enumerate(subs):
            ang_s = sub_angles[j]
            share = arc * sub_ws[j] / (sum(sub_ws) or 1)
            sub_t = add(2, "sub", sub["id"], _rgb(hue, 0.66, 0.74),
                        sub["title"], sub.get("note") or "",
                        [r2 * math.cos(ang_s), _y(2), r2 * math.sin(ang_s)],
                        time=sub.get("t"), name=sub["title"],
                        notes=[sub["note"]] if sub.get("note") else [],
                        tags=sorted(kind_tags.get(sec_id, ())))
            links.append({"a": sec_t["uid"], "b": sub_t["uid"], "helper": None})
            pts = sub.get("points") or []
            p_arc = share * (sub_ws[j] - 1) / max(sub_ws[j], 1)
            for q, pt in enumerate(pts):
                ang_p = ang_s - p_arc / 2.0 + p_arc * (q + 0.5) / max(len(pts), 1)
                note = pt.get("note") if pt.get("note") != pt.get("title") else ""
                pt_t = add(3, "point", pt["id"], _rgb(hue, 0.70, 0.58),
                           pt["title"], note,
                           [r3 * math.cos(ang_p), _y(3), r3 * math.sin(ang_p)],
                           time=pt.get("t"), name=pt["title"],
                           notes=[note] if note else [],
                           tags=sorted(kind_tags.get(str(pt["id"]),
                                                     kind_tags.get(sec_id, ()))))
                links.append({"a": sub_t["uid"], "b": pt_t["uid"],
                              "helper": None})
        prop = sec.get("prop") or {}
        if prop.get("name"):
            from mindmap.ai.stubglb import slugify
            slug = slugify(prop["name"])
            glb = os.path.join(assets_dir, slug + ".glb")
            if scene_dir:
                glb = os.path.relpath(glb, scene_dir)
            pr = r3 + PROP_PAD
            assets.append({
                "uid": _uid(subject, f"ASSET:{slug}"),
                "file": str(glb).replace(os.sep, "/"),
                "name": slug, "kind": "glb",
                "transform": {
                    "position": [pr * math.cos(ang), 0.0, pr * math.sin(ang)],
                    "rotation": [0.0, 0.0, 0.0], "scale": [90.0, 90.0, 90.0]},
                "visible": True, "cullable": True,
                "message": prop["name"], "has_light": False, "light_off": False,
                "brightness": 1.0, "text_size": 0.8, "color": _rgb(hue, 0.30, 0.85),
                # the text-to-3D prompt travels as a note (io/entity_meta):
                # regenerate the real model later straight from the asset
                "notes": [prop["prompt"]] if prop.get("prompt") else [],
            })

    # typed cross-links: relation connectors ride the chord, raised like arrows
    def resolve(ref):
        if ref is None:
            return None
        if ref in by_tag:
            return by_tag[ref]
        return by_tag.get(title_tag.get(str(ref).strip().casefold(), ""))

    for r_i, rel in enumerate(plan.get("relations") or []):
        a, b = resolve(rel.get("from")), resolve(rel.get("to"))
        if a is None or b is None or a is b:
            continue
        kind = rel.get("kind") if rel.get("kind") in RELATION_KEYS else "relates_to"
        jitter = rng.uniform(-18.0, 18.0, size=2)
        mid = link_helper(a["pos"], b["pos"], TOPIC.link_mid_raise)
        pos = [mid[0] + float(jitter[0]), max(a["pos"][1], b["pos"][1]) + 52.0,
               mid[2] + float(jitter[1])]
        conn = add(2, "connector", f"REL{r_i}", RELATION_COLORS[kind],
                   RELATION_LABELS[kind], rel.get("note", ""), pos)
        links.append({"a": a["uid"], "b": conn["uid"], "helper": None})
        links.append({"a": conn["uid"], "b": b["uid"], "helper": None})

    # lights: grant shallowest-first (stable sort keeps spec order within a
    # depth) and store topics breadth-first so the viewport pool — which
    # serves its 24 slots to the first lit topics in file order — agrees
    records.sort(key=lambda rec: rec[0])
    topics, lit_left = [], LIGHT_BUDGET
    for _depth, role, t in records:
        if role in ("root", "section", "sub") and lit_left > 0:
            t["light_off"] = False
            lit_left -= 1
        topics.append(t)

    # skill rule: the map must READ without a hand pass — relax the fan until
    # every box and prop has its own ground (footprint-true, relayout engine)
    _spread_no_overlap(topics, assets, root["uid"])

    far = 320.0
    for t in topics:
        far = max(far, math.hypot(t["pos"][0], t["pos"][2]))
    for a in assets:
        p = a["transform"]["position"]
        far = max(far, math.hypot(float(p[0]), float(p[2])))
    state = {
        "camera": {"position": [0.0, max(220.0, far * 0.55),
                                -max(400.0, min(1150.0, far + 350.0))],
                   "rotation": [0.0, 0.0, 0.0]},
        "target": [0.0, 70.0, 0.0],
        "topics": topics, "links": links,
        "fillers": fillers if fillers is not None else boot_fillers(rng=rng),
        "assets": assets,
    }
    if video:
        state["video"] = str(video).replace(os.sep, "/")
    counts = {"topics": len(topics), "links": len(links), "assets": len(assets),
              "sections": max(len(sections), 1),
              "lights": LIGHT_BUDGET - max(lit_left, 0)}
    return state, counts


def scene_document(plan, **kw) -> dict:
    """build_state straight through the codec — the exact web-compatible
    scene.json document (top-level keys: fillers, topics, camera, target, and
    the additive assets list). No custom keys are injected."""
    from mindmap.io.scene_json import encode_scene
    state, _counts = build_state(plan, **kw)
    return encode_scene(state)

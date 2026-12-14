"""Distilled plan -> app runtime scene state (pure, Qt-free, deterministic).

The plan (mindmap.ai.distill.validate_plan output) becomes the same runtime
dict decode_scene()/load_state() work with, so it feeds encode_scene() and
lands in a web-compatible scene.json with no new keys:

  * sections fan out around the root on one ring; subsections and points
    continue the wedge outward — related topics sit next to each other
  * typed cross-links become CONNECTOR TOPICS: a small node labelled with the
    relation ("causes", "because", …) linked A -> connector -> B, so reasons,
    causalities, consequences and attributes ride the app's existing arrow
    machinery (no schema change, arrows stay draggable, undo works)
  * one placeholder GLB entry per section, placed outside its wedge, with a
    stable uuid5 so re-distilling the same video keeps entity identities
  * point-light budget respected: the viewport carries ~24 per-frame lights,
    so root/sections/subsections get them first, points/connectors never do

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

from mindmap.ai.distill import RELATION_KEYS
from mindmap.io.scene_json import link_helper
from mindmap.spec_constants import TOPIC

_UID_NS = uuid.uuid5(uuid.NAMESPACE_URL, "mindmap-video-distill/v1")

R_SECTION, R_SUB, R_POINT = 320.0, 150.0, 108.0

SCALES = {"root": [64.0, 128.0, 64.0], "section": [50.0, 100.0, 50.0],
          "sub": [42.0, 72.0, 42.0], "point": [34.0, 52.0, 34.0],
          "connector": [30.0, 38.0, 30.0]}
TEXT_SIZE = {"root": 1.15, "section": 1.0, "sub": 0.85, "point": 0.72,
             "connector": 0.66}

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


def _topic(subject, tag, role, pos, color, message, light_off=False, time=None):
    p = [float(v) for v in pos]
    t = {
        "uid": _uid(subject, tag),
        "pos": p, "spawn": list(p), "rot": [0.0, 0.0, 0.0],
        "scale": [float(v) for v in SCALES[role]],
        "color": [float(c) for c in color], "message": message,
        "light_off": bool(light_off),
        "light_intensity": float(TOPIC.light_intensity),
        "overrides": {},
        "text_position": [p[0], p[1] + TOPIC.box_y_offset
                          + 0.16 * SCALES[role][1], p[2]],
        "text_size": TEXT_SIZE[role],
        "text_offset": [0.0, 0.0, 0.0], "text_rotation": [0.0, 0.0, 0.0],
    }
    if time is not None:
        t["time"] = float(time)                 # additive: double-click seeks here
    return t


def scene_filename(subject: str) -> str:
    """analysis/<word_word_word>.json naming: 4-5 lower-case words joined by
    underscores, filesystem-safe (Windows rules, same spirit as subscene)."""
    words = [re.sub(r"[^\w-]+", "", w, flags=re.UNICODE).lower()
             for w in str(subject or "").split()][:5]
    stem = "_".join(w for w in words if w) or "video_mind_map"
    return f"{stem}.json"


def build_state(plan, *, seed: int = 0, subtitle: str = "", assets_dir: str = "assets",
                scene_dir: str | None = None, fillers: list | None = None,
                video: str = ""):
    """Return (runtime_state, counts). state matches the decode_scene shape;
    fillers defaults to the standard boot skyline; assets_dir/scene_dir only
    influence the stored asset file paths (posix, scene-relative). ``subtitle``
    is a second root-label line (e.g. the source video name). ``video`` is the
    source path stored scene-level for double-click seeking. Per-node ``t``
    seconds (from ai.timecode.attach_timestamps) become each topic's ``time``."""
    import numpy as np
    from mindmap.app.bootscene import boot_fillers

    subject = str(plan.get("subject") or "video map")
    sections = plan.get("sections") or []
    # process-independent seed (str hash is salted) so re-runs are identical
    rng = np.random.default_rng(seed or zlib.crc32(subject.encode("utf-8")))
    topics, links, assets = [], [], []
    by_tag, title_tag, lights_left = {}, {}, LIGHT_BUDGET

    def take(role, tag, pos, color, message, title="", time=None):
        nonlocal lights_left
        light_off = lights_left <= 0 if role in ("root", "section", "sub") else True
        if not light_off:
            lights_left -= 1
        t = _topic(subject, tag, role, pos, color, message, light_off=light_off,
                   time=time)
        topics.append(t)
        by_tag[tag] = t
        if title:
            title_tag.setdefault(title.casefold(), tag)
        return t

    root_msg = subject + (f"\n{subtitle}" if subtitle else "")
    root = take("root", "ROOT", [0.0, 70.0, 0.0], ROOT_COLOR, root_msg)
    n = max(len(sections), 1)
    for i, sec in enumerate(sections):
        ang = math.radians(-90.0 + i * 360.0 / n)
        sx, sz = R_SECTION * math.cos(ang), R_SECTION * math.sin(ang)
        hue = _hue(i, n)
        msg = sec["title"] + (f"\n{sec['summary']}" if sec.get("summary") else "")
        sec_t = take("section", sec["id"], [sx, 62.0, sz],
                     _rgb(hue, 0.60, 0.95), msg, title=sec["title"],
                     time=sec.get("t"))
        links.append({"a": root["uid"], "b": sec_t["uid"], "helper": None})
        m = max(len(sec["subsections"]), 1)
        for j, sub in enumerate(sec["subsections"]):
            off = (j - (m - 1) / 2.0) * 0.62
            ang_s = ang + off
            px = sx + R_SUB * math.cos(ang_s)
            pz = sz + R_SUB * math.sin(ang_s)
            sub_t = take("sub", sub["id"], [px, 54.0, pz],
                         _rgb(hue, 0.66, 0.74), sub["title"], title=sub["title"],
                         time=sub.get("t"))
            links.append({"a": sec_t["uid"], "b": sub_t["uid"], "helper": None})
            k = max(len(sub["points"]), 1)
            for q, pt in enumerate(sub["points"]):
                off_p = (q - (k - 1) / 2.0) * 0.34
                ppx = px + R_POINT * math.cos(ang_s + off_p)
                ppz = pz + R_POINT * math.sin(ang_s + off_p)
                note = f"\n{pt['note']}" if pt.get("note") else ""
                pt_t = take("point", pt["id"], [ppx, 48.0, ppz],
                            _rgb(hue, 0.70, 0.58), pt["title"] + note,
                            title=pt["title"], time=pt.get("t"))
                links.append({"a": sub_t["uid"], "b": pt_t["uid"],
                              "helper": None})
        prop = sec.get("prop") or {}
        if prop.get("name"):
            from mindmap.ai.stubglb import slugify
            slug = slugify(prop["name"])
            glb = os.path.join(assets_dir, slug + ".glb")
            if scene_dir:
                glb = os.path.relpath(glb, scene_dir)
            assets.append({
                "uid": _uid(subject, f"ASSET:{slug}"),
                "file": str(glb).replace(os.sep, "/"),
                "name": slug, "kind": "glb",
                "transform": {
                    "position": [(R_SECTION + 225.0) * math.cos(ang), 0.0,
                                 (R_SECTION + 225.0) * math.sin(ang)],
                    "rotation": [0.0, 0.0, 0.0], "scale": [90.0, 90.0, 90.0]},
                "visible": True, "cullable": True,
                "message": prop["name"], "has_light": False, "light_off": False,
                "brightness": 1.0, "text_size": 0.8, "color": _rgb(hue, 0.30, 0.85),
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
        note = f"\n{rel['note']}" if rel.get("note") else ""
        conn = take("connector", f"REL{r_i}", pos, RELATION_COLORS[kind],
                    RELATION_LABELS[kind] + note)
        links.append({"a": a["uid"], "b": conn["uid"], "helper": None})
        links.append({"a": conn["uid"], "b": b["uid"], "helper": None})

    state = {
        "camera": {"position": [0.0, 380.0, -560.0], "rotation": [0.0, 0.0, 0.0]},
        "target": [0.0, 40.0, 0.0],
        "topics": topics, "links": links,
        "fillers": fillers if fillers is not None else boot_fillers(rng=rng),
        "assets": assets,
    }
    if video:
        state["video"] = str(video).replace(os.sep, "/")
    counts = {"topics": len(topics), "links": len(links), "assets": len(assets),
              "sections": n, "lights": LIGHT_BUDGET - max(lights_left, 0)}
    return state, counts


def scene_document(plan, **kw) -> dict:
    """build_state straight through the codec — the exact web-compatible
    scene.json document (top-level keys: fillers, topics, camera, target, and
    the additive assets list). No custom keys are injected."""
    from mindmap.io.scene_json import encode_scene
    state, _counts = build_state(plan, **kw)
    return encode_scene(state)

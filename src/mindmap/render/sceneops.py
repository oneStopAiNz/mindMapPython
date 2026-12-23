"""Pure scene operations: camera pose history, child-link tour, placement markers.

Faithful ports of the web handler snippets (docs/parity-spec.md §4 & §7) —
kept GL-free and Qt-free so they can be unit-tested directly. Also hosts the
two gizmo-target adapters, LinkHelperAdapter (draggable link arrow anchor) and
TransformAdapter (asset node), keeping gizmo.py under the size cap.
"""

from __future__ import annotations

import numpy as np

from mindmap.spec_constants import TOPIC


class TransformAdapter:
    """Dict-style view of an asset node's {'transform': {position, rotation,
    scale}} so the gizmo's pos/rot/scale protocol works unmodified."""

    __slots__ = ("_node",)

    def __init__(self, node):
        self._node = node

    def _tr(self):
        return self._node["transform"]

    def __getitem__(self, k):
        tr = self._tr()
        if k == "pos":
            return list(tr["position"])
        if k == "rot":
            return list(tr["rotation"])
        if k == "scale":
            return list(tr["scale"])
        if k == "_box_y":
            return 0.0
        raise KeyError(k)

    def __setitem__(self, k, v):
        tr = self._tr()
        vals = [float(x) for x in v]
        if k == "pos":
            tr["position"] = vals
        elif k == "rot":
            tr["rotation"] = vals
        elif k == "scale":
            tr["scale"] = vals
        else:
            raise KeyError(k)

    def get(self, k, default=None):
        try:
            return self[k]
        except KeyError:
            return default


class LinkHelperAdapter:
    """Gizmo-target view of a link's arrow so the pos/rot/scale protocol drags
    it (mirrors render.gizmo.TransformAdapter for asset nodes). The gizmo and
    the arrow work in ANCHOR space — the point on the visible curve — while
    link["helper"] stores the web-semantics curve CONTROL; `anchor`/`pin`
    callbacks (viewport._link_anchor / _pin_link_anchor) translate between the
    two, so dragging the arrow 1:1 moves the curve's midpoint and the arrow
    stays snapped to the line. rot/scale writes are DISCARDED — an arrow has
    no orientation or size of its own (it aims along the curve)."""

    __slots__ = ("_anchor", "_pin")

    def __init__(self, lk, anchor, pin):
        self._anchor = anchor          # () -> current anchor point [x, y, z]
        self._pin = pin                # (point) -> store control for that anchor

    def __getitem__(self, k):
        if k == "pos":
            return list(map(float, self._anchor()))
        if k == "rot":
            return [0.0, 0.0, 0.0]
        if k == "scale":
            return [TOPIC.arrow_select_box] * 3
        if k == "_box_y":          # anchor IS the gizmo center (no topic offset)
            return 0.0
        raise KeyError(k)

    def __setitem__(self, k, v):
        if k == "pos":
            self._pin(v)
        elif k not in ("rot", "scale"):
            raise KeyError(k)     # rot/scale: read-only defaults, writes dropped

    def get(self, k, default=None):
        try:
            return self[k]
        except KeyError:
            return default


class ZoneAdapter:
    """Gizmo-target view of a scene TRIGGER ZONE rule (§6.20): `pos` = the
    bbox CENTER, `scale` = the full edge SIZES (min<max kept, clamped to
    MIN_EXTENT), `rot` reads zero and writes are DISCARDED (an AABB has no
    orientation). bbox min/max lists are mutated IN PLACE, so the aliases the
    scene list (viewport.triggers) and the running TriggerEngine hold see
    every gizmo drag live — no re-arm, no state reset, the preview box follows
    the handle because paint re-reads the same arrays."""

    __slots__ = ("_rule",)
    MIN_EXTENT = 0.2

    def __init__(self, rule):
        self._rule = rule

    def _bb(self):
        bb = (self._rule.get("on") or {}).get("bbox") or {}
        lo, hi = bb.get("min"), bb.get("max")
        if not (isinstance(lo, list) and isinstance(hi, list)
                and len(lo) == 3 and len(hi) == 3):
            raise KeyError("zone rule has no usable bbox")
        return lo, hi

    def __getitem__(self, k):
        if k == "pos":
            lo, hi = self._bb()
            return [(lo[i] + hi[i]) / 2.0 for i in range(3)]
        if k == "rot":
            return [0.0, 0.0, 0.0]
        if k == "scale":
            lo, hi = self._bb()
            return [max(self.MIN_EXTENT, hi[i] - lo[i]) for i in range(3)]
        if k == "_box_y":          # the center IS the gizmo origin
            return 0.0
        raise KeyError(k)

    def __setitem__(self, k, v):
        if k == "rot":
            return                 # orientation discarded — still an AABB
        lo, hi = self._bb()
        vals = [float(x) for x in v]
        if k == "pos":             # translate: rigid move, size preserved
            size = [hi[i] - lo[i] for i in range(3)]
            for i in range(3):
                lo[i] = vals[i] - size[i] / 2.0
                hi[i] = vals[i] + size[i] / 2.0
        elif k == "scale":         # resize about the centre, min extent held
            c = [(lo[i] + hi[i]) / 2.0 for i in range(3)]
            for i in range(3):
                s = max(self.MIN_EXTENT, vals[i])
                lo[i] = c[i] - s / 2.0
                hi[i] = c[i] + s / 2.0
        else:
            raise KeyError(k)

    def get(self, k, default=None):
        try:
            return self[k]
        except (KeyError, TypeError):
            return default


class PoseHistory:
    """cameraPoses[] + cameraPoseIndex in the web app (index starts at 1, list
    starts empty; pushes happen on focus 'f' and double-click fly-to).

    Web quirks §7.1/D4 extended: the web's index drifts past the list end by
    one on every push, so the FIRST '[' press yields undefined (crash) even
    with poses recorded. We clamp to the newest valid entry — the behavior the
    web clearly intended.
    """

    def __init__(self):
        self.poses: list[tuple] = []
        self.index = 1

    def push(self, pose):
        self.poses.append(tuple(pose))
        self.index += 1

    def prev(self):
        if not self.poses:
            return None
        self.index -= 1
        if self.index < 0:
            self.index = len(self.poses) - 1
        if self.index >= len(self.poses):          # D4-complete clamp (web: crash)
            self.index = len(self.poses) - 1
        return self.poses[self.index]

    def next(self):
        if not self.poses:
            return None
        self.index += 1
        if self.index >= len(self.poses):
            self.index = 0
        if self.index >= len(self.poses):          # single-pose edge
            self.index = len(self.poses) - 1
        return self.poses[self.index]


def tour_step(child_idx: int, last_key: str | None, direction: str, n_links: int):
    """PageDown/PageUp child tour, replicated exactly including the double
    advance after a direction change (spec §7.2, decision D3: reproduce).

    Returns (fly_index, new_child_idx, new_last_key); fly_index None -> no links.
    """
    if n_links <= 0:
        return None, child_idx, last_key
    idx = child_idx
    if direction == "down":
        if last_key == "up":
            idx -= 1
        idx -= 1
        if idx < 0:
            idx = n_links - 1
        return idx, idx, "down"
    # up
    if last_key == "down":
        idx += 1
    if idx >= n_links:
        idx = 0
    fly = idx
    idx += 1                      # the quirk: extra advance AFTER flying
    return fly, idx, "up"


def ground_plane_hit(ray_o, ray_d, plane_y: float = 0.5):
    """Ray vs horizontal plane (web: axisHelper moves to hit.y+0.5)."""
    o = np.asarray(ray_o, "f8")
    d = np.asarray(ray_d, "f8")
    if abs(d[1]) < 1e-9:
        return None
    t = (plane_y - o[1]) / d[1]
    if t <= 0:
        return None
    p = o + d * t
    return (float(p[0]), float(p[1]), float(p[2]))


def resolve_place(pos, marker) -> list:
    """uiAddTopic quirk (spec §7.5): x==0 or z==0 -> axis-marker coordinate."""
    out = list(pos)
    if out[0] == 0:
        out[0] = marker[0]
    if out[2] == 0:
        out[2] = marker[1]
    return out


def place_at_marker(pos, marker, marker_y, floats) -> list:
    """Add Topic placement: x/z resolve through the axis marker (§7.5); when
    the helper is FLOATED mid-air onto a splat face (walk-mode splat pivot,
    axis_marker_floats) the topic's y follows the helper height too, so the
    topic lands WHERE the axis helper is. On the ground the default y stays."""
    out = resolve_place(pos, marker)
    if floats:
        out[1] = float(marker_y)
    return out


# ---------------------------------------------------------------- filler codec
def fillers_to_json(clusters) -> list:
    """Serialize filler clusters into the web scene.json `fillers` shape."""
    return [{"gridPoint": c["gridPoint"], "colors": list(c["colors"]),
             "cubes": [{"position": list(q["pos"]), "rotation": list(q.get("rot", (0, 0, 0))),
                        "scale": list(q["scale"])} for q in c["cubes"]]}
            for c in clusters]


def fillers_from_json(fl) -> list:
    """Parse web-shaped fillers back into runtime cluster dicts."""
    out = []
    for c in fl or []:
        cubes = [{"pos": [float(v) for v in q["position"]],
                  "scale": [float(v) for v in q["scale"]],
                  "rot": [float(v) for v in q.get("rotation", (0, 0, 0))],
                  "_box_y": 0.0} for q in c.get("cubes", [])]
        out.append({"gridPoint": float(c.get("gridPoint", 0.0)),
                    "colors": tuple(float(x) for x in c.get("colors", (0.73, 0.73, 0.73))),
                    "cubes": cubes})
    return out

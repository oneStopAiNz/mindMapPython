"""Selection + ray-picking for the viewport (topics, filler cubes, GLB assets,
link arrow anchors).

Split out of app/viewport.py; composed into Viewport. The web original
raycasts every scene child, so pick() mirrors that: nearest AABB hit across
topics, filler cubes and asset nodes wins — EXCEPT for splat assets, whose
coarse robust AABB may swallow intersecting topics (see pick()). App
extension: link arrows are selectable too (sphere test around each curve
anchor), so they can be dragged with the gizmo to bend their curve.
"""

from __future__ import annotations

import math

import numpy as np

from mindmap.entities import read_locked
from mindmap.render.gizmo import TransformAdapter
from mindmap.render.matrix import look_at, perspective
from mindmap.render.procedural import anchor_to_control, link_anchor
from mindmap.render.sceneops import LinkHelperAdapter, ZoneAdapter
from mindmap.spec_constants import TOPIC


class PickMixin:
    """Viewport ray-picking; needs self.camera, self.topics/fillers/asset_nodes."""

    # ------------------------------------------------------------------ selection
    def _set_selection(self, kind, obj, uid=None, filler=None, adapter=None):
        self._sel = {"kind": kind, "uid": uid, "obj": obj, "filler": filler,
                     "adapter": adapter}
        self.selected_uid = uid
        # (the old _edges_scale/_edge_model_pos wireframe bookkeeping is gone —
        # selection visuals are computed live by OutlineMixin/_paint_link_overlay)
        gizmo_target = adapter if adapter is not None else obj
        self.gizmo.attach(gizmo_target)
        # getattr: bare PickMixin stubs (tests) may not carry the 'q' flag
        self.gizmo.visible = (self.select_mode and gizmo_target is not None
                              and not getattr(self, "pure_select", False))
        self.update()
        # getattr: bare PickMixin stubs (tests) have no signal object
        sig = getattr(self, "selection_changed", None)
        if sig is not None:
            sig.emit()

    def _topic(self, uid):
        return next((t for t in self.topics if t["uid"] == uid), None)

    def _link_box_pair(self, lk):
        """Box-space endpoints of the link's chord, or None if a topic is gone."""
        a = self._topic(lk["a"]); b = self._topic(lk["b"])
        if not a or not b:
            return None
        oy = TOPIC.box_y_offset
        pa = np.array([a["pos"][0], a["pos"][1] + oy, a["pos"][2]], "f8")
        pb = np.array([b["pos"][0], b["pos"][1] + oy, b["pos"][2]], "f8")
        return pa, pb

    def _link_anchor(self, lk):
        """World point the arrow sits ON: the curve midpoint derived from the
        stored control (or the auto chord midpoint + raise). Follows its
        topics in both states, so arrow and line never drift apart."""
        pp = self._link_box_pair(lk)
        if pp is None:
            h = lk.get("helper")
            return np.array(h if h is not None else (0.0, 0.0, 0.0), "f8")
        return link_anchor(pp[0], pp[1], lk.get("helper"))

    def _pin_link_anchor(self, lk, point):
        """Store the curve CONTROL whose midpoint is `point` (arrow drag):
        C = 2M - chord-mid, so the visible curve keeps passing through the
        arrow at exactly where the user dropped it."""
        pp = self._link_box_pair(lk)
        if pp is None:
            lk["helper"] = [float(v) for v in point]
            return
        lk["helper"] = [float(v) for v in anchor_to_control(point, pp[0], pp[1])]

    def _link_adapter(self, lk):
        return LinkHelperAdapter(lk, lambda: self._link_anchor(lk),
                                 lambda p: self._pin_link_anchor(lk, p))

    # ------------------------------------------------------------------ picking
    def _ray(self, x, y):
        w, h = max(self.width(), 1), max(self.height(), 1)
        # same live clip planes + focal length as paintGL, so picks match what is rendered
        proj = perspective(self.camera.fov, w / h, self.camera.near, self.camera.far)
        view = look_at(self.camera.position(), self.camera.target)
        inv = np.linalg.inv(proj @ view)
        nx, ny = x / w * 2 - 1, 1 - y / h * 2
        p0 = inv @ np.array([nx, ny, -1.0, 1.0], "f8")
        p1 = inv @ np.array([nx, ny, 1.0, 1.0], "f8")
        o = (p0 / p0[3])[:3]
        d = (p1 / p1[3])[:3] - o
        n = np.linalg.norm(d)
        return o, (d / n if n > 1e-12 else d)

    @staticmethod
    def _slab_pair(o, d, mn, mx):
        """Vectorized ray-vs-AABB slab test returning BOTH crossings.
        mn/mx (n,3) -> (entry, exit) arrays of t; entry inf = miss, exit inf
        = the ray never leaves the box (origin inside / parallel escape)."""
        o = np.asarray(o, "f8")
        d = np.asarray(d, "f8")
        tmin = np.full(len(mn), -np.inf)
        tmax = np.full(len(mn), np.inf)
        for i in range(3):
            di = d[i]
            with np.errstate(divide="ignore", invalid="ignore"):
                ta = (mn[:, i] - o[i]) / di
                tb = (mx[:, i] - o[i]) / di
            small = np.minimum(ta, tb)
            big = np.maximum(ta, tb)
            degenerate = abs(di) < 1e-12
            inside = (mn[:, i] <= o[i]) & (o[i] <= mx[:, i])
            small = np.where(degenerate, np.where(inside, -np.inf, np.inf), small)
            big = np.where(degenerate, np.where(inside, np.inf, -np.inf), big)
            tmin = np.maximum(tmin, small)
            tmax = np.minimum(tmax, big)
        hit = tmax >= np.maximum(tmin, 0.0)
        return (np.where(hit, np.maximum(tmin, 0.0), np.inf),
                np.where(hit, tmax, np.inf))

    @classmethod
    def _slabs(cls, o, d, mn, mx):
        """Vectorized ray-vs-AABB slab test. mn/mx (n,3) -> array of hit t (inf = miss)."""
        return cls._slab_pair(o, d, mn, mx)[0]

    @staticmethod
    def _ray_sphere(o, d, c, r):
        """Ray-vs-sphere entry t (inf = miss); d must be normalized."""
        oc = np.asarray(o, "f8") - np.asarray(c, "f8")
        d = np.asarray(d, "f8")
        b = float(oc @ d)
        k = float(oc @ oc) - r * r
        disc = b * b - k
        if disc < 0.0:
            return np.inf
        s = math.sqrt(disc)
        t = -b - s
        return t if t >= 0.0 else (-b + s if -b + s >= 0.0 else np.inf)

    @staticmethod
    def _splat_box_winner(boxes):
        """Box-only choice among overlapping splats ``(t0, t1, node)``: the
        nearest entry, unless a SMALLER box starts inside it. An environment
        capture encloses the eye (entry 0) and would otherwise beat every
        object standing in it."""
        best = None
        for b in sorted(boxes, key=lambda b: b[0]):
            if best is None or (b[0] <= best[1] and np.prod(b[2]["half"])
                                < np.prod(best[2]["half"])):
                best = b
        return best[2]

    def pick(self, x, y, precise=False):
        """Nearest selectable — topics, filler cubes AND link arrows (the web
        raycasts scene children). Returns ('topic', uid) / ('filler', (ci, idx))
        / ('asset', node) / ('link', link-dict) / None. Hidden (`h`) and locked
        (Ctrl+K, §6.23) entities are skipped here; the outliner selects through
        `_select_at` directly, so a locked row stays reachable.

        Splat exception (app extension, 2026-12-20): a splat asset is a point
        cloud and its pick box is only the coarse robust AABB around it. Pure
        nearest-entry made every topic/GLB asset intersecting a cluster
        unclickable — the box's front face always beat them. A splat box now
        only wins when it FULLY occludes the nearest non-splat hit (that hit's
        t lies behind the box's EXIT); a hit embedded in the volume keeps its
        selection. Splats stay click-selectable on empty sky, and the outliner
        and walk-mode Ctrl+click paths are untouched. Between topics, fillers,
        GLB assets and link arrows the old nearest rule stands.

        Splat vs splat (2026-12-25): boxes overlap by nature (an object inside
        a captured room), so ``precise`` — every click — asks the Gaussians
        which asset is really in front (SplatPickMixin._splat_front). Hover
        calls this per mouse move and stays on the cheap box rule."""
        o, d = self._ray(x, y)
        best, best_t = None, 1e18
        for t in self.topics:
            if not t.get("visible", True):
                continue       # hidden by h (§6.21) — the outliner row is the
                               # only route back to an invisible entity
            if read_locked(t):
                continue       # Ctrl+K lock (§6.23) — clicks fall through; the
                               # outliner row stays the selection route
            oy = t.get("_box_y", TOPIC.box_y_offset)
            ctr = np.array([[t["pos"][0], t["pos"][1] + oy, t["pos"][2]]])
            half = np.array(t["scale"], "f8")[None, :] * 0.5
            tn = float(self._slabs(o, d, ctr - half, ctr + half)[0])
            if tn < best_t:
                best, best_t = ("topic", t["uid"]), tn
        for ci, cl in enumerate(self.fillers):
            cubes = cl["cubes"]
            if not cubes:
                continue
            pos = np.array([c["pos"] for c in cubes], "f8")
            scl = np.array([c["scale"] for c in cubes], "f8")
            ts = self._slabs(o, d, pos - scl / 2, pos + scl / 2)
            j = int(np.argmin(ts))
            if ts[j] < best_t:
                best, best_t = ("filler", (ci, j)), float(ts[j])
        splats = []                                        # (entry, exit, node)
        for node in self.asset_nodes:                      # GLB + splat assets (D20)
            if node["state"] != "ready" or not node["visible"] or node.get("center") is None:
                continue
            if read_locked(node):
                # Ctrl+K lock (§6.23): GLB + splat assets alike — a locked splat
                # also leaves the splat-occlusion pool, so it cannot win the box
                # and topics/GLBs embedded in it stay reachable. The outliner
                # row (and walk-mode Ctrl+click pivot) remain live routes.
                continue
            c = np.array(node["center"], "f8")[None, :]
            hn = np.array(node["half"], "f8")[None, :]
            if node.get("kind") == "splat":
                tn0, tn1 = self._slab_pair(o, d, c - hn, c + hn)
                tn0, tn1 = float(tn0[0]), float(tn1[0])
                if math.isfinite(tn0):
                    splats.append((tn0, tn1, node))
                continue
            tn = float(self._slabs(o, d, c - hn, c + hn)[0])
            if tn < best_t:
                best, best_t = ("asset", node), tn
        # link arrows: sphere around the curve anchor (only when visible —
        # Ctrl+L hides the cones and also makes them un-grabbable)
        if getattr(self, "show_link_helpers", True):
            eye = np.array(self.camera.position(), "f8")
            o8 = np.asarray(o, "f8")
            for lk in getattr(self, "links", ()):
                if self._topic(lk["a"]) is None or self._topic(lk["b"]) is None:
                    continue
                c = self._link_anchor(lk)
                r = TOPIC.arrow_pick_radius + TOPIC.arrow_pick_fov * float(
                    np.linalg.norm(c - eye))
                tn = float(self._ray_sphere(o8, d, c, r))
                if tn < best_t:
                    best, best_t = ("link", lk), tn
        zt = self._pick_zone_box(o, d, best_t)
        if zt is not None:
            best, best_t = zt
        splats = [s for s in splats if best is None or best_t > s[1]]
        self._pick_under = [s[2] for s in splats]
        if not splats:
            return best
        # getattr: bare PickMixin stubs (tests) carry no splat payloads
        front = getattr(self, "_splat_front", None) if precise else None
        if front is not None and (best is not None or len(splats) > 1):
            node, conclusive = front(o, d, [s[2] for s in splats],
                                     tolerant=best is None)
            if node is not None:
                return ("asset", node)
            if conclusive and best is not None:
                return best            # seen through a gap in the splats
        return ("asset", self._splat_box_winner(splats))

    def pick_click(self, x, y, cycle=True):
        """pick() for a mouse press. Clicking the SAME spot again from the same
        view steps to the next splat asset under the cursor (smallest first),
        which is how one buried in another capture is reached. ``cycle`` False
        (double / shift click) keeps the asset the last press settled on."""
        cam = (*map(float, self.camera.position()), *map(float, self.camera.target))
        last = getattr(self, "_pick_last", None)
        same = (last is not None and last["cam"] == cam and math.hypot(
                    x - last["x"], y - last["y"]) <= 4.0
                and last["sel"][1] is self._sel["obj"] is not None)
        if same and not cycle:
            return last["sel"]
        if same and len(last["ring"]) > 1:
            last["i"] = (last["i"] + 1) % len(last["ring"])
            last["sel"] = ("asset", last["ring"][last["i"]])
            return last["sel"]
        self._pick_under = []
        sel = self.pick(x, y, precise=True)
        self._pick_last = None
        if sel is not None and sel[0] == "asset":
            rest = sorted((n for n in self._pick_under if n is not sel[1]),
                          key=lambda n: float(np.prod(n["half"])))
            self._pick_last = {"x": x, "y": y, "cam": cam, "sel": sel,
                               "ring": [sel[1], *rest], "i": 0}
        return sel

    def _pick_zone_box(self, o, d, best_t):
        """Nearest trigger-zone box the ray enters from OUTSIDE (§6.20b):
        a GAME-MODE-only candidate ('invisible button' — click.zone rules,
        camera zones alike). Returns ('zone', rule) or None. Skipped when
        ``game_zones`` is False so editor picking never changes."""
        if not getattr(self, "game_zones", False):
            return None
        eye = np.asarray(self.camera.position(), "f8")
        out = None
        for rule in getattr(self, "triggers", ()) or ():
            if not rule.get("enabled", True) or rule.get("locked"):
                continue                       # disabled/locked boxes lie dead
            on = (rule or {}).get("on") or {}
            if on.get("event") not in ("zone", "click.zone"):
                continue
            bb = on.get("bbox") or {}
            lo, hi = bb.get("min"), bb.get("max")
            if not (isinstance(lo, (list, tuple)) and len(lo) == 3
                    and isinstance(hi, (list, tuple)) and len(hi) == 3):
                continue
            lo, hi = np.asarray(lo, "f8")[None, :], np.asarray(hi, "f8")[None, :]
            if bool(np.all((lo[0] <= eye) & (eye <= hi[0]))):
                continue                       # pressed only from outside
            tn = float(self._slabs(o, d, lo, hi)[0])
            if tn < best_t:
                best_t, out = tn, ("zone", rule)
        return out

    def select_with_click(self, x, y, shift):
        """Left-click pipeline (extracted from Viewport.mousePressEvent,
        2026-12-25): pick, apply the selection, and report the hit to the
        game glue. Shift keeps Blender-style 2-slot multi-select with the
        last click ACTIVE (gizmo/outline/outliner follow)."""
        sel = self.pick_click(x, y, not shift)
        if shift:
            if sel:
                if not (self.nodes_selected and self.nodes_selected[-1] == sel):
                    self.nodes_selected.append(sel)
                    if len(self.nodes_selected) > 2:
                        self.nodes_selected = self.nodes_selected[-2:]
                self._select_at(sel)
            self.on_status(f"multi-select: {len(self.nodes_selected)}")
        else:
            self.nodes_selected = [sel] if sel else []
            msg = self._select_at(sel)
            if msg:
                self.on_status(msg)
        self.report_scene_click(sel)
        self.update()

    def report_scene_click(self, sel):
        """Feed click.object / click.zone through ``on_scene_click`` (§6.20b).
        Editor mode: the callback exists but the engine is cold — no mode test
        belongs here (the viewport stays engine-agnostic, §6.20)."""
        cb = getattr(self, "on_scene_click", None)
        if cb is None or sel is None:
            return
        kind, obj = sel
        if kind == "topic":
            t = self._topic(obj)
            cb("click.object", {"kind": "topic", "target": obj,
                                "name": (t or {}).get("message") or ""})
        elif kind == "asset":
            cb("click.object", {"kind": "asset", "target": obj.get("uid"),
                                "name": obj.get("name")
                                or obj.get("message") or ""})
        elif kind == "zone":
            cb("click.zone", {"zone": obj.get("uid"),
                              "name": obj.get("name") or ""})

    def sel_center(self):
        kind, obj = self._sel["kind"], self._sel["obj"]
        if kind == "zone":
            a = self._sel.get("adapter")          # ZoneAdapter pos = box center
            return list(map(float, a["pos"])) if a is not None else None
        if obj is None:
            return None
        if kind == "asset":
            return list(map(float, obj["center"])) if obj.get("center") is not None else None
        if kind == "link":
            return list(map(float, self._link_anchor(obj)))
        oy = obj.get("_box_y", TOPIC.box_y_offset)
        return [obj["pos"][0], obj["pos"][1] + oy, obj["pos"][2]]

    def sel_top_center(self):
        c = self.sel_center()
        if c is None:
            return None
        obj = self._sel["obj"]
        if self._sel["kind"] == "link":
            return c
        if self._sel["kind"] == "zone":
            a = self._sel.get("adapter")
            return c if a is None else [c[0], c[1] + max(0.2, a["scale"][1])
                                        / 2.0, c[2]]
        top = (obj["half"][1] if self._sel["kind"] == "asset"
               else obj["scale"][1] / 2.0)
        return [c[0], c[1] + top, c[2]]

    def _select_at(self, sel):
        """Apply a pick result to selection state."""
        if sel is None:
            self.nodes_selected = []
            self._zone_sel = None             # §6.20: zone focus follows sel
            self._set_selection(None, None, None, None)
            return
        kind, key = sel
        if kind == "zone":
            on = (key.get("on") or {}) if isinstance(key, dict) else {}
            if on.get("event") not in ("zone", "click.zone") or not on.get("bbox"):
                return "trigger rule is not an editable zone"
            self._zone_sel = key.get("uid")
            self._set_selection("zone", key, key.get("uid"), None,
                                adapter=ZoneAdapter(key))
            return (f"selected zone {key.get('name') or key.get('uid')}"
                    " — gizmo moves/resizes the box")
        if kind == "topic":
            t = self._topic(key)
            self._set_selection("topic", t, key, None)
            return f"selected {key}"
        if kind == "asset":
            self._set_selection("asset", key, None, None, adapter=TransformAdapter(key))
            return f"selected asset {key.get('name', 'asset')}"
        if kind == "plane":
            # imagePlane (§6.19): camera-locked, so NO gizmo/fly target — the
            # outliner row is its only selectable surface; obj stays None.
            self._set_selection("plane", None, key.get("uid"), None)
            return f"selected image plane {key.get('name', 'plane')}"
        if kind == "link":
            lk = key
            self._set_selection("link", lk, None, None, adapter=self._link_adapter(lk))
            hint = "drag gizmo to bend" if lk.get("helper") is None \
                else "anchored — double-click to release"
            return f"selected link arrow {lk['a']} -> {lk['b']} ({hint})"
        ci, idx = key
        obj = self.fillers[ci]["cubes"][idx]
        self._set_selection("filler", obj, None, (ci, idx))
        return f"selected filler cube c{ci}#{idx}"

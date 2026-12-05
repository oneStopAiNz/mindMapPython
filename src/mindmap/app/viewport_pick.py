"""Selection + ray-picking for the viewport (topics, filler cubes, GLB assets).

Split out of app/viewport.py; composed into Viewport. The web original
raycasts every scene child, so pick() mirrors that: nearest AABB hit across
topics, filler cubes and asset nodes wins.
"""

from __future__ import annotations

import numpy as np

from mindmap.render.gizmo import TransformAdapter
from mindmap.render.matrix import look_at, perspective
from mindmap.spec_constants import CAMERA, TOPIC


class PickMixin:
    """Viewport ray-picking; needs self.camera, self.topics/fillers/asset_nodes."""

    # ------------------------------------------------------------------ selection
    def _set_selection(self, kind, obj, uid=None, filler=None, adapter=None):
        self._sel = {"kind": kind, "uid": uid, "obj": obj, "filler": filler,
                     "adapter": adapter}
        self.selected_uid = uid
        if obj is not None and kind != "asset":
            self._edges_scale = tuple(obj["scale"])
            oy = obj.get("_box_y", -20.0)
            self._edge_model_pos = (obj["pos"][0], obj["pos"][1] + oy, obj["pos"][2])
        elif kind == "asset":
            self._edges_scale = None    # asset edges drawn from center/half
        gizmo_target = adapter if adapter is not None else obj
        self.gizmo.attach(gizmo_target)
        self.gizmo.visible = self.select_mode and gizmo_target is not None
        self.update()
        # getattr: bare PickMixin stubs (tests) have no signal object
        sig = getattr(self, "selection_changed", None)
        if sig is not None:
            sig.emit()

    def _topic(self, uid):
        return next((t for t in self.topics if t["uid"] == uid), None)

    # ------------------------------------------------------------------ picking
    def _ray(self, x, y):
        w, h = max(self.width(), 1), max(self.height(), 1)
        proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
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
    def _slabs(o, d, mn, mx):
        """Vectorized ray-vs-AABB slab test. mn/mx (n,3) -> array of hit t (inf = miss)."""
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
        return np.where(hit, np.maximum(tmin, 0.0), np.inf)

    def pick(self, x, y):
        """Nearest selectable — topics AND filler cubes (web raycasts scene children).
        Returns ('topic', uid) / ('filler', (ci, idx)) / None."""
        o, d = self._ray(x, y)
        best, best_t = None, 1e18
        for t in self.topics:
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
        for node in self.asset_nodes:                      # GLB assets (D20)
            if node["state"] != "ready" or not node["visible"] or node.get("center") is None:
                continue
            c = np.array(node["center"], "f8")[None, :]
            hn = np.array(node["half"], "f8")[None, :]
            tn = float(self._slabs(o, d, c - hn, c + hn)[0])
            if tn < best_t:
                best, best_t = ("asset", node), tn
        return best

    def sel_center(self):
        kind, obj = self._sel["kind"], self._sel["obj"]
        if obj is None:
            return None
        if kind == "asset":
            return list(map(float, obj["center"])) if obj.get("center") is not None else None
        oy = obj.get("_box_y", TOPIC.box_y_offset)
        return [obj["pos"][0], obj["pos"][1] + oy, obj["pos"][2]]

    def sel_top_center(self):
        c = self.sel_center()
        if c is None:
            return None
        obj = self._sel["obj"]
        top = (obj["half"][1] if self._sel["kind"] == "asset"
               else obj["scale"][1] / 2.0)
        return [c[0], c[1] + top, c[2]]

    def _select_at(self, sel):
        """Apply a pick result to selection state."""
        if sel is None:
            self.nodes_selected = []
            self._set_selection(None, None, None, None)
            return
        kind, key = sel
        if kind == "topic":
            t = self._topic(key)
            self._set_selection("topic", t, key, None)
            return f"selected {key}"
        if kind == "asset":
            self._set_selection("asset", key, None, None, adapter=TransformAdapter(key))
            return f"selected asset {key.get('name', 'asset')}"
        ci, idx = key
        obj = self.fillers[ci]["cubes"][idx]
        self._set_selection("filler", obj, None, (ci, idx))
        return f"selected filler cube c{ci}#{idx}"

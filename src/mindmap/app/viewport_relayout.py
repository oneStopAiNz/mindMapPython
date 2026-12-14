"""Edit ▸ Re-Arrange Map — viewport glue for the relayout algorithm.

Split out of viewport_actions.py (already at the module limit) and composed
into Viewport. One user gesture = one undo step: the whole re-placement
(topic positions, label anchors, asset transforms, link/tour order) restores
uniformly through the snapshot stack (app/history.py). GL churn follows the
usual dirty-flag path (D24) — the paint pass re-derives arrow curves from the
new positions, so nothing here touches a GL object.
"""

from __future__ import annotations

from mindmap.app.history import record_edit
from mindmap.render import relayout


class RelayoutMixin:
    """Viewport.rearrange_map(); needs self.topics/links/asset_nodes/face."""

    @record_edit
    def rearrange_map(self, use_time: bool = True) -> dict:
        """Spread the map so no two topic/prop bounding boxes overlap. With
        ``use_time`` the siblings (and the child tour) are ordered by
        source-video timestamp; without it the scene keeps its own sibling /
        tour order and only the de-overlap runs. Returns {"topics": n_moved,
        "assets": n_moved, "roots": [...], "use_time": bool}. Empty scenes are
        a recorded no-op (fingerprint guard in history.py)."""
        res = relayout.plan(
            self.topics, self.links,
            width_fn=relayout.face_label_width(getattr(self, "face", None))
            or relayout.default_label_width,
            assets=self.asset_nodes, use_time=use_time)
        moved_assets = 0
        for t in self.topics:
            new = res["pos"].get(t["uid"])
            if new is None:
                continue
            old = t["pos"]
            dx, dz = new[0] - float(old[0]), new[2] - float(old[2])
            if dx or dz:
                t["pos"] = [new[0], new[1], new[2]]
                # keep the persisted label anchor with its box (runtime derives
                # it from pos; this stops stale textMesh positions in saves)
                tp = t.get("text_position")
                if tp:
                    t["text_position"] = [tp[0] + dx, tp[1], tp[2] + dz]
        for a in self.asset_nodes:
            new = res["assets"].get(a["uid"])
            if new is None:
                continue
            tr = a["transform"]
            if (round(tr["position"][0], 3), round(tr["position"][2], 3)) != \
                    (round(new[0], 3), round(new[2], 3)):
                tr["position"] = [new[0], float(tr["position"][1]), new[2]]
                self._asset_recompute(a)      # culling / picking AABB follows
                moved_assets += 1
        if moved_assets:
            self.asset_manifest = self.nodes_to_manifest()
        if res["links"] is not self.links:
            self.links[:] = res["links"]       # PageDown tour walks video order
        self._links_dirty = True
        self.update()
        return {"topics": res["moved"], "assets": moved_assets,
                "roots": res["roots"], "use_time": use_time}


class RelayoutUIMixin:
    """MainWindow helper for Edit ▸ Re-Arrange Map (Ctrl+R / Ctrl+Shift+R).
    Needs self.viewport + self.set_status (window.py), like the other UI
    mixins. The menu binds these as lambdas so Qt's triggered(checked) bool
    never reaches the flag."""

    def act_rearrange(self, use_time=True):
        if not self.viewport.topics:
            self.set_status("re-arrange: the map is empty")
            return
        res = self.viewport.rearrange_map(use_time=bool(use_time))
        parts = [f"{res['topics']} topic" + ("s" if res["topics"] != 1 else "")]
        if res["assets"]:
            parts.append(f"{res['assets']} prop"
                         + ("s" if res["assets"] != 1 else ""))
        self.set_status("re-arranged " + " + ".join(parts) + " — no overlaps · "
                        + ("video-time order" if res["use_time"]
                           else "scene order kept") + " (Ctrl+Z reverts)")
        self.viewport.cam_to_home()

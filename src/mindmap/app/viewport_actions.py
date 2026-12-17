"""Viewport action layer: ticking, camera tweens, map edits, scene state.

Split out of app/viewport.py; composed into Viewport. Everything the keymap
(window.py) and the tests drive — fly/tour/pose, add/delete/duplicate, links,
messages, save_state/load_state — lives here. GL churn stays context-current
(D24) because load_state needs the widget's makeCurrent().
"""

from __future__ import annotations

import copy
import math
import uuid

import numpy as np

from mindmap.app.bootscene import boot_fillers, boot_links, boot_topics
from mindmap.app.history import record_edit
from mindmap.entities import AssetEntity, TopicEntity
from mindmap.io.scene_json import decode_scene, encode_scene
from mindmap.render.gizmo import TransformAdapter
from mindmap.render.sceneops import (PoseHistory, ground_plane_hit, resolve_place,
                                     tour_step)
from mindmap.render.tween import Tween
from mindmap.spec_constants import CAMERA, TOPIC, TWEEN


class ActionsMixin:
    """Viewport user actions; needs self.camera/tweens/topics/fillers/_sel."""

    # ------------------------------------------------------------------ ticking
    def _tick(self):
        import time
        now = time.perf_counter() * 1000
        dt = now - self._last_ms if self._last_ms else 16.0
        self._last_ms = now
        anim = bool(self.tweens.active) or getattr(self, "_grab", None) is not None
        if any(t.get("glitch") for t in self.topics):
            self._u_time += TOPIC.animated_shader_u_time_step   # web: u_time += .01/frame
            anim = True
        if (self._asset_queue or self.perf_frames or self._splat_queue
                or self._splat_decoders or self.bundles_busy()):
            anim = True            # keep the pump / perf loop running
        if anim:
            self.tweens.tick(dt)
            self.update()

    # ------------------------------------------------------------------ camera api
    def tween_camera(self, target=None, position=None, duration=TWEEN.home_duration_ms):
        c = self.camera
        from_ = (c.azimuth, c.elevation, c.distance, *c.target)
        if position is not None:  # set spherical to look at `target` from `position`
            tx, ty, tz = target
            px, py, pz = position
            dx, dy, dz = px - tx, py - ty, pz - tz
            d = math.sqrt(dx * dx + dy * dy + dz * dz)
            to_ = (math.atan2(dx, -dz), math.asin(max(-1, min(1, dy / d))), d, tx, ty, tz)
        else:
            to_ = from_[:3] + tuple(target)

        def apply(v):
            c.azimuth, c.elevation, c.distance = v[0], v[1], v[2]
            c.target[:] = [v[3], v[4], v[5]]
            self.update()

        self.tweens.add(Tween(from_, to_, duration, apply, key="camera"))
        return True

    def cam_to_home(self):
        pos, tgt = CAMERA.start_position, CAMERA.start_target
        return self.tween_camera(target=tgt, position=pos, duration=TWEEN.home_duration_ms)

    def fly_to(self, center, duration=TWEEN.dblclick_duration_ms, record=True):
        if record:
            self.pose_hist.push(tuple(center))
        pos = tuple(np.array(center) + np.array(TWEEN.settle_offset))
        return self.tween_camera(target=tuple(center), position=pos, duration=duration)

    # ---------------------------------------------------------- Phase 5 actions
    def pose_prev(self):
        p = self.pose_hist.prev()
        if p is None:
            self.on_status("no saved poses")     # D4 guard (web crashed here)
            return None
        self.fly_to(p, TWEEN.focus_duration_ms, record=False)
        return p

    def pose_next(self):
        p = self.pose_hist.next()
        if p is None:
            self.on_status("no saved poses")
            return None
        self.fly_to(p, TWEEN.focus_duration_ms, record=False)
        return p

    def neighbours(self, uid):
        out = []
        for l in self.links:
            if l["a"] == uid:
                out.append(l["b"])
            elif l["b"] == uid:
                out.append(l["a"])
        return out

    def tour(self, direction: str):
        """PageDown/PageUp child tour with the spec §7.2 double-advance quirk."""
        t = self._topic(self.selected_uid)
        if t is None:
            return None
        nbrs = self.neighbours(t["uid"])
        fly_idx, t["childViewIndex"], self.tour_last = tour_step(
            t.get("childViewIndex", 0), self.tour_last, direction, len(nbrs))
        if fly_idx is None:
            return None
        n = self._topic(nbrs[fly_idx])
        center = (n["pos"][0], n["pos"][1] + TOPIC.box_y_offset, n["pos"][2])
        self.fly_to(center, TWEEN.tour_duration_ms, record=False)
        return n["uid"]

    @record_edit
    def apply_glitch(self, uid=None):
        t = self._topic(uid or self.selected_uid)
        if t is not None:
            t["glitch"] = True
        return t

    def set_sao(self, enabled: bool):
        self.sao_enabled = bool(enabled)
        self.update()
        return self.sao_enabled

    def move_marker_to_ground(self, o, d):
        hit = ground_plane_hit(o, d, 0.5)
        if hit is None:
            return None
        self.axis_marker = [hit[0], hit[2]]
        self.fly_to((hit[0], hit[1] + 100.0, hit[2]), TWEEN.dblclick_duration_ms, record=True)
        self.update()
        return hit

    # ------------------------------------------------------------------ public actions
    def toggle_select_mode(self) -> bool:
        self.select_mode = not self.select_mode
        self.gizmo.visible = self.select_mode and self.selected_uid is not None
        self._rebuild_dynamic()
        self.update()
        return self.select_mode

    def toggle_link_helpers(self) -> bool:
        self.show_link_helpers = not self.show_link_helpers
        self.update()
        return self.show_link_helpers

    def toggle_screen_panning(self) -> bool:
        self.camera.screen_space_panning = not self.camera.screen_space_panning
        return self.camera.screen_space_panning

    def set_clipping(self, near: float, far: float) -> tuple[float, float]:
        """Edit ▸ Camera Clipping Planes…: retune the render camera's frustum.
        A render setting like fog (§9) — not an undo step, not stored in
        scene.json; paint + picking + SAO follow the new planes next frame."""
        eff = self.camera.set_clipping(near, far)
        self.update()
        return eff

    def toggle_free_zoom(self) -> bool:
        """View ▸ Free Zoom: lift the spec dolly clamp (100..800 -> 5..20000).
        Session-only like the other camera settings; disabling re-clamps the
        distance back inside the spec band immediately."""
        on = self.camera.set_free_zoom(not self.camera.free_zoom)
        self.update()
        return on

    @record_edit
    def add_topic(self, message, color, add_light):
        self.next_topic_idx += 1
        uid = str(uuid.uuid4())
        pos = resolve_place(list(TOPIC.default_position), self.axis_marker)
        t = TopicEntity(
            uid=uid, pos=pos, rot=[0.0, 0.0, 0.0], _box_y=TOPIC.box_y_offset,
            scale=list(TOPIC.default_scale),
            color=[float(x) for x in color], message=message, light_off=not add_light)
        self.topics.append(t)
        self._rebuild_dynamic()
        self._set_selection("topic", t, uid, None)
        return t

    # ------------------------------------------------------------- gizmo api
    def gizmo_set_mode(self, mode: str):
        self.gizmo.enabled = True
        self.gizmo.set_mode(mode)
        if self._sel.get("obj") is not None:
            target = self._sel.get("adapter") or self._sel["obj"]
            self.gizmo.attach(target)
        elif self.selected_uid is None and self.topics:
            self.selected_uid = self.topics[0]["uid"]
            self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = self.select_mode and self.gizmo.target is not None
        self.update()
        return self.gizmo.mode

    def gizmo_toggle_space(self) -> str:
        self.gizmo.space = "world" if self.gizmo.space == "local" else "local"
        self.update()
        return self.gizmo.space

    def gizmo_bump_size(self, up: bool) -> float:
        """Shortcut +/- (keymap gizmo_grow / gizmo_shrink, View->Transform menu):
        scale the whole transform gizmo. Returns the new size factor."""
        f = self.gizmo.bump_size(up)
        self.update()
        return f

    def gizmo_reset_size(self) -> float:
        f = self.gizmo.reset_size()
        self.update()
        return f

    @record_edit
    def delete_selected(self):
        """Delete the current selection. Topics (added on top of the original web
        design, decision D15 which made topics non-deletable), GLB assets (D20)
        and skyline filler cubes are all removable — parity with the webApp is no
        longer an enforced contract (D25), so 'Delete' does what users expect."""
        kind = self._sel["kind"]
        if kind == "asset":
            node = self._sel["obj"]
            self.asset_nodes = [x for x in self.asset_nodes if x is not node]
            self.asset_manifest = self.nodes_to_manifest()
            self._set_selection(None, None, None, None)
            self.nodes_selected = []
            self.update()
            return ("asset", node["name"])
        if kind == "topic":
            uid = self._sel["uid"]
            if uid is None:
                return None
            before = len(self.topics)
            self.topics = [t for t in self.topics if t.get("uid") != uid]
            if len(self.topics) == before:            # stale selection, nothing there
                return None
            # drop any links that touched this topic so arrows/edges stay valid;
            # the label mesh is keyed off the live topic list and is freed by the
            # next _paint_text_labels pass (no inline GL release — D24 discipline).
            self.links = [lk for lk in self.links
                          if lk.get("a") != uid and lk.get("b") != uid]
            self._set_selection(None, None, None, None)
            self.nodes_selected = []
            self._rebuild_dynamic()
            self.update()
            return ("topic", uid)
        if kind == "link":
            lk = self._sel["obj"]
            idx = next((i for i, l in enumerate(self.links) if l is lk), None)
            if idx is None:                         # stale selection, nothing there
                return None
            self.links.pop(idx)                     # removes line + arrow at once
            self._set_selection(None, None, None, None)
            self.nodes_selected = []
            self._rebuild_dynamic()
            self.update()
            return ("link", f"{lk.get('a')} -> {lk.get('b')}")
        if kind != "filler":
            return None
        ci, idx = self._sel["filler"]
        if idx >= len(self.fillers[ci]["cubes"]):
            return None
        self.fillers[ci]["cubes"].pop(idx)
        self._filler_dirty = ci
        self._set_selection(None, None, None, None)
        self.nodes_selected = []
        self._rebuild_dynamic()
        self.update()
        return (ci, idx)

    @record_edit
    def duplicate_selected(self):
        """'d' duplicates the current selection. Filler cubes stay in their
        cluster; assets (D20) and topics offset +160 x so both copies are
        visible. Topics get a fresh uid and copy all annotation fields
        (colours, light, glitch, text size/offset/rotation, subscene); links
        belong to the original and are not copied. The D15 'topics are not
        duplicated' rule is lifted, matching the D25 delete divergence."""
        kind = self._sel["kind"]
        if kind == "topic":
            src = self._topic(self._sel["uid"]) or self._sel["obj"]
            if src is None:                         # stale selection, nothing there
                return None
            dup = TopicEntity(copy.deepcopy(dict(src)))
            dup["uid"] = str(uuid.uuid4())
            dup["pos"] = [float(v) for v in src["pos"]]
            dup["pos"][0] += 160.0                  # same shift as asset duplicates
            if src.get("spawn") is not None:
                dup["spawn"] = [float(v) for v in src["spawn"]]
                dup["spawn"][0] += 160.0
            dup.pop("childViewIndex", None)         # tour state belongs to the original
            self.topics.append(dup)
            self._rebuild_dynamic()
            self._set_selection("topic", dup, dup["uid"], None)
            self.update()
            return ("topic", dup["uid"])
        if kind == "asset":
            src = AssetEntity.of(self._sel["obj"])
            # build a fresh typed node from the source's manifest entry so the
            # duplicate gets its own uid + annotation defaults, then shift it
            entry = self.nodes_to_manifest()[self.asset_nodes.index(self._sel["obj"])]
            dup = self._new_asset_node(entry)
            # _new_asset_node reuses the manifest uid (save/load stability);
            # a duplicate is a NEW entity — fresh uid, so image attachments and
            # the text-mesh cache never have two owners with one identity
            dup["uid"] = str(uuid.uuid4())
            dup["transform"]["position"][0] += 160.0
            self.asset_nodes.append(dup)
            if dup["kind"] == "splat":
                self._splat_requeue_or_ready(dup)
            elif src["file"] in self._asset_files:
                self._asset_mark_ready(dup, self._asset_files[src["file"]])
            else:
                self._asset_queue.append(src["file"])
            self._asset_pending_sync()
            self.asset_manifest = self.nodes_to_manifest()
            self._set_selection("asset", dup, None, None, adapter=TransformAdapter(dup))
            self.update()
            return ("asset", dup["name"])
        if kind != "filler":
            return None
        src = self._sel["obj"]
        ci, _ = self._sel["filler"]
        dup = {"pos": list(src["pos"]), "rot": list(src.get("rot", (0, 0, 0))),
               "scale": list(src["scale"]), "_box_y": 0.0}
        self.fillers[ci]["cubes"].append(dup)
        self._filler_dirty = ci
        idx = len(self.fillers[ci]["cubes"]) - 1
        self._set_selection("filler", dup, None, (ci, idx))
        self._rebuild_dynamic()
        self.update()
        return (ci, idx)

    @record_edit
    def light_or_link(self) -> str:
        """'l' arity rule (spec §4) extended in Phase 13: two topics link; one
        topic OR one asset toggles its point light (SceneEntity.toggle_light)."""
        ns = self.nodes_selected
        if len(ns) == 2 and ns[0][0] == "topic" and ns[1][0] == "topic":
            a, b = ns[0][1], ns[1][1]
            if self._topic(a) and self._topic(b):
                self.links.append({"a": a, "b": b})
                self._rebuild_dynamic()
                self.nodes_selected = []
                self.update()
                return f"link created {a} <-> {b}"
            return "link failed: not both topics"
        if len(ns) == 1 and ns[0][0] == "topic":
            t = TopicEntity.of(self._topic(ns[0][1]))
            on = t.toggle_light()
            self.update()
            return f"topic light -> {'OFF' if not on else 'ON'} on {t['uid']}"
        if len(ns) == 1 and ns[0][0] == "asset":
            a = AssetEntity.of(ns[0][1])
            had = a.may_have_light()
            on = a.toggle_light()
            self.asset_manifest = self.nodes_to_manifest()
            self.update()
            verb = ("OFF" if had and not on else
                    "added" if not had and on else "ON")
            return f"asset light -> {verb} on {a.get('name', 'asset')}"
        return "l: selection is not a topic or asset (no-op)"

    def focus_selection(self):
        """'f': fly to bbox center of whatever is selected (topic/filler/asset),
        recording the pose."""
        c = self.sel_center()
        if c is None:
            return None
        self.fly_to(c, TWEEN.focus_duration_ms, record=True)
        kind = self._sel["kind"]
        obj = self._sel["obj"]
        return (self._sel["uid"] if kind == "topic"
                else self._sel["filler"] if kind == "filler"
                else f"{obj.get('a')}->{obj.get('b')} arrow" if kind == "link"
                else obj.get("name"))

    @record_edit
    def release_link_arrow(self, lk) -> bool:
        """Double-click on a dragged (anchored) arrow: drop its helper so it
        re-centres on the live midpoint of its topics and follows them again."""
        if lk is None or lk.get("helper") is None:
            return False
        lk["helper"] = None
        self._links_dirty = True
        self.update()
        return True

    @record_edit
    def set_message(self, uid, msg):
        t = self._topic(uid)
        if t is None:
            return False
        t["message"] = msg
        entry = self._text_cache.pop(uid, None)
        if entry:
            # Queued, NOT released here: the text popup calls this from a Qt
            # event handler where the context is not current, and deleting
            # buffers against stale handles kills unrelated objects (D24).
            self._text_gc.append((entry[1], entry[2]))
        self.update()
        return True

    def save_state(self) -> dict:
        pos = np.array(self.camera.position(), "f8")
        tgt = np.array(self.camera.target, "f8")
        dvec = tgt - pos
        dn = dvec / max(np.linalg.norm(dvec), 1e-9)
        pitch = math.asin(max(-1.0, min(1.0, dn[1])))
        yaw = math.atan2(-dn[0], -dn[2])
        state = {
            "camera": {"position": list(map(float, pos)), "rotation": [pitch, yaw, 0.0]},
            "target": list(map(float, tgt)),
            "topics": self.topics, "links": self.links,
            "fillers": self.fillers,
            "assets": self.nodes_to_manifest() if self.asset_nodes
                      else getattr(self, "asset_manifest", []),
            "video": getattr(self, "source_video", "") or "",
        }
        return encode_scene(state)

    def iter_load_state(self, d: dict):
        """Staged scene apply: each next() runs one build chunk and yields
        (fraction, label) describing it, for the floating progress wheel
        (app/loading.py). Driving this from a timer paints the wheel between
        chunks instead of freezing on one long synchronous call. Consuming it
        to exhaustion leaves exactly the state load_state() produces."""
        st = decode_scene(d)
        self.source_video = st.get("video", "") or ""   # §6.14 seek target
        self._hover_seek_uid = None
        self.camera.set_state(st["camera"]["position"], st["target"])
        yield (0.15, "Decoding scene data")

        for t in st["topics"]:
            t["_box_y"] = TOPIC.box_y_offset
            t.setdefault("glitch", False)
        self.topics = [TopicEntity(t) for t in st["topics"]]
        self.links = [{"a": l["parent"], "b": l["child"], "helper": l.get("helper")}
                      for l in st["links"]]
        yield (0.40, f"Building {len(self.topics)} topics")

        for c in st["fillers"]:
            for q in c["cubes"]:
                q.setdefault("_box_y", 0.0)
        self.fillers = st["fillers"]
        healed = not self.fillers or sum(
            len(c.get("cubes") or []) for c in self.fillers) == 0
        if healed:
            # D21/D22: legacy saves with absent/empty fillers (incl. clusters
            # with zero cubes) must still show a skyline.
            self.fillers = boot_fillers()
        self._filler_dirty = "all"
        yield (0.55, "Restoring skyline" if healed else "Rebuilding filler skyline")

        n_assets = self.set_assets(st.get("assets", []))
        yield (0.70, f"Queueing {n_assets} 3D assets" if n_assets else "No 3D assets")

        self.pose_hist = PoseHistory()
        self.tour_last = None
        self.clear_history()      # a loaded scene starts its own undo timeline
        self.selected_uid = self.topics[0]["uid"] if self.topics else None
        self._sel = {"kind": "topic" if self.topics else None,
                     "uid": self.selected_uid,
                     "obj": self.topics[0] if self.topics else None,
                     "filler": None, "adapter": None}
        yield (0.80, "Arming selection")

        # GL object churn (release + rebuild) must run with the widget context
        # current — Qt only guarantees it inside GL callbacks (D24: outside,
        # filler/link rebuilds silently produced nothing).
        old_texts = list(self._text_cache.values())
        self._text_cache.clear()
        if self.ctx:
            self.makeCurrent()
            self._gl_current = True
            try:
                for _m0, vb, nb in old_texts:
                    vb.release(); nb.release()
                self._text_gc_drain()
                self._rebuild_dynamic()
                self._rebuild_filler_gpu("all")
            finally:
                self._gl_current = False
                self.doneCurrent()
            self._filler_dirty = None
            self._links_dirty = False
        else:
            self._links_dirty = True          # paint will rebuild once GL exists
        self.gizmo.attach(self._sel["obj"])
        self.gizmo.visible = self.select_mode and self._sel["obj"] is not None
        self.update()
        yield (0.92, "Scene built")

    def load_state(self, d: dict) -> int:
        """Apply a saved scene in one go (iter_load_state to exhaustion)."""
        for _stage in self.iter_load_state(d):
            pass
        return len(self.topics)

    def load_boot_scene(self) -> int:
        """(Re)build the default opening map. Used as the fallback when a
        scene given on the CLI failed to load after the boot scene was
        skipped. Dirty flags defer all GL churn to the next paintGL (D24)."""
        self.topics = [TopicEntity(t) for t in boot_topics()]
        self.links = boot_links()
        self.fillers = boot_fillers()
        self._filler_dirty = "all"
        self._links_dirty = True
        self.selected_uid = self.topics[0]["uid"]
        self._sel = {"kind": "topic", "uid": self.selected_uid,
                     "obj": self.topics[0], "filler": None, "adapter": None}
        self.gizmo.attach(self.topics[0])
        self.gizmo.visible = self.select_mode
        self.update()
        return len(self.topics)

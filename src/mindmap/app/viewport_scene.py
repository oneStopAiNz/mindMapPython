"""Viewport scene persistence: save_state / (staged) load_state / boot map.

Split out of app/viewport_actions.py on 2026-12-23 (the §6.20 trigger wiring
pushed that module past the 500-line gate); composed into Viewport as
SceneMixin. The staged generator (iter_load_state) is driven chunk-per-tick by
SceneLoadFlow (app/loading.py) so the progress wheel animates while the scene
builds; load_state() is the synchronous CI path. GL churn stays context-current
(D24) because load needs the widget's makeCurrent().
"""

from __future__ import annotations

import math

import numpy as np

from mindmap.app.bootscene import boot_fillers, boot_links, boot_topics
from mindmap.entities import TopicEntity
from mindmap.io.scene_json import decode_scene, encode_scene
from mindmap.render.sceneops import PoseHistory
from mindmap.spec_constants import CAMERA, TOPIC


class SceneMixin:
    """Mixed into Viewport; needs topics/links/fillers, camera, gizmo, ctx,
    set_assets/set_plane_state + the paint dirty flags (see viewport.py)."""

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
            "topics": self.topics, "links": self.links, "fillers": self.fillers,
            "assets": self.nodes_to_manifest() if self.asset_nodes
                      else getattr(self, "asset_manifest", []),
            "video": getattr(self, "source_video", "") or "",
            "image_plane": getattr(self, "image_plane", None),
            "triggers": getattr(self, "triggers", None) or [],
            # additive scene record: clip planes + focal length + fog shaping
            # (Camera menu, 2026-12-26) — encode omits it while all-default
            "camera_view": (self.camera_view_state()
                            if hasattr(self, "camera_view_state") else None),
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
        self.triggers = list(st.get("triggers") or [])   # §6.20 game rules
        self._hover_seek_hint = None
        self.camera.set_state(st["camera"]["position"], st["target"])
        # Persisted camera view + fog (Camera menu, 2026-12-26): restore the
        # clip planes / focal length / fog shaping saved with the scene. A
        # pre-feature file decodes to the spec defaults, so this also RESETS
        # them on every load — the viewport always matches the document.
        cv = st.get("camera_view") or {}
        self.camera.set_clipping(cv.get("near", CAMERA.near),
                                 cv.get("far", CAMERA.far))
        self.camera.set_fov(cv.get("fov", CAMERA.fov))
        self.apply_fog_settings(cv.get("fog") or {})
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
        self.set_plane_state(st.get("image_plane"))
        yield (0.70, f"Queueing {n_assets} 3D assets" if n_assets else "No 3D assets")

        self.pose_hist = PoseHistory(); self.tour_last = None
        self.clear_history()      # a loaded scene starts its own undo timeline
        self.selected_uid = self.topics[0]["uid"] if self.topics else None
        self._sel = {"kind": "topic" if self.topics else None, "uid": self.selected_uid,
                     "obj": self.topics[0] if self.topics else None,
                     "filler": None, "adapter": None}
        yield (0.80, "Arming selection")

        # GL churn (release + rebuild) needs the widget context current (D24:
        # outside GL callbacks it silently produced nothing). Evict only DEAD-uid
        # text entries (a stale message is replaced in-paint); the old blanket
        # clear made every open rebuild all label meshes (~180 ms × labels) twice.
        for k in [k for k in self._text_cache if k not in self._live_text_keys()]:
            self._text_gc.append(self._text_cache.pop(k)[1:])
        if self.ctx:
            self.makeCurrent()
            self._gl_current = True
            try:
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
        self.gizmo.visible = (self.select_mode
                              and self._sel["obj"] is not None
                              and not self.pure_select)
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
        self.triggers = []               # 6.20: boot map is rule-free
        self.links = boot_links()
        self.fillers = boot_fillers()
        self._filler_dirty = "all"
        self._links_dirty = True
        self.selected_uid = self.topics[0]["uid"]
        self._sel = {"kind": "topic", "uid": self.selected_uid,
                     "obj": self.topics[0], "filler": None, "adapter": None}
        self.gizmo.attach(self.topics[0])
        self.gizmo.visible = (self.select_mode and not self.pure_select)
        self.update()
        return len(self.topics)

"""Viewport — QOpenGLWidget + moderngl preview renderer (composition root).

Phase-0/8 hybrid: proves the Qt<->moderngl context bridge AND renders a
recognizable mind-map preview: fog, procedural grid ground, topic boxes with
the spec light rig, link curves with arrow cones, selection wireframe, axis
marker, camera controls (left-drag pan / middle-drag up-down pan / right-orbit
/ wheel-zoom / dblclick-fly), GLB assets, SAO post chain.

Responsibilities are split across sibling modules (each < 500 lines, enforced
by tests/test_architecture.py); this file owns widget construction, GL program
setup and the Qt event handlers. The rest arrives via mixins:

    bootscene.py       boot topics/links/fillers data (parity-spec §6)
    shaders.py         the GLSL program set
    viewport_assets.py GLB asset manifest/pump/cache/draw (Phase 12)
    viewport_splats.py Gaussian splat pump/cache/draw pass (splat plan M3)
    viewport_pick.py   ray-picking + selection state
    viewport_outline.py selection outlines (snug box edges + asset hull rims)
    viewport_paint.py  paintGL sections + dynamic/filler geometry rebuilds
    viewport_postfx.py render targets, SAO chain, present blit, grab, perf
    viewport_actions.py camera tweens, map edits, per-frame pump
    viewport_frame.py  'f' fit-the-selection framing (replaces deprecated focus fly)
    viewport_scene.py  scene save/load (staged) + boot map rebuild (§6.20 rules)
    viewport_view.py   fog state + camera_view record (Camera menu, §6.16/§9)
    image_plane.py      imagePlane entity — camera-locked PNG backdrop pass (§6.19)
    viewport_relayout.py Edit ▸ Re-Arrange Map (§6.15)
    walk.py              '/' first-person walk mode (WASD + mouse look)

(Phase 10's viewport_widget.py — the radial floating-button UI — was retired whole;
its Qt-free layout/pick helpers remain in mindmap.render.widget for a replacement.)

mindmap.render.procedural holds the Qt-free mesh builders; it re-exports the
underscore aliases (scripts/diag_standalone.py imports them from here).
"""

from __future__ import annotations

import moderngl
import numpy as np
from PySide6.QtCore import QThreadPool, Qt, QTimer, Signal
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtOpenGLWidgets import QOpenGLWidget

from mindmap.app.bootscene import boot_fillers, boot_links, boot_topics
from mindmap.app.shaders import (FRAG_BASIC, FRAG_GLITCH, FRAG_GROUND,
                                 FRAG_LAMBERT, FRAG_MASK, FRAG_SEL_OUTLINE,
                                 FRAG_SPLAT, FRAG_TEXT, FRAG_TEX, VERT_BASIC,
                                 VERT_GLITCH, VERT_GROUND, VERT_LAMBERT,
                                 VERT_MASK, VERT_SPLAT, VERT_SPLAT_ATTR,
                                 VERT_TEX)
from mindmap.app.history import HistoryMixin
from mindmap.app.image_plane import ImagePlaneMixin
from mindmap.app.viewport_actions import ActionsMixin
from mindmap.app.viewport_asset_job import AssetJobMixin
from mindmap.app.viewport_assets import AssetMixin
from mindmap.app.viewport_frame import FrameMixin
from mindmap.app.viewport_gizmo import GizmoMixin
from mindmap.app.viewport_meta import MetaMixin
from mindmap.app.viewport_outline import OutlineMixin
from mindmap.app.viewport_paint import PaintMixin
from mindmap.app.viewport_pick import PickMixin
from mindmap.app.viewport_postfx import PostFxMixin
from mindmap.app.video_overlay import OverlayMixin
from mindmap.app.viewport_relayout import RelayoutMixin
from mindmap.app.viewport_scene import SceneMixin
from mindmap.app.viewport_diag import DiagMixin, ZonePreviewMixin
from mindmap.app.viewport_lod_osd import LodOsdMixin
from mindmap.app.viewport_lod_rings import LodRingsMixin
from mindmap.app.viewport_splat_atlas import SplatAtlasMixin
from mindmap.app.viewport_splat_bundle import SplatBundleMixin
from mindmap.app.viewport_splat_refine import SplatRefineMixin
from mindmap.app.viewport_splat_lod import SplatLodMixin
from mindmap.app.viewport_splat_pick import SplatPickMixin
from mindmap.app.viewport_splat_stoch import StochMixin
from mindmap.app.viewport_splat_upload import SplatUploadMixin
from mindmap.app.viewport_splats import SplatMixin
from mindmap.app.viewport_view import ViewMixin
from mindmap.app.walk import WalkController
from mindmap.assets.gpu_cache import GpuCache
from mindmap.config import (splat_atlas, splat_gpu_cache_bytes, splat_lod_bundles,
                            splat_lod_budget, splat_lod_cpu_cache_bytes,
                            splat_lod_density, splat_sh_degree)
from mindmap.entities import TopicEntity
from mindmap.render.camera import OrbitCamera
from mindmap.render.fog import set_fog_uniforms
from mindmap.render.gizmo import Gizmo
from mindmap.render.procedural import arrow as _arrow, box_edges as _box_edges
from mindmap.render.procedural import catmull as _catmull, cube_geometry as _cube_geometry
from mindmap.render.sao import (FRAG_BLUR, FRAG_COMPOSITE, FRAG_SAO, VERT_QUAD,
                                blur_offsets, blur_weights)
from mindmap.render.sceneops import PoseHistory
from mindmap.render.tween import TweenSystem
from mindmap.render.typeface import TypeFace
from mindmap.spec_constants import WORLD
__all__ = [
    "Viewport", "boot_topics", "boot_links", "boot_fillers",
    "VERT_LAMBERT", "FRAG_LAMBERT", "FRAG_TEXT", "VERT_BASIC", "FRAG_BASIC",
    "VERT_GROUND", "FRAG_GROUND", "VERT_GLITCH", "FRAG_GLITCH",
    "VERT_TEX", "FRAG_TEX", "VERT_MASK", "FRAG_MASK", "FRAG_SEL_OUTLINE",
    "VERT_SPLAT", "FRAG_SPLAT", "_cube_geometry", "_box_edges", "_catmull", "_arrow",
]


class Viewport(DiagMixin, LodRingsMixin, LodOsdMixin, SplatAtlasMixin, SplatBundleMixin,
               SplatUploadMixin, SplatRefineMixin, SplatLodMixin, StochMixin,
               SplatMixin, SplatPickMixin, AssetJobMixin, AssetMixin,
                PostFxMixin, PaintMixin, OverlayMixin, ImagePlaneMixin,
               OutlineMixin, PickMixin, RelayoutMixin, ActionsMixin, SceneMixin,
               ViewMixin, FrameMixin, MetaMixin,
               GizmoMixin, HistoryMixin, ZonePreviewMixin, QOpenGLWidget):
    # Every selection flip (pick click, outliner row, undo restore) funnels
    # through _set_selection, which emits this — app/outliner.py syncs on it.
    selection_changed = Signal()

    def __init__(self, on_status=None, parent=None, boot_scene=True):
        """boot_scene=False skips building the default opening map (4 topics +
        1500 filler cubes). The CLI passes it when a scene.json is given: the
        load replaces every field of the boot scene anyway, so creating it
        first is pure waste. An empty viewport paints ground/fog only, and
        load_state()/load_boot_scene() fill it in afterwards."""
        super().__init__(parent)
        fmt = QSurfaceFormat()
        # 4.3 requested (GLSL 430 compute: GPU splat re-sort, splat plan M4).
        # Qt picks the CLOSEST supported format, so a 3.3-era driver still
        # gets its 3.3 core context; viewport_splats probes the ACTUAL version
        # at runtime and falls back to the CPU sorter. All shaders remain
        # #version 330 and work on every core profile >= 3.3.
        fmt.setVersion(4, 3)
        fmt.setProfile(QSurfaceFormat.CoreProfile)
        QSurfaceFormat.setDefaultFormat(fmt)
        self.on_status = on_status or (lambda msg: None)
        self.on_view_settings = None   # window syncs Camera menu/dialogs here
        self.ctx: moderngl.Context | None = None
        self.camera = OrbitCamera()
        self.tweens = TweenSystem()
        self.walk = WalkController(self)   # '/' first-person mode (app/walk.py)
        if boot_scene:
            self.topics = [TopicEntity(t) for t in boot_topics()]
            self.links = boot_links()
            self.fillers = boot_fillers()
        else:
            self.topics, self.links, self.fillers = [], [], []
        self._filler_gpu = {}
        self._filler_dirty = "all"
        first = self.topics[0] if self.topics else None
        self._sel = {"kind": "topic" if first is not None else None,
                     "uid": first["uid"] if first is not None else None,
                     "obj": first, "filler": None}
        self.selected_uid: str | None = first["uid"] if first is not None else None
        self.nodes_selected: list = []   # pick tuples (kind, key), newest last
        self.select_mode = True
        self.pure_select = False     # 'q': selection without the transform gizmo
        self.show_link_helpers = True
        self.next_topic_idx = 0
        self.gizmo = Gizmo()
        self._gizmo_dragging = False
        self._text_cache = {}
        self._text_gc = []          # buffers awaiting release inside a GL callback
        self.face = None
        self.pose_hist = PoseHistory()
        self.tour_last = None
        self.axis_marker = [0.0, 0.0]
        # insertion-helper height: ground by default; a splat pivot click
        # floats it to the clicked splat's y (viewport_splat_pick)
        self.axis_marker_y = 0.5
        # True while the helper is FLOATED off the ground (splat pivot): Add
        # Topic then places the topic AT the helper, height included.
        self.axis_marker_floats = False
        self.sao_enabled = True
        self.fog_enabled = True       # Camera ▸ Black Fog (§9): exp2 depth fog
        # Fog shape (Camera ▸ Fog Settings…, 2026-12-26): live render settings
        # mirrored by render/fog.py's uniforms; scene.json `camera_view` restores
        # them per scene, absent key = these spec defaults (old scenes unchanged).
        self.fog_color = list(WORLD.fog_color)
        self.fog_density = WORLD.fog_density_exp2
        self.fog_falloff = WORLD.fog_falloff
        self.fog_opacity = WORLD.fog_opacity
        self.fog_min_distance = WORLD.fog_min_distance
        self.fog_max_distance = WORLD.fog_max_distance
        self._u_time = 0.0
        # ---- video-distill seek (§6.14): source path + scene folder (set on load)
        self.source_video = ""
        self.scene_dir = ""
        self.triggers = []                   # §6.20 scene rules (set on load)
        self.video_seek = True
        self._hover_seek_hint = None          # §6.14 hover-hint de-dupe (MetaMixin)
        # ---- GLB asset subsystem (Phase 12)
        self.asset_manifest = []
        self.asset_nodes = []
        self._asset_payloads = {}
        self._asset_files = {}        # path -> sha, avoids re-parsing known files
        self._asset_queue = []
        self._asset_jobs = {}         # manifest path -> _GlbJob (decode off-thread)
        self._asset_orphans = []      # jobs whose manifest path was re-issued
        self._asset_pool = QThreadPool()
        self._asset_pool.setMaxThreadCount(2)   # GIL + RAM friendly
        self._asset_gpu = GpuCache(4 * 1024 ** 3, self._asset_alloc, self._asset_free)
        # ---- Gaussian splat subsystem (splat plan M3) — kind=="splat" entries
        # ride asset_nodes; payloads/GPU records live in these caches instead.
        self._splat_payloads = {}
        self._splat_files = {}
        self._splat_queue = []
        self._splat_decoders = {}
        self._splat_bundles = {}      # manifest file -> SplatBundleMixin state
        self._splat_sort = {}         # id(node) -> (mvp f4, order u4|None, ring)
        self._gpu_sorter = None       # GpuSplatSorter once GL context exists
        self.splat_sh_degree = splat_sh_degree()      # config/mindmap.json, read at startup
        self.splat_lod_bundles = splat_lod_bundles()
        self.splat_atlas = splat_atlas()              # "auto"|"off"|"draw"|"check"
        self.splat_lod_density = splat_lod_density()
        self.splat_lod_budget = splat_lod_budget()
        self.splat_lod_cpu_bytes = splat_lod_cpu_cache_bytes()
        self._splat_gpu = GpuCache(splat_gpu_cache_bytes(), self._splat_alloc, self._splat_free)
        self._frame_no = 0
        self._asset_draws_budget = 0
        self.asset_stats = {"loaded": 0, "quarantined": [], "drawn_parts": 0,
                            "culled_nodes": 0, "pending": 0, "healed": []}
        self._pl_count, self._pl_pos, self._pl_col = 0, [(0.0, -9999.0, 0.0)] * 24, \
            [(0.0, 0.0, 0.0)] * 24
        self.perf_frames = 0
        self._perf_count = 0
        self._perf_ms = 0.0
        self._perf_last = None
        self.on_perf = None
        self._drag = None  # (button, x, y)
        self._geo = {}
        self._mask_gpu = {}         # "sha:part" -> silhouette mask vao (outline pass)
        self.hist_init()          # undo/redo stacks (app/history.py)
        # D24: True only while the widget's GL context is CURRENT (inside
        # initializeGL/paintGL or an explicit makeCurrent block). Anything that
        # creates or releases GL objects checks this and defers to paint if False.
        self._gl_current = False
        self._timer = QTimer(self)
        self._timer.setTimerType(Qt.PreciseTimer)  # 8 ms tick -> 120 Hz-capable animation
        self._timer.timeout.connect(self._tick)
        self._last_ms = 0
        QTimer.singleShot(50, lambda: self._timer.start(8))
    # ------------------------------------------------------------------ GL setup
    def initializeGL(self):
        self._gl_current = True
        try:
            self._init_gl_inner()
        except Exception:
            import traceback
            from pathlib import Path as _P0
            _P0.home().joinpath("mm_initgl_error.txt").write_text(traceback.format_exc())
            raise
        finally:
            self._gl_current = False

    def _init_gl_inner(self):
        self.ctx = moderngl.create_context()
        self.p_lambert = self.ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_LAMBERT)
        self.p_text = self.ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_TEXT)
        self.p_basic = self.ctx.program(vertex_shader=VERT_BASIC, fragment_shader=FRAG_BASIC)
        self.p_ground = self.ctx.program(vertex_shader=VERT_GROUND, fragment_shader=FRAG_GROUND)
        self.p_glitch = self.ctx.program(vertex_shader=VERT_GLITCH, fragment_shader=FRAG_GLITCH)
        self.p_mask = self.ctx.program(vertex_shader=VERT_MASK, fragment_shader=FRAG_MASK)
        self.p_seloutline = self.ctx.program(vertex_shader=VERT_QUAD,
                                             fragment_shader=FRAG_SEL_OUTLINE)
        self.p_seloutline["uScene"].value = 0
        self.p_seloutline["uSel"].value = 1
        self.p_sao = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_SAO)
        self.p_vblur = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_BLUR)
        self.p_hblur = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_BLUR)
        self.p_comp = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_COMPOSITE)
        quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self._quad_vaos = {}
        for p in (self.p_sao, self.p_vblur, self.p_hblur, self.p_comp,
                  self.p_seloutline):
            self._quad_vaos[id(p)] = self.ctx.vertex_array(p, [(quad, "2f", "in_xy")])
        # blur configuration (three BlurShaderUtils.configure, radius 8 stddev 4)
        w = blur_weights()
        self.p_vblur["uWeights"].value = w
        self.p_vblur["uOffsets"].value = blur_offsets(direction=(0.0, 1.0))
        self.p_hblur["uWeights"].value = w
        self.p_hblur["uOffsets"].value = blur_offsets(direction=(1.0, 0.0))
        self.p_sao["uDepth"].value = 0
        self.p_vblur["uDiffuse"].value = 0
        self.p_vblur["uDepth"].value = 1
        self.p_hblur["uDiffuse"].value = 0
        self.p_hblur["uDepth"].value = 1
        self.p_comp["uColor"].value = 0
        self.p_comp["uMask"].value = 1
        self.p_comp["uCov"].value = 2
        self._quad_buf = quad
        # textured-draw program for GLB assets (Phase 12). The radial widget
        # (Phase 10) that used to sit here is retired — see mindmap.render.widget.
        self.p_tex = self.ctx.program(vertex_shader=VERT_TEX, fragment_shader=FRAG_TEX)
        # gaussian splat program set (splat plan M2) — SplatGpu records share it
        self.p_splat = self.ctx.program(vertex_shader=VERT_SPLAT,
                                        fragment_shader=FRAG_SPLAT)
        self._gpu_sorter = None
        self.p_splat_attr = None
        self._splat_init_gl()          # GL 4.3 probe for the compute sorter
        # TDR guard (render/glinfo): the config caches can sum past physical
        # VRAM (budget 16 M + caches 10 GB on a 6 GB card paged the whole
        # scene during navigation and reset the driver, 2026-12-19) — cap
        # both budgets by what the driver reports free, context-live here.
        from mindmap.render.glinfo import clamp_cache_bytes
        clamp_cache_bytes(self._asset_gpu)
        clamp_cache_bytes(self._splat_gpu)
        # F3: the slim attribute program only where the compute pre-pass can
        # fill its texture; compile failure degrades to the fat program.
        if self._gpu_sorter is not None:
            try:
                self.p_splat_attr = self.ctx.program(
                    vertex_shader=VERT_SPLAT_ATTR,
                    fragment_shader=FRAG_SPLAT)
                self.p_splat_attr["u_tex_attr"].value = 0
                set_fog_uniforms(self.p_splat_attr, self)
            except Exception:                      # noqa: BLE001 — optional
                self.p_splat_attr = None
        v, n = _cube_geometry()
        self._geo["cube_vbo"] = self.ctx.buffer(v.tobytes())
        self._geo["cube_nbo"] = self.ctx.buffer(n.tobytes())
        # two separate buffers => explicit VAO (simple_vertex_array assumes interleaving)
        self._cube_vao = self.ctx.vertex_array(
            self.p_lambert,
            [(self._geo["cube_vbo"], "3f", "in_position"),
             (self._geo["cube_nbo"], "3f", "in_normal")],
        )
        self._cube_vao_glitch = self.ctx.vertex_array(
            self.p_glitch, [(self._geo["cube_vbo"], "3f", "in_position")])
        # selection silhouette mask (viewport_outline.py)
        self._cube_vao_mask = self.ctx.vertex_array(
            self.p_mask, [(self._geo["cube_vbo"], "3f", "in_position")])
        self.ctx.enable(moderngl.DEPTH_TEST)
        from pathlib import Path as _P
        self.face = TypeFace(_P(__file__).resolve().parent.parent / "data" / "fonts" /
                             "helvetiker_bold.typeface.json")
        self._rebuild_dynamic()
        self._rebuild_filler_gpu()
        self._filler_dirty = None
        self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = (self.select_mode
                              and self.gizmo.target is not None
                              and not self.pure_select)

    def resizeGL(self, w, h):
        ctx = self.ctx
        if ctx:
            ctx.viewport = (0, 0, w, h)

    # ------------------------------------------------------------------ qt events
    def mousePressEvent(self, e):
        if self._ov_guard_press(e):   # overlay playback: click dismisses
            return
        if not self.ctx:
            return
        if self.walk.active and e.button() == Qt.RightButton:
            self.walk.prime_look()      # seed look delta; no pan/orbit drag
            return
        x, y = e.position().x(), e.position().y()
        if self.splat_pivot_press(e):   # Ctrl+click splat pivot (any mode)
            return
        if e.button() == Qt.LeftButton and self.select_mode and self.gizmo.visible and not self.edit_locked:
            o, d = self._ray(x, y)
            h = self.gizmo.pick(o, d, np.array(self.camera.position()))
            if h is not None:
                self._gizmo_dragging = True
                self.begin_edit()     # one undo step per drag gesture
                self.gizmo.begin_drag(h, o, d, np.array(self.camera.position()))
                self.update()
                return
        self._drag = (e.button(), x, y)
        if e.button() == Qt.LeftButton:
            # 2026-12-25: pick + apply + game click-report extracted to
            # PickMixin.select_with_click (viewport.py sits at the 500-line cap)
            self.select_with_click(x, y, bool(e.modifiers() & Qt.ShiftModifier))

    def mouseMoveEvent(self, e):
        if self._ov_guard_move():
            return
        x, y = e.position().x(), e.position().y()
        if self._gizmo_dragging:
            o, d = self._ray(x, y)
            if self.gizmo.drag(o, d, np.array(self.camera.position())):
                kind = self._sel["kind"]
                if kind == "filler":
                    self._filler_dirty = self._sel["filler"][0]
                elif kind == "asset":
                    self._asset_recompute(self._sel["obj"])
                elif kind in ("topic", "link"):
                    # link = arrow anchor pinned by the drag; curve follows live
                    self._rebuild_dynamic()
            self.update()
            return
        if self.walk.active:
            # Walk mode: RIGHT-drag looks (cursor stays centred while held);
            # with no button down the cursor is free so hovering the gizmo and
            # left-click editing keep working — walking never blocks editing.
            if e.buttons() & Qt.RightButton:
                if self.walk.look(e):
                    self.update()
                return
            if self.select_mode and self.gizmo.visible and self._drag is None:
                o, d = self._ray(x, y)
                self.gizmo.hover = self.gizmo.pick(o, d, np.array(self.camera.position()))
                self.update()
            return
        if self.select_mode and self.gizmo.visible and self._drag is None:
            o, d = self._ray(x, y)
            self.gizmo.hover = self.gizmo.pick(o, d, np.array(self.camera.position()))
            hint = self.hover_hint(x, y)          # §6.14 seekable-topic status cue
            if hint:
                self.on_status(hint)
            self.update()
        if not self._drag:
            return
        b, lx, ly = self._drag
        dx, dy = x - lx, y - ly
        if b == Qt.RightButton:
            self.camera.orbit(dx, dy, self.height())
        elif b == Qt.LeftButton:
            self.camera.pan(dx, dy, self.height())
        elif b == Qt.MiddleButton:
            # app extension (D25): middle-drag pans the view up / down
            self.camera.pan_vertical(dy, self.height())
        self._drag = (b, x, y)
        self.update()

    def mouseReleaseEvent(self, e):
        if self._gizmo_dragging:
            self._gizmo_dragging = False
            self.gizmo.end_drag()
            if self._sel["kind"] == "filler":
                self._filler_dirty = self._sel["filler"][0]
            self.end_edit()       # pushes only if the drag actually changed
            self.update()         # the scene (handle click = no entry)
        self._drag = None

    def mouseDoubleClickEvent(self, e):
        if self._ov_guard_press(e):
            return
        if self.walk.active:
            if self.splat_pivot_double(e):   # pivot + turn to face the splat
                return
            # Editing stays alive while walking: a double-click may still
            # release a dragged link arrow, but the fly-to tween would steal
            # the camera rig (disarming the walker) — navigation is skipped.
            sel = self.pick_click(e.position().x(), e.position().y(), False)
            if sel and sel[0] == "link" and self.release_link_arrow(sel[1]):
                self._select_at(sel)
                self.on_status("link arrow released to midpoint")
            return
        sel = self.pick_click(e.position().x(), e.position().y(), False)
        if sel:
            kind, key = sel
            if kind == "link" and self.release_link_arrow(key):
                self._select_at(sel)      # gizmo re-centres on the midpoint
                self.on_status("link arrow released to midpoint")
                return
            self._select_at(sel)
            dest = self.sel_top_center()
            if dest is not None:
                self.fly_to(dest)
            label = (key.get("name", "asset") if kind == "asset"
                     else f"{key.get('a')} -> {key.get('b')}" if kind == "link"
                     else key)
            self.on_status(f"fly-to {label}")
            # a video-distill topic carries a source timestamp (§6.14): double-click
            # ALSO seeks the player there (non-destructive; fly still happens).
            # pick() returns ("topic", uid) — resolve the entity to read its time.
            if kind == "topic" and getattr(self, "video_seek", True):
                node = self._topic(key)
                tsec = node.get("time") if node is not None else None
                if tsec is not None:
                    self.seek_source_video(tsec)
        else:
            o, d = self._ray(e.position().x(), e.position().y())
            if self.move_marker_to_ground(o, d):
                self.on_status("insertion marker moved (Add Topic will place here)")

    def seek_source_video(self, seconds):
        """Open the scene's source video at `seconds` (video-distill maps only).
        Returns the launch result dict, or {opened:False} when unconfigured."""
        v = getattr(self, "source_video", "") or ""
        if not v:
            return {"opened": False, "message": "this scene has no source video"}
        import os as _os
        from mindmap.ai import videojump
        path = v if _os.path.isabs(v) else _os.path.join(
            getattr(self, "scene_dir", "") or ".", v)
        res = videojump.launch(path, float(seconds))
        self.on_status("video: " + res["message"])
        return res

    def wheelEvent(self, e):
        if self._ov_guard_wheel() or self._lod_play_scrub(e.angleDelta().y()):
            return
        if self.walk.active:
            self.walk.speed_step(e.angleDelta().y())
            self.update()
            return
        self.camera.wheel_dolly(e.angleDelta().y() * -1)
        self.update()

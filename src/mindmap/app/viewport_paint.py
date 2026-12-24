"""Scene painting for the viewport: fillers bake, link rebuild, paintGL sections.

Split out of app/viewport.py; composed into Viewport. The original paintGL
threads shared uniform state through consecutive draw passes (p_basic's
u_mvp/u_camera_pos are set once and reused by link/axis/wireframe), so the
sections below must keep the web-order: ground -> lights -> fillers -> assets
-> topics -> links/axis/wire -> text -> splats -> gizmo -> post chain.
(Splats moved AFTER the opaque passes: they are depth-tested and blend over
whatever is behind them; the splat coverage attachment tells the SAO
composite to skip their pixels — supersedes the original D-b ordering.
The Phase-10 radial widget draw was retired — D26.)
"""

from __future__ import annotations

import moderngl
import numpy as np

from mindmap.entities import AssetEntity, TopicEntity
from mindmap.io.scene_json import component_colors
from mindmap.render.gizmo import HOVER_COLOR, LINE_WIDTH_ROTATE
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.render.procedural import arrow as _arrow, box_edges as _box_edges
from mindmap.render.procedural import catmull as _catmull, cube_geometry as _cube_geometry
from mindmap.render.procedural import link_control
from mindmap.render.textgeom import build_text_mesh
from mindmap.render.thickline import draw_thick_segments
from mindmap.spec_constants import CAMERA, TOPIC, WORLD

# Max milliseconds _paint_text_labels will spend building NEW label meshes in
# one frame before streaming the rest into later frames (see that method).
TEXT_BUILD_BUDGET_MS = 60.0


class PaintMixin:
    """Viewport draw passes; needs self.ctx, self.p_* programs and self._geo."""

    # ------------------------------------------------------------------ fillers
    def _filler_bake(self, ci: int):
        """CPU-transform one cluster into a merged world-space vertex soup.

        Pragmatic choice over GL instancing: 500 boxes x 36 verts is tiny, gives
        one static buffer + one draw call per cluster, and sidesteps
        moderngl-version-specific divisor attribute grammar entirely. Re-baked
        on delete/duplicate (a few ms, interactive)."""
        v, n = _cube_geometry()
        rotm_identity = None
        verts_out = np.empty((len(self.fillers[ci]["cubes"]), 36, 3), "f4")
        norms_out = np.empty_like(verts_out)
        for j, c in enumerate(self.fillers[ci]["cubes"]):
            m = trs(position=c["pos"], rotation_euler=c.get("rot", (0, 0, 0)),
                    scale=c["scale"])
            r = m[:3, :3]
            verts_out[j] = v @ r.T + m[:3, 3]
            norms_out[j] = n @ r.T
        return verts_out.reshape(-1, 3), norms_out.reshape(-1, 3)

    def _rebuild_filler_gpu(self, ci=None):
        if self.ctx is None:
            return
        if not getattr(self, "_gl_current", False):
            # same D24 guard as _rebuild_dynamic: let paint do the churn
            self._filler_dirty = ci if ci is not None else "all"
            self.update()
            return
        cis = list(range(len(self.fillers))) if ci in (None, "all") else [ci]
        for k in cis:
            old = self._filler_gpu.pop(k, None)
            if old:
                old["vao"].release(); old["vbo"].release(); old["nbo"].release()
            if not (0 <= k < len(self.fillers)) or not self.fillers[k]["cubes"]:
                continue
            verts, norms = self._filler_bake(k)
            vbo = self.ctx.buffer(verts.tobytes())
            nbo = self.ctx.buffer(norms.tobytes())
            vao = self.ctx.vertex_array(self.p_lambert, [
                (vbo, "3f", "in_position"), (nbo, "3f", "in_normal")])
            self._filler_gpu[k] = {"vao": vao, "vbo": vbo, "nbo": nbo, "n": len(verts)}

    def _rebuild_dynamic(self):
        ctx = self.ctx
        if ctx is None or not getattr(self, "_gl_current", False):
            # D24 discipline: buffer/VAO churn needs the widget context CURRENT.
            # From a Qt event/key/button handler the context exists but is not
            # current, so release()/create calls run against stale handles and
            # can delete unrelated objects — that is what silently killed the
            # SAO fullscreen quad (shadows off, toggle dead) after a
            # color-apply followed by a scene load. Defer to paintGL instead.
            self._links_dirty = True
            if ctx is not None:
                self.update()
            return
        self._links_dirty = False
        # drop old dynamic buffers
        for k in ("lines_vbo", "lines_vao", "arrows_vbo", "arrows_vao",
                  "arrows_pin_vbo", "arrows_pin_vao", "edges_vbo", "edges_vao"):
            if k in self._geo:
                obj = self._geo.pop(k)
                try:
                    obj.release()
                except Exception:
                    pass
        line_pts, arrow_pts, pin_pts = [], [], []
        for lk in self.links:
            a = self._topic(lk["a"]); b = self._topic(lk["b"])
            if not a or not b:
                continue
            pa = np.array([a["pos"][0], a["pos"][1] + TOPIC.box_y_offset, a["pos"][2]])
            pb = np.array([b["pos"][0], b["pos"][1] + TOPIC.box_y_offset, b["pos"][2]])
            # helper = the curve CONTROL (web parity); the arrow seats on the
            # curve itself at P(0.5), so it always looks glued to the line.
            ctrl = link_control(pa, pb, lk.get("helper"))
            pts = _catmull(pa, ctrl, pb)
            for i in range(len(pts) - 1):
                line_pts.append(pts[i].tolist()); line_pts.append(pts[i + 1].tolist())
            half = len(pts) // 2
            q = pts[half]
            direction = pts[min(half + 1, len(pts) - 1)] - q   # tangent along the curve
            cone = _arrow(direction, q, size=TOPIC.arrow_scale[0] * 0.9)
            (pin_pts if lk.get("helper") is not None else arrow_pts).append(cone)
        self._line_count = len(line_pts)
        self._arrow_tris = sum(len(a) for a in arrow_pts)
        self._arrow_pin_tris = sum(len(a) for a in pin_pts)
        # Only build buffers/VAOs when there is data — an empty buffer is illegal
        # in moderngl ("the buffer cannot be empty"). Deleting the last linked
        # topic leaves zero links (deleting topic1 prunes both boot links), and
        # the counts stay 0, so _paint_link_overlay skips rendering below.
        if line_pts:
            self._geo["lines_vbo"] = ctx.buffer(np.array(line_pts, "f4").tobytes())
            self._geo["lines_vao"] = ctx.simple_vertex_array(
                self.p_basic, self._geo["lines_vbo"], "in_position")
        if arrow_pts:
            self._geo["arrows_vbo"] = ctx.buffer(np.vstack(arrow_pts).tobytes())
            self._geo["arrows_vao"] = ctx.simple_vertex_array(
                self.p_basic, self._geo["arrows_vbo"], "in_position")
        if pin_pts:
            self._geo["arrows_pin_vbo"] = ctx.buffer(np.vstack(pin_pts).tobytes())
            self._geo["arrows_pin_vao"] = ctx.simple_vertex_array(
                self.p_basic, self._geo["arrows_pin_vbo"], "in_position")

    # ------------------------------------------------------------------ painting
    def _apply_fog_uniform(self):
        """View ▸ Black Fog: one float gates the exp2 depth fog in the six
        fragment programs that apply it (topics, text, links/arrows, ground,
        GLB textures, splats). Written from paintGL only — the context must be
        current (D24) — and skipped while unchanged. Programs that never
        receive it (diag scripts) get the GL default 0.0 = fog ON, so the
        original look is untouched."""
        off = 0.0 if getattr(self, "fog_enabled", True) else 1.0
        if off == getattr(self, "_fog_off_applied", None):
            return
        self._fog_off_applied = off
        for p in (self.p_lambert, self.p_text, self.p_basic, self.p_ground,
                  self.p_tex, self.p_splat,
                  getattr(self, "p_splat_attr", None)):
            if p is not None:
                p["u_fog_off"].value = off

    def set_fog(self, enabled: bool) -> bool:
        """Flip the black fog; the paint pass applies the uniforms, then
        updates. Returns the new state (menu checkables sync on it)."""
        self.fog_enabled = bool(enabled)
        self.update()
        return self.fog_enabled

    def grab_next(self, path, on_done, meta=None):
        """Save the next painted frame (GL-side; grabFramebuffer() is unreliable
        for QOpenGLWidget from timers). Text labels bypass the streaming budget
        for this paint so a capture can never show labels mid-pop-in. `meta`:
        optional MindMapCamera dict -> embedded as a PNG tEXt chunk
        (app/snapshot.py, the F9 flow)."""
        self._grab = (path, on_done, meta)
        self._text_build_all = True
        self.update()

    def paintGL(self):
        ctx = self.ctx
        if ctx is None:
            return
        # The whole body runs with the context current, so anything it calls
        # (directly or later from an event handler) can key off this flag. (D24)
        self._gl_current = True
        try:
            self._paint_frame(ctx)
        finally:
            self._gl_current = False

    def _paint_frame(self, ctx):
        import time as _t
        _p0 = _t.perf_counter()
        # remember Qt's framebuffer for the present-blit (BEFORE we rebind to our RT)
        qt_fb = ctx.detect_framebuffer()
        dpr = self.devicePixelRatio()
        w, h = max(int(self.width() * dpr), 8), max(int(self.height() * dpr), 8)
        self._ensure_rt(w, h)
        self._rt_fbo.use()
        ctx.clear(*WORLD.background, 1.0, depth=1.0)
        # ctx.clear fills every attachment with the same colour; the splat
        # coverage channel must start at zero.
        self._rt_cov_clear.clear(color=(0.0, 0.0, 0.0, 0.0))
        self._rt_fbo.use()
        # the clip planes follow the camera (Edit ▸ Camera Clipping Planes…)
        proj = perspective(CAMERA.fov, w / h, self.camera.near, self.camera.far)
        eye = self.camera.position()
        view = look_at(eye, self.camera.target)
        mvp = (proj @ view)
        cam_np = np.array(eye, "f4")
        self._apply_fog_uniform()
        if getattr(self, "_links_dirty", False):
            self._rebuild_dynamic()

        self._paint_ground(ctx, mvp, cam_np)
        self._paint_topic_lights()
        # filler skyline (3 clusters, baked world-space geometry, 1 draw each)
        if getattr(self, "_filler_dirty", None) is not None:
            self._rebuild_filler_gpu(self._filler_dirty)
            self._filler_dirty = None
        self._paint_fillers(mvp, cam_np)
        # ---- GLB assets (Phase 12): frustum-culled, VRAM-budgeted ------------
        self._paint_assets(mvp, eye)
        self._paint_topic_boxes(mvp)
        self._paint_link_overlay(ctx, mvp, cam_np)
        self._paint_text_labels(ctx, mvp, cam_np)
        # ---- Gaussian splats (splat plan): opaque-first, splats blend over ---
        # everything they are nearer than (depth-tested, no depth write); the
        # coverage attachment tells the SAO composite to skip those pixels.
        self._paint_splats(mvp, view, eye)
        self._paint_diag(mvp, eye)
        self._paint_lod_rings(mvp, eye)
        self._paint_zone_boxes(mvp, eye)
        self._paint_gizmo(ctx, eye, mvp)
        # selection silhouette mask (stroke added in the post chain)
        self._paint_selection_mask(ctx, w, h, mvp)
        # ---- post chain + present + grab + perf (Phase 9/12) -----------------
        self._paint_post(ctx, w, h, proj, qt_fb, _p0)

    def _paint_ground(self, ctx, mvp, cam_np):
        gx = 4000.0
        gverts = np.array([[-gx, 0, -gx], [gx, 0, -gx], [gx, 0, gx],
                           [-gx, 0, -gx], [gx, 0, gx], [-gx, 0, gx]], "f4")
        buf = ctx.buffer(gverts.tobytes())
        vao = ctx.simple_vertex_array(self.p_ground, buf, "in_position")
        self.p_ground["u_mvp"].write(mb(mvp))
        self.p_ground["u_camera_pos"].write(cam_np.tobytes())
        vao.render(moderngl.TRIANGLES)
        buf.release(); vao.release()

    def _paint_topic_lights(self):
        # per-entity point lights (topics + GLB assets, Phase 13). The light
        # position / colour math lives on SceneEntity, so both kinds contribute
        # through the same code and a future entity kind is picked up for free.
        # Built inline (no helper call) so the paint stub stays minimal.
        pl_pos, pl_col = [], []
        # invisible entities contribute no light (h key, §6.21) — topics checked
        # here, assets by the filter below
        ents = [TopicEntity.of(t) for t in getattr(self, "topics", [])
                if t.get("visible", True)]
        ents += [AssetEntity.of(n) for n in getattr(self, "asset_nodes", [])
                 if n.get("state") == "ready" and n.get("visible", True)]
        for e in ents:
            if not e.light_on() or len(pl_pos) >= 24:
                continue
            pl_pos.append(tuple(float(v) for v in e.light_position()))
            pl_col.append(tuple(float(c) for c in e.light_color()))
        n_pl = len(pl_pos)
        while len(pl_pos) < 24:
            pl_pos.append((0.0, -9999.0, 0.0))
            pl_col.append((0.0, 0.0, 0.0))
        for prog in (self.p_lambert, self.p_text):
            prog["uPlCount"].value = n_pl
            prog["uPlPos"].value = pl_pos
            prog["uPlCol"].value = pl_col
        self._pl_count, self._pl_pos, self._pl_col = n_pl, pl_pos, pl_col

    def _light_entities(self):
        """Topics first (parity order), then lit assets — one shared light pool.
        Hidden entities (h key, §6.21) contribute nothing."""
        ents = [TopicEntity.of(t) for t in getattr(self, "topics", [])
                if t.get("visible", True)]
        ents += [AssetEntity.of(n) for n in getattr(self, "asset_nodes", [])
                 if n.get("state") == "ready" and n.get("visible", True)]
        return [e for e in ents if e.light_on()]

    def _paint_fillers(self, mvp, cam_np):
        self.p_lambert["u_mvp"].write(mb(mvp))
        self.p_lambert["u_camera_pos"].write(cam_np.tobytes())
        self.p_lambert["u_model"].write(mb(np.eye(4, dtype="f4")))
        self.p_lambert["uEm"].value = 0.04
        for ci in range(len(self.fillers)):
            g = self._filler_gpu.get(ci)
            if not g:
                continue
            self.p_lambert["u_color"].write(
                np.array(self.fillers[ci]["colors"], "f4").tobytes())
            g["vao"].render(moderngl.TRIANGLES)

    def _paint_topic_boxes(self, mvp):
        self.p_lambert["uEm"].value = 0.55
        self.p_glitch["u_mvp"].write(mb(mvp))
        self.p_glitch["u_time"].value = self._u_time
        for t in self.topics:
            if not t.get("visible", True):
                continue                         # hidden by h (§6.21)
            model = trs(position=(t["pos"][0], t["pos"][1] + TOPIC.box_y_offset, t["pos"][2]),
                        rotation_euler=t.get("rot", (0, 0, 0)), scale=t["scale"])
            if t.get("glitch"):
                self.p_glitch["u_model"].write(mb(model))
                self._cube_vao_glitch.render(moderngl.TRIANGLES)
                continue
            self.p_lambert["u_model"].write(mb(model))
            col = np.array(component_colors(t)["box"], "f4")
            self.p_lambert["u_color"].write(col.tobytes())
            self._cube_vao.render(moderngl.TRIANGLES)

    def _paint_link_overlay(self, ctx, mvp, cam_np):
        # links + arrows (emissive yellow; pinned arrows orange)
        self.p_basic["u_mvp"].write(mb(mvp))
        self.p_basic["u_camera_pos"].write(cam_np.tobytes())
        self.p_basic["u_color"].write(np.array(TOPIC.link_color, "f4").tobytes())
        if self._line_count:
            self._geo["lines_vao"].render(moderngl.LINES, vertices=self._line_count)
        if self.show_link_helpers and self._arrow_tris:
            self._geo["arrows_vao"].render(moderngl.TRIANGLES, vertices=self._arrow_tris)
        if self.show_link_helpers and self._arrow_pin_tris:
            self.p_basic["u_color"].write(
                np.array(TOPIC.arrow_pinned_color, "f4").tobytes())
            self._geo["arrows_pin_vao"].render(moderngl.TRIANGLES,
                                               vertices=self._arrow_pin_tris)

        # axis marker (insertion helper), 80 units, RGB=XYZ, at axis_marker;
        # y rides along since the walk-mode splat pivot can float it mid-air
        # (defaults to the old ground line 0.5)
        mx, mz = self.axis_marker
        my = float(getattr(self, "axis_marker_y", 0.5))
        for axis, color in (((1, 0, 0), (1, .25, .25)), ((0, 1, 0), (.3, 1, .3)), ((0, 0, 1), (.3, .5, 1))):
            s = TOPIC.axis_marker_size
            seg = ctx.buffer(np.array([[mx, my, mz],
                                       [mx + axis[0] * s, my + axis[1] * s, mz + axis[2] * s]], "f4").tobytes())
            vao = ctx.simple_vertex_array(self.p_basic, seg, "in_position")
            self.p_basic["u_color"].write(np.array(color, "f4").tobytes())
            vao.render(moderngl.LINES, vertices=2)
            vao.release(); seg.release()

        # selected LINK arrow keeps a small wire box — topics, filler cubes and
        # assets draw Blender-style silhouette hulls instead (see the
        # assets draw silhouette mask strokes instead (OutlineMixin.
        # _paint_selection_mask call in _paint_frame).
        sel_obj = self._sel.get("obj")
        if (sel_obj is not None and self.select_mode
                and self._sel.get("kind") == "link"):
            self.p_basic["u_color"].write(np.array([1, 1, 0], "f4").tobytes())
            bx = TOPIC.arrow_select_box
            e = _box_edges((bx, bx, bx)) + np.array(self._link_anchor(sel_obj), "f4")
            ebo = ctx.buffer(np.asarray(e, "f4").reshape(-1, 3).tobytes())
            vao = ctx.simple_vertex_array(self.p_basic, ebo, "in_position")
            vao.render(moderngl.LINES, vertices=24)
            vao.release(); ebo.release()

    def _text_gc_drain(self):
        """Release text buffers queued by set_message()/load_state(). Needs the
        context current — from a Qt handler the handles are stale (D24)."""
        if not (getattr(self, "_text_gc", None) and self.ctx
                and getattr(self, "_gl_current", False)):
            return
        for vb, nb in self._text_gc:
            try:
                vb.release(); nb.release()
            except Exception:
                pass
        self._text_gc = []

    def _text_entities(self):
        """Entities that should draw a label: every VISIBLE topic with text,
        plus every ready+visible asset with text. Shared via SceneEntity
        (Phase 13); hidden entities (h key, §6.21) paint no label."""
        ents = [TopicEntity.of(t) for t in getattr(self, "topics", [])
                if t.get("visible", True)]
        for n in getattr(self, "asset_nodes", []):
            if n.get("state") == "ready" and n.get("visible", True):
                ents.append(AssetEntity.of(n))
        return [e for e in ents if e.has_text()]

    def _live_text_keys(self) -> set:
        """Text-cache keys owned by a present entity — topics and assets alike."""
        keys = set()
        for t in getattr(self, "topics", []):
            if t.get("uid"):
                keys.add(t["uid"])
        for n in getattr(self, "asset_nodes", []):
            if n.get("uid"):
                keys.add(n["uid"])
        return keys

    def _paint_text_labels(self, ctx, mvp, cam_np):
        # ---- 3D text labels (Phase 4; shared by topics + assets in Phase 13) --
        # A cold cache would build every label INSIDE this paint: ~180 ms per
        # label, so opening a 110-topic scene froze the whole UI for tens of
        # seconds inside one paintGL (the loading wheel stalled mid-frame,
        # app/loading.py). Build only within a per-frame time budget and let
        # later frames stream the rest in; labels replace a stale message (a
        # user edit) are never deferred — one build is already responsive.
        import time as _t
        live = self._live_text_keys()
        for k in [k for k in self._text_cache if k not in live]:
            _m0, vb, nb = self._text_cache.pop(k)
            vb.release(); nb.release()
        self._text_gc_drain()
        self.p_lambert["u_mvp"].write(mb(mvp))
        self.p_lambert["u_camera_pos"].write(cam_np.tobytes())
        self.p_text["u_mvp"].write(mb(mvp))
        self.p_text["u_camera_pos"].write(cam_np.tobytes())
        self.p_text["uEm"].value = 0.55          # same emissive level as topic boxes
        self.p_text["uSpec"].value = 1.0         # bevel highlight strength
        self.p_text["uShin"].value = 42.0        # tight-ish glint along the fillet
        built_ms = 0.0
        streaming = False
        full = getattr(self, "_text_build_all", False)
        for e in self._text_entities():
            msg = e.message()
            key = e.text_key()
            entry = self._text_cache.get(key)
            if entry is None or entry[0] != msg:
                if entry is None and not full and built_ms > TEXT_BUILD_BUDGET_MS:
                    streaming = True             # no label this frame; next paints it
                    continue
                if entry is not None:
                    _m0, vb, nb = entry
                    vb.release(); nb.release()
                _b0 = _t.perf_counter()
                mesh = build_text_mesh(self.face, msg)
                built_ms += (_t.perf_counter() - _b0) * 1000.0
                if mesh is None:
                    continue
                vb = ctx.buffer(mesh["position"].tobytes())
                nb = ctx.buffer(mesh["normal"].tobytes())
                entry = (msg, vb, nb)
                self._text_cache[key] = entry
            _msg, vb, nb = entry
            m_txt = e.text_transform()           # topic chain, reproduced exactly
            if e.glitch():
                self.p_glitch["u_model"].write(mb(m_txt))
                tvao = ctx.vertex_array(self.p_glitch, [(vb, "3f", "in_position")])
            else:
                self.p_text["u_model"].write(mb(m_txt))
                self.p_text["u_color"].write(
                    np.array(e.colors()["text"], "f4").tobytes())
                tvao = ctx.vertex_array(self.p_text, [(vb, "3f", "in_position"),
                                                      (nb, "3f", "in_normal")])
            tvao.render(moderngl.TRIANGLES)
            tvao.release()
        if streaming:
            # labels left for the budget: ask for another frame to stream them in
            self.update()
        elif full:
            self._text_build_all = False

    def _paint_gizmo(self, ctx, eye, mvp):
        # ---- transform gizmo (Phase 6) --------------------------------------
        prims = self.gizmo.primitives(eye)
        if prims:
            gc = self.gizmo.center()
            active = self.gizmo.active_handle()
            self.p_basic["u_mvp"].write(mb(mvp))
            self.p_basic["u_camera_pos"].write(np.array(gc, "f4").tobytes())
            ctx.disable(moderngl.DEPTH_TEST)
            for verts, kind, axis, mode, col in prims:
                if self.gizmo.hover == (kind, axis) or active == (kind, axis):
                    col = HOVER_COLOR
                if kind == "circle":
                    # rotate rings: p_basic.line_width is a no-op on core
                    # profiles, so they thicken as screen-space ribbons
                    # (LINE_WIDTH_ROTATE counts logical pixels)
                    draw_thick_segments(self, mvp, verts, col, LINE_WIDTH_ROTATE)
                    continue
                self.p_basic["u_color"].write(np.array(col, "f4").tobytes())
                gbuf = ctx.buffer(verts.tobytes())
                gvao = ctx.simple_vertex_array(self.p_basic, gbuf, "in_position")
                gvao.render(moderngl.LINES if mode == "lines" else moderngl.TRIANGLES,
                            vertices=len(verts))
                gvao.release(); gbuf.release()
            ctx.enable(moderngl.DEPTH_TEST)

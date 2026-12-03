"""Viewport — QOpenGLWidget + moderngl preview renderer.

Phase-0/8 hybrid: proves the Qt<->moderngl context bridge (the riskiest spike
in the plan) AND renders a recognizable mind-map preview: fog, procedural grid
ground, topic boxes with the spec light rig, link curves with arrow cones,
selection wireframe, axis marker, the web camera button-scheme and tweens.

NOT yet: MeshStandardMaterial GGX parity, SAO post chain, 3D text, transform
gizmo, radial widget, fillers. Those follow per PLAN §7 Phases 1-9.
"""

from __future__ import annotations

import math
from pathlib import Path

import moderngl
import numpy as np
from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtOpenGLWidgets import QOpenGLWidget

from mindmap.render.camera import OrbitCamera
from mindmap.render.gizmo import HOVER_COLOR, Gizmo
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.render.textgeom import build_text_mesh
from mindmap.render.tween import Tween, TweenSystem
from mindmap.render.typeface import TypeFace
from mindmap.spec_constants import CAMERA, TWEEN, TOPIC, WORLD

# -----------------------------------------------------------------------------
# preview scene data (boot content per docs/parity-spec.md §6; fillers omitted)

def boot_topics() -> list[dict]:
    p = [
        {"uid": "topic1", "pos": [-100, 70, -190], "rot": [0, 0, 0], "scale": [50, 100, 50], "color": (1.0, 0.0, 0.0), "message": "Topic 1\nEdited Stuff"},
        {"uid": "subtopic1", "pos": [-100, 30, -200], "rot": [0, 0, 0], "scale": [45, 50, 50], "color": (0.5, 0.0, 0.0), "message": "SubTopic 1"},
        {"uid": "topic2", "pos": [200, 70, -190], "rot": [0, 0, 0], "scale": [50, 100, 50], "color": (0.0, 1.0, 0.0), "message": "Topic 2\nComponents"},
        {"uid": "topic3", "pos": [150, 70, 190], "rot": [0, 0, 0], "scale": [50, 100, 50], "color": (0.5, 0.9, 1.0), "message": "Topic 3\nSecurity"},
    ]
    for t in p:
        t["light_off"] = False
    return p


def boot_links() -> list[dict]:
    # createLine(): topics[0]-topics[3] and topics[0]-topics[2]
    return [{"a": "topic1", "b": "topic3"}, {"a": "topic1", "b": "topic2"}]


# -----------------------------------------------------------------------------
# shaders (preview fidelity; GGX/SAO replacement in Phase 4/9)

VERT_LAMBERT = """
#version 330
in vec3 in_position;
in vec3 in_normal;
uniform mat4 u_mvp;
uniform mat4 u_model;
out vec3 v_world;
out vec3 v_normal;
void main() {
    vec4 wp = u_model * vec4(in_position, 1.0);
    v_world = wp.xyz;
    v_normal = normalize(mat3(u_model) * in_normal);
    gl_Position = u_mvp * wp;
}
"""

FRAG_LAMBERT = f"""
#version 330
in vec3 v_world;
in vec3 v_normal;
uniform vec3 u_color;
uniform vec3 u_camera_pos;
out vec4 frag;

const vec3 FOG_COLOR = vec3({WORLD.fog_color[0]}, {WORLD.fog_color[1]}, {WORLD.fog_color[2]});
const float FOG_DENSITY = {WORLD.fog_density_exp2};

vec3 lambert_dir(vec3 L, vec3 lc, float li) {{
    return lc * li * max(dot(v_normal, -L), 0.0);
}}
void main() {{
    vec3 N = normalize(v_normal);
    vec3 amb = vec3(0.3333, 0.3333, 0.3333);              // AmbientLight 0x555555
    // DirectionalLight blue (0,0,1)x3 from (0,1500,1000)
    vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));
    vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));
    vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);
    vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);
    vec3 toPoint = vec3(0.0, 200.0, 200.0) - v_world;
    float pd = length(toPoint);
    vec3 cp = vec3(0.5) * 2.2 * max(dot(N, toPoint / pd), 0.0) / (1.0 + 0.004 * pd);
    // emissive core keeps topics neon like the web render
    vec3 base = u_color * (0.55 + 0.45 * max(dot(N, vec3(0.2, 1.0, 0.4)), 0.0));
    vec3 col = base * (amb + c1 + c2 + cp) * 0.35 + u_color * 0.55;
    float depth = length(v_world - u_camera_pos);
    float fog = 1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth);
    frag = vec4(mix(col, FOG_COLOR, fog), 1.0);
}}
"""

VERT_BASIC = """
#version 330
in vec3 in_position;
uniform mat4 u_mvp;
out vec3 v_world;
void main() {
    v_world = in_position;
    gl_Position = u_mvp * vec4(in_position, 1.0);
}
"""

FRAG_BASIC = f"""
#version 330
in vec3 v_world;
uniform vec3 u_color;
uniform vec3 u_camera_pos;
out vec4 frag;
void main() {{
    float depth = length(v_world - u_camera_pos);
    float fog = 1.0 - exp(-{WORLD.fog_density_exp2} * {WORLD.fog_density_exp2} * depth * depth);
    frag = vec4(mix(u_color, vec3(0.0), fog), 1.0);
}}
"""

VERT_GROUND = """
#version 330
in vec3 in_position;
uniform mat4 u_mvp;
out vec3 v_world;
void main() {
    v_world = in_position;
    gl_Position = u_mvp * vec4(in_position, 1.0);
}
"""

FRAG_GROUND = f"""
#version 330
in vec3 v_world;
uniform vec3 u_camera_pos;
out vec4 frag;
void main() {{
    float cell = 48.0;
    vec2 g = abs(fract(v_world.xz / cell + 0.5) - 0.5) / max(fwidth(v_world.xz / cell), 1e-5);
    float line = 1.0 - min(min(g.x, g.y) / 1.2, 1.0);
    vec3 base = vec3(0.012, 0.010, 0.13);
    vec3 col = mix(base, vec3(0.08, 0.55, 0.95), line * 0.85);
    float depth = length(v_world - u_camera_pos);
    float fog = 1.0 - exp(-{WORLD.fog_density_exp2} * {WORLD.fog_density_exp2} * depth * depth);
    frag = vec4(mix(col, vec3(0.0), fog), 1.0);
}}
"""


def _cube_geometry():
    """Unit cube centered at origin, flat normals, 36 verts."""
    faces = [
        ((0, 0, 1), [(1, -1, 1), (1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, 1, 1), (-1, -1, 1)]),
        ((0, 0, -1), [(-1, -1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)]),
        ((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, 1), (1, 1, -1), (-1, 1, -1)]),
        ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
        ((1, 0, 0), [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, -1), (1, 1, 1), (1, -1, 1)]),
        ((-1, 0, 0), [(-1, -1, 1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1), (-1, -1, -1), (-1, 1, -1)]),
    ]
    verts, normals = [], []
    for n, tris in faces:
        for v in tris:
            verts.append([c * 0.5 for c in v])
            normals.append(list(n))
    return np.array(verts, "f4"), np.array(normals, "f4")


def _box_edges(scale):
    s = np.array(scale) * 0.5 * 1.04
    pts = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
           (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4),
             (0, 4), (1, 5), (2, 6), (3, 7)]
    out = []
    for a, b in edges:
        out.append([pts[a][i] * s[i] for i in range(3)])
        out.append([pts[b][i] * s[i] for i in range(3)])
    return np.array(out, "f4")


def _catmull(p0, p1, p2, n=TOPIC.link_segments):
    """Points along a Catmull-Rom through 3 controls (like three's curve in web app)."""
    p0, p1, p2 = map(lambda p: np.array(p, "f8"), (p0, p1, p2))
    pts = []
    for i in range(n + 1):
        t = i / n
        # quadratic-style interpolation matching the web midpoint curve
        a = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2
        pts.append(a)
    return np.array(pts, "f4")


def _arrow(dirv, origin, size=1.0):
    """Cone along dirv (like the merged cone+cylinder arrow at scale 5)."""
    dirv = np.array(dirv, "f8")
    dirv = dirv / max(np.linalg.norm(dirv), 1e-6)
    up = np.array([0.0, 0.0, 1.0]) if abs(dirv[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = np.cross(up, dirv); x /= np.linalg.norm(x)
    y = np.cross(dirv, x)
    r, h = 1.0 * size, 2.0 * size
    segs = 10
    verts = []
    tip = dirv * h * 1.75
    for i in range(segs):
        a0, a1 = 2 * math.pi * i / segs, 2 * math.pi * (i + 1) / segs
        c0 = x * math.cos(a0) * r + y * math.sin(a0) * r
        c1 = x * math.cos(a1) * r + y * math.sin(a1) * r
        verts += [(c0 + dirv * 0.0).tolist(), (c1 + dirv * 0.0).tolist(), tip.tolist()]
    return np.array(verts, "f4") + np.array(origin, "f4")


class Viewport(QOpenGLWidget):
    def __init__(self, on_status=None, parent=None):
        super().__init__(parent)
        fmt = QSurfaceFormat()
        fmt.setVersion(3, 3)
        fmt.setProfile(QSurfaceFormat.CoreProfile)
        QSurfaceFormat.setDefaultFormat(fmt)
        self.on_status = on_status or (lambda msg: None)
        self.ctx: moderngl.Context | None = None
        self.camera = OrbitCamera()
        self.tweens = TweenSystem()
        self.topics = boot_topics()
        self.links = boot_links()
        self.selected_uid: str | None = "topic1"
        self.nodes_selected: list[str] = []
        self.select_mode = True
        self.show_link_helpers = True
        self.next_topic_idx = 0
        self.gizmo = Gizmo()
        self._gizmo_dragging = False
        self._text_cache = {}
        self.face = None
        self._drag = None  # (button, x, y)
        self._geo = {}
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._last_ms = 0
        QTimer.singleShot(50, lambda: self._timer.start(16))

    # ------------------------------------------------------------------ GL setup
    def initializeGL(self):
        self.ctx = moderngl.create_context()
        self.p_lambert = self.ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_LAMBERT)
        self.p_basic = self.ctx.program(vertex_shader=VERT_BASIC, fragment_shader=FRAG_BASIC)
        self.p_ground = self.ctx.program(vertex_shader=VERT_GROUND, fragment_shader=FRAG_GROUND)
        v, n = _cube_geometry()
        self._geo["cube_vbo"] = self.ctx.buffer(v.tobytes())
        self._geo["cube_nbo"] = self.ctx.buffer(n.tobytes())
        # two separate buffers => explicit VAO (simple_vertex_array assumes interleaving)
        self._cube_vao = self.ctx.vertex_array(
            self.p_lambert,
            [(self._geo["cube_vbo"], "3f", "in_position"),
             (self._geo["cube_nbo"], "3f", "in_normal")],
        )
        self.ctx.enable(moderngl.DEPTH_TEST)
        from pathlib import Path as _P
        self.face = TypeFace(_P(__file__).resolve().parent.parent / "data" / "fonts" /
                             "helvetiker_bold.typeface.json")
        self._rebuild_dynamic()
        self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = self.select_mode

    def _rebuild_dynamic(self):
        ctx = self.ctx
        # drop old dynamic buffers
        for k in ("lines_vbo", "lines_vao", "arrows_vbo", "arrows_vao", "edges_vbo", "edges_vao"):
            if k in self._geo:
                obj = self._geo.pop(k)
                try:
                    obj.release()
                except Exception:
                    pass
        line_pts, arrow_pts = [], []
        for lk in self.links:
            a = self._topic(lk["a"]); b = self._topic(lk["b"])
            if not a or not b:
                continue
            pa = np.array([a["pos"][0], a["pos"][1] + TOPIC.box_y_offset, a["pos"][2]])
            pb = np.array([b["pos"][0], b["pos"][1] + TOPIC.box_y_offset, b["pos"][2]])
            mid = (pa + pb) / 2
            mid[1] += TOPIC.link_mid_raise
            pts = _catmull(pa, mid, pb)
            for i in range(len(pts) - 1):
                line_pts.append(pts[i].tolist()); line_pts.append(pts[i + 1].tolist())
            direction = pts[11] - pts[10]
            arrow_pts.append(_arrow(direction, pts[10], size=TOPIC.arrow_scale[0] * 0.9))
        self._line_count = len(line_pts)
        self._arrow_tris = sum(len(a) for a in arrow_pts)
        flat = np.array(line_pts, "f4") if line_pts else np.zeros((0, 3), "f4")
        self._geo["lines_vbo"] = ctx.buffer(flat.tobytes())
        self._geo["lines_vao"] = ctx.simple_vertex_array(self.p_basic, self._geo["lines_vbo"], "in_position")
        stacked = np.vstack(arrow_pts) if arrow_pts else np.zeros((0, 3), "f4")
        self._geo["arrows_vbo"] = ctx.buffer(stacked.tobytes())
        self._geo["arrows_vao"] = ctx.simple_vertex_array(self.p_basic, self._geo["arrows_vbo"], "in_position")
        sel = self._topic(self.selected_uid)
        self._edges_scale = tuple(sel["scale"]) if sel else None
        self._edge_model_pos = (sel["pos"][0], sel["pos"][1] + TOPIC.box_y_offset, sel["pos"][2]) if sel else (0, 0, 0)

    def _topic(self, uid):
        return next((t for t in self.topics if t["uid"] == uid), None)

    # ------------------------------------------------------------------ painting
    def grab_next(self, path, on_done):
        """Save the next painted frame (GL-side; grabFramebuffer() is unreliable
        for QOpenGLWidget from timers)."""
        self._grab = (path, on_done)
        self.update()


    def _ensure_rt(self, w: int, h: int):
        """Explicit render-target FBO. We render OFFSCREEN then blit into whatever
        framebuffer Qt bound for the widget, so screen + grab read the SAME buffer
        (QOpenGLWidget's internal FBOs are not reliably readable in-paint on all
        drivers; the standalone diag proved the scene code itself is correct)."""
        if getattr(self, "_rt_size", None) != (w, h):
            for attr in ("_rt_fbo", "_rt_tex", "_rt_depth"):
                obj = getattr(self, attr, None)
                if obj is not None:
                    try:
                        obj.release()
                    except Exception:
                        pass
            self._rt_tex = self.ctx.texture((w, h), 4)
            self._rt_depth = self.ctx.depth_renderbuffer((w, h))
            self._rt_fbo = self.ctx.framebuffer(color_attachments=[self._rt_tex],
                                                depth_attachment=self._rt_depth)
            self._rt_size = (w, h)

    def paintGL(self):
        ctx = self.ctx
        if ctx is None:
            return
        # remember Qt's framebuffer for the present-blit (BEFORE we rebind to our RT)
        qt_fb = ctx.detect_framebuffer()
        dpr = self.devicePixelRatio()
        w, h = max(int(self.width() * dpr), 8), max(int(self.height() * dpr), 8)
        self._ensure_rt(w, h)
        self._rt_fbo.use()
        ctx.clear(*WORLD.background, 1.0, depth=1.0)
        proj = perspective(CAMERA.fov, w / h, CAMERA.near, CAMERA.far)
        eye = self.camera.position()
        view = look_at(eye, self.camera.target)
        mvp = (proj @ view)
        cam_np = np.array(eye, "f4")

        # ground
        gx = 4000.0
        gverts = np.array([[-gx, 0, -gx], [gx, 0, -gx], [gx, 0, gx],
                           [-gx, 0, -gx], [gx, 0, gx], [-gx, 0, gx]], "f4")
        buf = ctx.buffer(gverts.tobytes())
        vao = ctx.simple_vertex_array(self.p_ground, buf, "in_position")
        self.p_ground["u_mvp"].write(mb(mvp))
        self.p_ground["u_camera_pos"].write(cam_np.tobytes())
        vao.render(moderngl.TRIANGLES)
        buf.release(); vao.release()

        self.p_lambert["u_mvp"].write(mb(mvp))
        self.p_lambert["u_camera_pos"].write(cam_np.tobytes())
        for t in self.topics:
            model = trs(position=(t["pos"][0], t["pos"][1] + TOPIC.box_y_offset, t["pos"][2]),
                        rotation_euler=t.get("rot", (0, 0, 0)), scale=t["scale"])
            self.p_lambert["u_model"].write(mb(model))
            col = np.array(t["color"], "f4")
            if t.get("light_off"):
                col = col * 0.35
            self.p_lambert["u_color"].write(col.tobytes())
            self._cube_vao.render(moderngl.TRIANGLES)

        # links + arrows (emissive yellow)
        self.p_basic["u_mvp"].write(mb(mvp))
        self.p_basic["u_camera_pos"].write(cam_np.tobytes())
        self.p_basic["u_color"].write(np.array(TOPIC.link_color, "f4").tobytes())
        if self._line_count:
            self._geo["lines_vao"].render(moderngl.LINES, vertices=self._line_count)
        if self.show_link_helpers and self._arrow_tris:
            self._geo["arrows_vao"].render(moderngl.TRIANGLES, vertices=self._arrow_tris)

        # axis marker (insertion helper), 80 units, RGB=XYZ
        for axis, color in (((1, 0, 0), (1, .25, .25)), ((0, 1, 0), (.3, 1, .3)), ((0, 0, 1), (.3, .5, 1))):
            s = TOPIC.axis_marker_size
            seg = ctx.buffer(np.array([[0, 0, 0], [axis[0] * s, axis[1] * s, axis[2] * s]], "f4").tobytes())
            vao = ctx.simple_vertex_array(self.p_basic, seg, "in_position")
            self.p_basic["u_color"].write(np.array(color, "f4").tobytes())
            vao.render(moderngl.LINES, vertices=2)
            vao.release(); seg.release()

        # selection wireframe (BoxHelper yellow)
        if self.selected_uid and self.select_mode and self._edges_scale is not None:
            self.p_basic["u_color"].write(np.array([1, 1, 0], "f4").tobytes())
            e = _box_edges(self._edges_scale) + np.array(self._edge_model_pos, "f4")
            ebo = ctx.buffer(e.reshape(-1, 3).astype("f4").tobytes())
            vao = ctx.simple_vertex_array(self.p_basic, ebo, "in_position")
            vao.render(moderngl.LINES, vertices=24)
            vao.release(); ebo.release()

        # ---- 3D text labels (Phase 4) -------------------------------------
        for k in [k for k in self._text_cache if self._topic(k) is None]:
            _m0, vb, nb = self._text_cache.pop(k)
            vb.release(); nb.release()
        self.p_lambert["u_mvp"].write(mb(mvp))
        self.p_lambert["u_camera_pos"].write(cam_np.tobytes())
        for t in self.topics:
            msg = t.get("message") or ""
            if not msg:
                continue
            entry = self._text_cache.get(t["uid"])
            if entry is None or entry[0] != msg:
                if entry is not None:
                    _m0, vb, nb = entry
                    vb.release(); nb.release()
                mesh = build_text_mesh(self.face, msg)
                if mesh is None:
                    continue
                vb = ctx.buffer(mesh["position"].tobytes())
                nb = ctx.buffer(mesh["normal"].tobytes())
                entry = (msg, vb, nb)
                self._text_cache[t["uid"]] = entry
            _msg, vb, nb = entry
            sx, sy, sz = t["scale"]
            cx, cy, cz = t["pos"][0], t["pos"][1] + TOPIC.box_y_offset + 0.16 * sy, t["pos"][2]
            m_txt = (trs(position=(cx, cy, cz), rotation_euler=t.get("rot", (0, 0, 0)))
                     @ trs(rotation_euler=(0.0, math.pi, 0.0))
                     @ trs(position=(0.0, 0.0, sz / 2.0 + 1.0))
                     @ np.diag([0.1, 0.1, 0.1, 1.0]))
            self.p_lambert["u_model"].write(mb(m_txt))
            self.p_lambert["u_color"].write(np.array(t["color"], "f4").tobytes())
            tvao = ctx.vertex_array(self.p_lambert, [(vb, "3f", "in_position"),
                                                     (nb, "3f", "in_normal")])
            tvao.render(moderngl.TRIANGLES)
            tvao.release()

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
                self.p_basic["u_color"].write(np.array(col, "f4").tobytes())
                gbuf = ctx.buffer(verts.tobytes())
                gvao = ctx.simple_vertex_array(self.p_basic, gbuf, "in_position")
                gvao.render(moderngl.LINES if mode == "lines" else moderngl.TRIANGLES,
                            vertices=len(verts))
                gvao.release(); gbuf.release()
            ctx.enable(moderngl.DEPTH_TEST)

        # present: blit render target -> Qt's bound framebuffer
        ctx.copy_framebuffer(qt_fb, self._rt_fbo)

        # pending frame grab (CI smoke / golden harness) — reads our own RT,
        # i.e. exactly what was blitted to screen this frame
        grab = getattr(self, "_grab", None)
        if grab:
            from PySide6.QtGui import QImage
            self._rt_fbo.use()
            path, on_done = grab
            self._grab = None
            try:
                data = self._rt_tex.read()
                arr = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1]
                img = QImage(arr.tobytes(), w, h, 4 * w, QImage.Format_RGBA8888).copy()
                ok = img.save(path, "PNG")
            except Exception as ex:
                print(f"[grab] {ex}")
                ok = False
            if on_done:
                on_done(path, ok)

    def resizeGL(self, w, h):
        ctx = self.ctx
        if ctx:
            ctx.viewport = (0, 0, w, h)

    # ------------------------------------------------------------------ ticking
    def _tick(self):
        import time
        now = time.perf_counter() * 1000
        dt = now - self._last_ms if self._last_ms else 16.0
        self._last_ms = now
        if self.tweens.active or getattr(self, "_grab", None):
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

    def fly_to(self, center, duration=TWEEN.dblclick_duration_ms):
        pos = tuple(np.array(center) + np.array(TWEEN.settle_offset))
        return self.tween_camera(target=tuple(center), position=pos, duration=duration)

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
    def _ray_aabb(o, d, mn, mx):
        tmin, tmax = -1e18, 1e18
        for i in range(3):
            if abs(d[i]) < 1e-12:
                if o[i] < mn[i] or o[i] > mx[i]:
                    return None
                continue
            ta = (mn[i] - o[i]) / d[i]
            tb = (mx[i] - o[i]) / d[i]
            tmin = max(tmin, min(ta, tb))
            tmax = min(tmax, max(ta, tb))
        if tmax >= max(tmin, 0.0):
            return tmin if tmin > 0 else tmax
        return None

    def pick(self, x, y):
        o, d = self._ray(x, y)
        best, best_t = None, 1e18
        for t in self.topics:
            ctr = np.array([t["pos"][0], t["pos"][1] + TOPIC.box_y_offset, t["pos"][2]])
            half = np.array(t["scale"], "f8") * 0.5
            tn = self._ray_aabb(o, d, ctr - half, ctr + half)
            if tn is not None and tn < best_t:
                best, best_t = t["uid"], tn
        return best

    # ------------------------------------------------------------------ qt events
    def mousePressEvent(self, e):
        if not self.ctx:
            return
        x, y = e.position().x(), e.position().y()
        if e.button() == Qt.LeftButton and self.select_mode and self.gizmo.visible:
            o, d = self._ray(x, y)
            h = self.gizmo.pick(o, d, np.array(self.camera.position()))
            if h is not None:
                self._gizmo_dragging = True
                self.gizmo.begin_drag(h, o, d, np.array(self.camera.position()))
                self.update()
                return
        self._drag = (e.button(), x, y)
        if e.button() == Qt.LeftButton:
            uid = self.pick(x, y)
            if e.modifiers() & Qt.ShiftModifier:
                if uid:
                    self.nodes_selected.append(uid)
                    if len(self.nodes_selected) > 2:
                        self.nodes_selected = self.nodes_selected[-2:]
                self.on_status(f"multi-select: {len(self.nodes_selected)}")
            else:
                self.nodes_selected = [uid] if uid else []
                if uid:
                    self.selected_uid = uid
                    self._rebuild_dynamic()
                    self.gizmo.attach(self._topic(uid))
                    self.gizmo.visible = self.select_mode
                    self.on_status(f"selected {uid}")
            self.update()

    def mouseMoveEvent(self, e):
        x, y = e.position().x(), e.position().y()
        if self._gizmo_dragging:
            o, d = self._ray(x, y)
            if self.gizmo.drag(o, d, np.array(self.camera.position())):
                self._rebuild_dynamic()
            self.update()
            return
        if self.select_mode and self.gizmo.visible and self._drag is None:
            o, d = self._ray(x, y)
            self.gizmo.hover = self.gizmo.pick(o, d, np.array(self.camera.position()))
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
            self.camera.dolly(1.0 + dy * 0.004)
        self._drag = (b, x, y)
        self.update()

    def mouseReleaseEvent(self, e):
        if self._gizmo_dragging:
            self._gizmo_dragging = False
            self.gizmo.end_drag()
            self.update()
        self._drag = None

    def mouseDoubleClickEvent(self, e):
        uid = self.pick(e.position().x(), e.position().y())
        if uid:
            t = self._topic(uid)
            self.selected_uid = uid
            self._rebuild_dynamic()
            self.gizmo.attach(t)
            self.gizmo.visible = self.select_mode
            self.fly_to((t["pos"][0], t["pos"][1], t["pos"][2]))
            self.on_status(f"fly-to {uid}")
        else:
            w, h = self.width(), max(self.height(), 1)
            self.on_status("dblclick ground: insertion marker move (Phase 6)")

    def wheelEvent(self, e):
        self.camera.wheel_dolly(e.angleDelta().y() * -1)
        self.update()

    # ------------------------------------------------------------------ public actions
    def toggle_select_mode(self) -> bool:
        self.select_mode = not self.select_mode
        self.gizmo.visible = self.select_mode and self.selected_uid is not None
        self._rebuild_dynamic()
        return self.select_mode

    def toggle_link_helpers(self) -> bool:
        self.show_link_helpers = not self.show_link_helpers
        return self.show_link_helpers

    def toggle_screen_panning(self) -> bool:
        self.camera.screen_space_panning = not self.camera.screen_space_panning
        return self.camera.screen_space_panning

    def light_toggle(self, uid=None):
        t = self._topic(uid or self.selected_uid)
        if t:
            t["light_off"] = not t["light_off"]
        return t

    def link_pair(self) -> bool:
        if len(self.nodes_selected) == 2 and all(self._topic(u) for u in self.nodes_selected):
            self.links.append({"a": self.nodes_selected[0], "b": self.nodes_selected[1]})
            self._rebuild_dynamic()
            return True
        return False

    def add_topic(self, message, color, add_light):
        self.next_topic_idx += 1
        uid = f"new{self.next_topic_idx}"
        t = {"uid": uid, "pos": list(TOPIC.default_position), "rot": [0.0, 0.0, 0.0],
             "scale": list(TOPIC.default_scale),
             "color": [float(x) for x in color], "message": message, "light_off": not add_light}
        self.topics.append(t)
        self.selected_uid = uid
        self._rebuild_dynamic()
        self.gizmo.attach(t)
        self.gizmo.visible = self.select_mode
        return t

    # ------------------------------------------------------------- gizmo api
    def gizmo_set_mode(self, mode: str):
        self.gizmo.enabled = True
        self.gizmo.set_mode(mode)
        if self.selected_uid is None and self.topics:
            self.selected_uid = self.topics[0]["uid"]
        self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = self.select_mode and self.gizmo.target is not None
        return self.gizmo.mode

    def gizmo_toggle_space(self) -> str:
        self.gizmo.space = "world" if self.gizmo.space == "local" else "local"
        return self.gizmo.space

    def duplicate_selected(self) -> str | None:
        src = self._topic(self.selected_uid)
        if src is None:
            return None
        self.next_topic_idx += 1
        dup = {"uid": f"dup{self.next_topic_idx}", "pos": list(src["pos"]),
               "rot": list(src.get("rot", [0, 0, 0])), "scale": list(src["scale"]),
               "color": list(src["color"]), "message": src.get("message", ""),
               "light_off": src.get("light_off", False)}
        self.topics.append(dup)
        self.selected_uid = dup["uid"]
        self._rebuild_dynamic()
        self.gizmo.attach(dup)
        self.gizmo.visible = self.select_mode
        return dup["uid"]

    def delete_selected(self) -> str | None:
        uid = self.selected_uid
        if uid is None:
            return None
        self.topics = [t for t in self.topics if t["uid"] != uid]
        self.links = [l for l in self.links if l["a"] != uid and l["b"] != uid]
        entry = self._text_cache.pop(uid, None)
        if entry and self.ctx:
            _m0, vb, nb = entry
            vb.release(); nb.release()
        self.selected_uid = self.topics[0]["uid"] if self.topics else None
        self._rebuild_dynamic()
        self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = self.select_mode and self.selected_uid is not None
        self.update()
        return uid

    def set_message(self, uid, msg):
        t = self._topic(uid)
        if t is None:
            return False
        t["message"] = msg
        entry = self._text_cache.pop(uid, None)
        if entry:
            _m, vb, nb = entry
            if self.ctx:
                vb.release(); nb.release()
        self.update()
        return True

    def save_state(self) -> dict:
        return {
            "_preview_format": True,
            "camera": {"position": list(self.camera.position())},
            "target": {"position": list(self.camera.target)},
            "topics": [{"uid": t["uid"], "posList": t["pos"], "rotation": t.get("rot", [0, 0, 0]),
                        "colorList": t["color"],
                        "scaleList": t["scale"], "message": t["message"],
                        "addLight": not t["light_off"]} for t in self.topics],
            "links": [{"parent": l["a"], "child": l["b"]} for l in self.links],
            "fillers": [],
        }

    @staticmethod
    def _vec3(v, default=(0.0, 0.0, 0.0)):
        """Accept web format (THREE.Vector3 JSON {x,y,z}) and preview format [x,y,z]."""
        if v is None:
            return list(default)
        if isinstance(v, dict):
            return [float(v.get(k, d)) for k, d in zip("xyz", default)]
        return [float(x) for x in v]

    def load_state(self, d: dict) -> int:
        topics = d.get("topics", [])
        self.topics = [{
            "uid": t.get("uid", f"t{n}"),
            "pos": list(t["posList"]),
            "rot": list(t.get("rotation", [0, 0, 0])),
            "scale": list(t["scaleList"]),
            "color": [float(x) for x in t["colorList"]], "message": t.get("message", ""),
            "light_off": not t.get("addLight", True),
        } for n, t in enumerate(topics)]
        if d.get("links"):
            self.links = [{"a": l.get("parent"), "b": l.get("child")}
                          for l in d["links"] if l.get("parent") and l.get("child")]
        else:
            self.links = [{"a": t.get("uid"), "b": lk.get("child")}
                          for t in topics for lk in t.get("links", [])]
        cam = d.get("camera", {}).get("position")
        tgt = d.get("target", {}).get("position")
        if cam:
            self.camera.set_state(self._vec3(cam), self._vec3(tgt))
        self.selected_uid = self.topics[0]["uid"] if self.topics else None
        for _m0, vb, nb in self._text_cache.values():
            if self.ctx:
                vb.release(); nb.release()
        self._text_cache.clear()
        self._rebuild_dynamic()
        self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = self.select_mode and self.selected_uid is not None
        self.update()
        return len(self.topics)

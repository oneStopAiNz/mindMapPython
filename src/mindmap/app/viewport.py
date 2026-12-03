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
import uuid
from pathlib import Path

import moderngl
import numpy as np
from PySide6.QtCore import QPoint, Qt, QTimer
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtOpenGLWidgets import QOpenGLWidget

from mindmap.assets.culler import aabb_visible, bounds_from_parts, frustum_planes
from mindmap.assets.glb import AssetError, load_payload
from mindmap.assets.gpu_cache import GpuCache
from mindmap.assets.manifest import normalize as normalize_assets

from mindmap.io.scene_json import decode_scene, encode_scene
from mindmap.render.camera import OrbitCamera
from mindmap.render.gizmo import HOVER_COLOR, Gizmo, TransformAdapter
from mindmap.render.matrix import look_at, mb, perspective, trs
from mindmap.render.sao import (FRAG_BLUR, FRAG_COMPOSITE, FRAG_SAO, VERT_QUAD,
                                blur_offsets, blur_weights)
from mindmap.render.sceneops import (PoseHistory, fillers_from_json, fillers_to_json,
                                     ground_plane_hit, resolve_place, tour_step)
from mindmap.render.textgeom import build_text_mesh
from mindmap.render.tween import Tween, TweenSystem
from mindmap.render.typeface import TypeFace
from mindmap.render.widget import (BUTTON_SIZE, CLOSED_GEAR, FAN_BUTTONS, OPEN_GEAR,
                                   SPLASH_OPACITY, fan_positions, pick_button,
                                   splash_mesh, world_button_pos)
from mindmap.render.widget import billboard_basis as _bb_basis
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
        t["_box_y"] = TOPIC.box_y_offset
    return p


def boot_links() -> list[dict]:
    # createLine(): topics[0]-topics[3] and topics[0]-topics[2]
    return [{"a": "topic1", "b": "topic3"}, {"a": "topic1", "b": "topic2"}]


# filler spec (docs/parity-spec.md §2): 3 clusters x 500 boxes,
# x in [-800,800], z in [-800,800]+800*gridPoint, footprint 20x20,
# height 10..90, colors NOT clamped, random every fresh boot (as the web).
def boot_fillers(rng=None) -> list[dict]:
    rng = rng or np.random.default_rng()
    clusters = []
    for spec in WORLD.filler_clusters:
        gp = spec["gridPoint"]
        colors = spec["colors"]
        cubes = []
        for _ in range(WORLD.filler_count_per_cluster):
            h = rng.uniform(*WORLD.filler_height_range)
            cubes.append({
                "pos": [float(rng.uniform(-800, 800)), h / 2.0,
                        float(rng.uniform(-800, 800) + 800.0 * gp)],
                "rot": [0.0, 0.0, 0.0],
                "scale": [WORLD.filler_footprint[0], float(h), WORLD.filler_footprint[1]],
                "_box_y": 0.0,
            })
        clusters.append({"gridPoint": gp, "colors": tuple(colors), "cubes": cubes})
    return clusters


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
uniform float uEm;
uniform int uPlCount;
uniform vec3 uPlPos[24];
uniform vec3 uPlCol[24];
out vec4 frag;

const vec3 FOG_COLOR = vec3({WORLD.fog_color[0]}, {WORLD.fog_color[1]}, {WORLD.fog_color[2]});
const float FOG_DENSITY = {WORLD.fog_density_exp2};

void main() {{
    vec3 N = normalize(v_normal);
    vec3 amb = vec3(0.3333, 0.3333, 0.3333);              // AmbientLight 0x555555
    vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));
    vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));
    vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);
    vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);
    vec3 toPoint = vec3(0.0, 200.0, 200.0) - v_world;
    float pd = length(toPoint);
    vec3 cp = vec3(0.5) * 2.2 * max(dot(N, toPoint / pd), 0.0) / (1.0 + 0.004 * pd);
    vec3 col = (amb + c1 + c2 + cp) * 0.35;
    for (int i = 0; i < 24; i++) {{                        // per-topic point lights
        if (i >= uPlCount) break;
        vec3 Lv = uPlPos[i] - v_world;
        float dl = length(Lv);
        // decay:0 semantics (web): near-constant strength inside the 200-unit
        // cutoff, fading only over the last 20 units
        float att = clamp(({TOPIC.light_distance} - dl) / 20.0, 0.0, 1.0);
        col += uPlCol[i] * att * max(dot(N, Lv / max(dl, 1e-5)), 0.0) * 0.08;
    }}
    vec3 base = u_color * (0.55 + 0.45 * max(dot(N, vec3(0.2, 1.0, 0.4)), 0.0));
    vec3 outc = base * col + u_color * uEm;
    float depth = length(v_world - u_camera_pos);
    float fog = 1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth);
    frag = vec4(mix(outc, FOG_COLOR, fog), 1.0);
}}
"""

# Text labels: identical diffuse rig to FRAG_LAMBERT, plus a Blinn specular
# lobe from the same lights. The extruded text now carries crease-smoothed
# normals (see render/textgeom.py), so the bevel fillets shade as continuous
# quarter-round surfaces and every light in the scene paints a clean band of
# highlight sweeping across them; cap rims stay crisp (crease-split normals).
FRAG_TEXT = f"""
#version 330
in vec3 v_world;
in vec3 v_normal;
uniform vec3 u_color;
uniform vec3 u_camera_pos;
uniform float uEm;
uniform float uSpec;
uniform float uShin;
uniform int uPlCount;
uniform vec3 uPlPos[24];
uniform vec3 uPlCol[24];
out vec4 frag;

const vec3 FOG_COLOR = vec3({WORLD.fog_color[0]}, {WORLD.fog_color[1]}, {WORLD.fog_color[2]});
const float FOG_DENSITY = {WORLD.fog_density_exp2};

vec3 glint(vec3 N, vec3 L, vec3 V, vec3 lightCol, float k) {{
    vec3 H = normalize(L + V);
    return lightCol * k * max(dot(N, L), 0.0) * pow(max(dot(N, H), 0.0), uShin);
}}

void main() {{
    vec3 N = normalize(v_normal);
    vec3 V = normalize(u_camera_pos - v_world);
    vec3 amb = vec3(0.3333, 0.3333, 0.3333);              // AmbientLight 0x555555
    vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));
    vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));
    vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);
    vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);
    vec3 toPoint = vec3(0.0, 200.0, 200.0) - v_world;
    float pd = length(toPoint);
    vec3 cp = vec3(0.5) * 2.2 * max(dot(N, toPoint / pd), 0.0) / (1.0 + 0.004 * pd);
    vec3 col = (amb + c1 + c2 + cp) * 0.35;
    for (int i = 0; i < 24; i++) {{                        // per-topic point lights
        if (i >= uPlCount) break;
        vec3 Lv = uPlPos[i] - v_world;
        float dl = length(Lv);
        float att = clamp(({TOPIC.light_distance} - dl) / 20.0, 0.0, 1.0);
        col += uPlCol[i] * att * max(dot(N, Lv / max(dl, 1e-5)), 0.0) * 0.08;
    }}
    vec3 base = u_color * (0.55 + 0.45 * max(dot(N, vec3(0.2, 1.0, 0.4)), 0.0));
    vec3 outc = base * col + u_color * uEm;
    // bevel highlights: same rig, Blinn glint, fresnel-boosted at grazing
    float fres = 0.25 + 0.75 * pow(1.0 - max(dot(N, V), 0.0), 3.0);
    vec3 spec = vec3(0.0);
    spec += glint(N, -L1, V, vec3(0.55, 0.70, 1.0), 0.8);
    spec += glint(N, -L2, V, vec3(0.20, 0.45, 0.95), 0.4);
    spec += glint(N, toPoint / pd, V, vec3(1.0, 0.95, 0.85), 1.6 / (1.0 + 0.004 * pd));
    for (int i = 0; i < 24; i++) {{
        if (i >= uPlCount) break;
        vec3 Lv = uPlPos[i] - v_world;
        float dl = length(Lv);
        float att = clamp(({TOPIC.light_distance} - dl) / 20.0, 0.0, 1.0);
        spec += glint(N, Lv / max(dl, 1e-5), V, uPlCol[i], att * 2.6);
    }}
    outc += spec * fres * uSpec;
    float depth = length(v_world - u_camera_pos);
    float fog = 1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth);
    frag = vec4(mix(outc, FOG_COLOR, fog), 1.0);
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


# Animated glitch shader — verbatim port of the web's mw-class ShaderMaterial
# (the 'm' override). rect-SDF blobs orbit with u_time; raw output, no fog
# (the original had none).
VERT_GLITCH = """
#version 330
in vec3 in_position;
uniform mat4 u_mvp;
uniform mat4 u_model;
out vec3 v_position;
void main() {
    v_position = in_position;
    gl_Position = u_mvp * u_model * vec4(in_position, 1.0);
}
"""

FRAG_GLITCH = """
#version 330
in vec3 v_position;
uniform float u_time;
out vec4 frag;

float rect(vec2 pt, vec2 size, vec2 center) {
    vec2 halfsize = size * 0.5;
    vec2 p = pt - center;
    float horz = step(-halfsize.x, p.x) - step(halfsize.x, p.x);
    float vert = step(-halfsize.y, p.y) - step(halfsize.y, p.y);
    return horz * vert;
}
void main() {
    vec2 center = vec2(cos(u_time) * 0.5, sin(u_time) * 0.5);
    vec3 color = vec3(1.0, 0.0, 0.0) * rect(v_position.xy, vec2(0.5), center);
    vec3 color2 = vec3(0.0, 1.0, 0.0) * rect(v_position.xy, vec2(0.1), center * 0.5);
    frag = vec4(color + color2, 1.0);
}
"""


VERT_BILL = """
#version 330
in vec2 in_xy;
in vec2 in_uv;
uniform mat4 u_mvp;
uniform vec3 u_center;
uniform vec3 u_right;
uniform vec3 u_up;
uniform float u_size;
out vec2 vUv;
void main() {
    vec3 wp = u_center + u_right * (in_xy.x * u_size) + u_up * (in_xy.y * u_size);
    vUv = in_uv;
    gl_Position = u_mvp * vec4(wp, 1.0);
}
"""

FRAG_BILL = """
#version 330
in vec2 vUv;
uniform sampler2D uTex;
uniform int uUseTex;
uniform vec3 uColor;
uniform float uOpacity;
out vec4 frag;
void main() {
    if (uUseTex == 1) {
        vec4 t = texture(uTex, vUv);
        frag = vec4(uColor * t.rgb, t.a * uOpacity);
    } else {
        frag = vec4(uColor, uOpacity);
    }
}
"""


VERT_TEX = """
#version 330
in vec3 in_position;
in vec3 in_normal;
in vec2 in_uv;
uniform mat4 u_mvp;
uniform mat4 u_model;
out vec3 v_world;
out vec3 v_normal;
out vec2 v_uv;
void main() {
    vec4 wp = u_model * vec4(in_position, 1.0);
    v_world = wp.xyz;
    v_normal = normalize(mat3(u_model) * in_normal);
    v_uv = in_uv;
    gl_Position = u_mvp * wp;
}
"""

FRAG_TEX = f"""
#version 330
in vec3 v_world;
in vec3 v_normal;
in vec2 v_uv;
uniform vec3 u_color;
uniform vec3 u_camera_pos;
uniform sampler2D uTex;
uniform int uUseTex;
uniform int uPlCount;
uniform vec3 uPlPos[24];
uniform vec3 uPlCol[24];
out vec4 frag;

const float FOG_DENSITY = {WORLD.fog_density_exp2};
void main() {{
    vec3 N = normalize(v_normal);
    vec3 albedo = u_color;
    float alpha = 1.0;
    if (uUseTex == 1) {{
        vec4 t = texture(uTex, v_uv);
        albedo *= t.rgb;
        alpha = t.a;
    }}
    vec3 amb = vec3(0.3333);
    vec3 L1 = normalize(vec3(0.0, 1500.0, 1000.0));
    vec3 L2 = normalize(vec3(-1.0, -1.0, -1.0));
    vec3 c1 = vec3(0.0, 0.0, 1.0) * 0.9 * max(dot(N, -L1), 0.0);
    vec3 c2 = vec3(0.0, 0.133, 0.533) * 0.9 * max(dot(N, -L2), 0.0);
    vec3 col = (amb + c1 + c2) * 0.8;
    for (int i = 0; i < 24; i++) {{
        if (i >= uPlCount) break;
        vec3 Lv = uPlPos[i] - v_world;
        float dl = length(Lv);
        float att = clamp(({TOPIC.light_distance} - dl) / 20.0, 0.0, 1.0);
        col += uPlCol[i] * att * max(dot(N, Lv / max(dl, 1e-5)), 0.0) * 0.08;
    }}
    vec3 outc = albedo * (col * 0.7 + 0.18);
    float depth = length(v_world - u_camera_pos);
    float fog = 1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth);
    frag = vec4(mix(outc, vec3(0.0), fog), alpha);
}}
"""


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
        self.fillers = boot_fillers()
        self._filler_gpu = {}
        self._filler_dirty = "all"
        self._sel = {"kind": "topic", "uid": "topic1", "obj": self.topics[0], "filler": None}
        self.selected_uid: str | None = "topic1"
        self.nodes_selected: list[str] = []
        self.select_mode = True
        self.show_link_helpers = True
        self.next_topic_idx = 0
        self.gizmo = Gizmo()
        self._gizmo_dragging = False
        self._text_cache = {}
        self.face = None
        self.pose_hist = PoseHistory()
        self.tour_last = None
        self.axis_marker = [0.0, 0.0]
        self.sao_enabled = True
        self._u_time = 0.0
        self.widget_open = False
        self._widget_anim = 0.0
        self._widget_tex = {}
        self._widget_worlds = []      # [(name, np.xyz)] refreshed each paint
        self.on_widget_action = None  # window wires 'color' etc. here
        # ---- GLB asset subsystem (Phase 12)
        self.asset_manifest = []
        self.asset_nodes = []
        self._asset_payloads = {}
        self._asset_files = {}        # path -> sha, avoids re-parsing known files
        self._asset_queue = []
        self._asset_gpu = GpuCache(4 * 1024 ** 3, self._asset_alloc, self._asset_free)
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
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick)
        self._last_ms = 0
        QTimer.singleShot(50, lambda: self._timer.start(16))

    # ------------------------------------------------------------------ GL setup
    def initializeGL(self):
        try:
            self._init_gl_inner()
        except Exception:
            import traceback
            from pathlib import Path as _P0
            _P0.home.joinpath("mm_initgl_error.txt").write_text(traceback.format_exc())
            raise

    def _init_gl_inner(self):
        self.ctx = moderngl.create_context()
        self.p_lambert = self.ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_LAMBERT)
        self.p_text = self.ctx.program(vertex_shader=VERT_LAMBERT, fragment_shader=FRAG_TEXT)
        self.p_basic = self.ctx.program(vertex_shader=VERT_BASIC, fragment_shader=FRAG_BASIC)
        self.p_ground = self.ctx.program(vertex_shader=VERT_GROUND, fragment_shader=FRAG_GROUND)
        self.p_glitch = self.ctx.program(vertex_shader=VERT_GLITCH, fragment_shader=FRAG_GLITCH)
        self.p_sao = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_SAO)
        self.p_vblur = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_BLUR)
        self.p_hblur = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_BLUR)
        self.p_comp = self.ctx.program(vertex_shader=VERT_QUAD, fragment_shader=FRAG_COMPOSITE)
        quad = self.ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self._quad_vaos = {}
        for p in (self.p_sao, self.p_vblur, self.p_hblur, self.p_comp):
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
        self._quad_buf = quad
        # ---- radial widget (Phase 10)
        self.p_bill = self.ctx.program(vertex_shader=VERT_BILL, fragment_shader=FRAG_BILL)
        self.p_tex = self.ctx.program(vertex_shader=VERT_TEX, fragment_shader=FRAG_TEX)
        b = np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], "f4")
        uv = np.array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], "f4")
        self._bill_xy = self.ctx.buffer(b.tobytes())
        self._bill_uv = self.ctx.buffer(uv.tobytes())
        self._bill_tex_vao = self.ctx.vertex_array(self.p_bill, [
            (self._bill_xy, "2f", "in_xy"), (self._bill_uv, "2f", "in_uv")])
        self._splash_xy = self.ctx.buffer(splash_mesh().tobytes())
        self._splash_vao = self.ctx.vertex_array(self.p_bill, [
            (self._splash_xy, "2f", "in_xy")])
        self._bill_count = 6
        self._splash_count = len(splash_mesh())
        icons = Path(__file__).resolve().parent.parent / "data" / "icons"
        for name, main in (("settings", "settingsIcon_diff"), ("light", "lightIcon"),
                           ("color", "colorPallette"), ("typography", "typographyIcon"),
                           ("dimensions", "dimensions"), ("back", "backButton")):
            self._widget_tex[name] = self._load_icon(icons / f"{main}.png",
                                                     icons / f"{main}_alpha.png")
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
        self.ctx.enable(moderngl.DEPTH_TEST)
        from pathlib import Path as _P
        self.face = TypeFace(_P(__file__).resolve().parent.parent / "data" / "fonts" /
                             "helvetiker_bold.typeface.json")
        self._rebuild_dynamic()
        self._rebuild_filler_gpu()
        self._filler_dirty = None
        self.gizmo.attach(self._topic(self.selected_uid))
        self.gizmo.visible = self.select_mode

    def _load_icon(self, main_p, alpha_p):
        from PIL import Image
        im = Image.open(main_p).convert("RGBA")
        arr = np.asarray(im)
        if (arr[:, :, 3] == 255).all():          # no native alpha -> three-style
            try:                                   # alphaMap green channel
                g = np.asarray(Image.open(alpha_p).convert("RGB"))[:, :, 1]
                arr = arr.copy()
                arr[:, :, 3] = g
            except Exception:
                pass
        arr = arr[::-1]                           # GL bottom-up
        tex = self.ctx.texture(arr.shape[1::-1], 4, arr.tobytes())
        tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        return tex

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

    # ------------------------------------------------------------------ GLB assets
    def set_assets(self, entries):
        """Replace the asset manifest (normalized); queues payload loads."""
        import copy
        self.asset_manifest = normalize_assets(entries)
        self.asset_nodes = []
        self._asset_queue = []
        self.asset_stats["healed"] = []
        seen_files = set()
        for e in self.asset_manifest:
            node = dict(e)
            node["transform"] = copy.deepcopy(e["transform"])  # pump lifts seat y;
            node["state"] = "pending"                          # keep manifest pristine
            node["sha"] = None
            node["center"] = None
            node["half"] = None
            self.asset_nodes.append(node)
            if e["file"] not in seen_files:
                seen_files.add(e["file"])
                self._asset_queue.append(e["file"])
        self.asset_stats["pending"] = len(self._asset_queue)
        self.update()
        return len(self.asset_nodes)

    def asset_report(self):
        ready = sum(1 for x in self.asset_nodes if x["state"] == "ready")
        err = len(self.asset_stats["quarantined"])
        return {"nodes": len(self.asset_nodes), "ready": ready,
                "pending": self.asset_stats["pending"], "quarantined": err}

    def add_asset_paths(self, files, origin=None, spacing=160.0, scale=100.0):
        """User-facing import (ADD GLB button / drag-drop). Returns node count.

        Placed in a row starting at the insertion marker (x,z), seated on the
        ground by the loader pump; manifest-friendly absolute paths."""
        ox, oz = origin if origin is not None else (self.axis_marker[0], self.axis_marker[1])
        base = list(self.asset_manifest)
        new = []
        for i, f in enumerate(files):
            new.append({
                "file": str(f).replace("\\", "/"),
                "name": Path(f).stem,
                "transform": {"position": [float(ox) + i * spacing, 0.0, float(oz)],
                              "rotation": [0.0, 0.0, 0.0], "scale": [scale] * 3},
                "visible": True, "cullable": True,
            })
        return self.set_assets(base + new)

    def _asset_pump(self, budget=2):
        """Drain up to `budget` file loads per frame (keeps UI interactive)."""
        n = 0
        while self._asset_queue and n < budget:
            path = self._asset_queue.pop(0)
            n += 1
            if path in self._asset_files:                    # already parsed
                sha = self._asset_files[path]
                for node in self.asset_nodes:
                    if node["file"] == path and node["state"] == "pending":
                        self._asset_mark_ready(node, sha)
                continue
            try:
                payload = load_payload(path)
            except AssetError as e:
                self.asset_stats["quarantined"].append(str(e))
                for node in self.asset_nodes:
                    if node["file"] == path and node["state"] == "pending":
                        node["state"] = "error"
                continue
            sha = payload["sha"]
            self._asset_files[path] = sha
            if sha not in self._asset_payloads:
                payload["seat_min_y"] = min(float(p["bbox_min"][1]) for p in payload["parts"])
                for part in payload["parts"]:
                    gpu_bytes = (part["position"].nbytes + part["normal"].nbytes +
                                 part["uv"].nbytes + part["indices"].nbytes +
                                 (part["texture"]["w"] * part["texture"]["h"] * 4
                                  if part["texture"] else 0))
                    part["gpu_bytes"] = gpu_bytes
                self._asset_payloads[sha] = payload
                self.asset_stats["loaded"] += 1
            for node in self.asset_nodes:
                if node["file"] == path and node["state"] == "pending":
                    self._asset_mark_ready(node, sha)
        self.asset_stats["pending"] = len(self._asset_queue)

    def _asset_mark_ready(self, node, sha):
        """D22: seating is DERIVED (never stored/stamped) from the payload's
        bbox min-y and the node's CURRENT scale, so live view == reload, and
        scale-dragging keeps the asset grounded automatically.

        D23: legacy healing — files saved by the D20-era build baked the lift
        into transform.position.y in exact multiples of (seat at default scale
        100). If the stored y matches that signature (k x base, k in 1..4),
        strip it: the asset lands grounded, and the next SAVE persists the
        clean authored position, healing the file permanently."""
        node["sha"] = sha
        node["state"] = "ready"
        node.pop("seat_lift", None)          # legacy field, ignore if present
        payload = self._asset_payloads[sha]
        base_lift = -float(payload.get("seat_min_y", 0.0)) * 100.0
        y = node["transform"]["position"][1]
        if abs(base_lift) > 1e-6:
            for k in (4, 3, 2, 1):
                sig = base_lift * k
                if abs(y - sig) <= max(1e-3, abs(sig) * 1e-6):
                    node["transform"]["position"][1] = y - sig
                    node["legacy_lift_healed"] = k
                    self.asset_stats.setdefault("healed", []).append(
                        (node.get("name"), k))
                    break
        self._asset_recompute(node)

    def _asset_seat(self, node):
        payload = self._asset_payloads.get(node.get("sha"))
        if payload is None:
            return 0.0
        return -float(payload.get("seat_min_y", 0.0)) * node["transform"]["scale"][1]

    def _asset_effective_pos(self, node):
        tr = node["transform"]
        y = tr["position"][1]
        if node["state"] == "ready":         # pre-load nodes draw unlifted
            y += self._asset_seat(node)
        return [tr["position"][0], y, tr["position"][2]]

    def _asset_recompute(self, node):
        """Refresh world AABB (for culling + picking + wireframe) from the
        node's effective transform."""
        payload = self._asset_payloads.get(node.get("sha"))
        if payload is None:
            return
        T = trs(position=self._asset_effective_pos(node),
                rotation_euler=node["transform"]["rotation"],
                scale=node["transform"]["scale"])
        c, h = bounds_from_parts(payload["parts"], T)
        node["center"] = c
        node["half"] = h

    def nodes_to_manifest(self):
        out = []
        for x in self.asset_nodes:
            tr = x["transform"]
            out.append({"file": x["file"], "name": x["name"],
                        "transform": {"position": [float(v) for v in tr["position"]],
                                      "rotation": [float(v) for v in tr["rotation"]],
                                      "scale": [float(v) for v in tr["scale"]]},
                        "visible": bool(x["visible"]), "cullable": bool(x["cullable"])})
        return out

    def _asset_alloc(self, key, part):
        ctx = self.ctx
        vbo = ctx.buffer(part["position"].tobytes())
        nbo = ctx.buffer(part["normal"].tobytes())
        ubo = ctx.buffer(part["uv"].tobytes())
        ibo = ctx.buffer(part["indices"].tobytes())
        vao = ctx.vertex_array(self.p_tex, [
            (vbo, "3f", "in_position"), (nbo, "3f", "in_normal"),
            (ubo, "2f", "in_uv")], index_buffer=ibo)
        tex = None
        if part["texture"] is not None:
            t = part["texture"]
            tex = ctx.texture((t["w"], t["h"]), 4, t["rgba"].tobytes())
            tex.build_mipmaps()
            tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        return {"vao": vao, "tex": tex, "count": len(part["indices"])}, part["gpu_bytes"]

    def _asset_free(self, rec):
        rec["vao"].release()
        if rec["tex"] is not None:
            rec["tex"].release()

    def _paint_assets(self, mvp, eye):
        self._asset_pump()
        nodes = [x for x in self.asset_nodes if x["state"] == "ready" and x["visible"]]
        self._frame_no += 1
        if not nodes:
            self.asset_stats["drawn_parts"] = 0
            self.asset_stats["culled_nodes"] = 0
            return
        centers = np.array([n["center"] for n in nodes])
        halves = np.array([n["half"] for n in nodes])
        cullable = np.array([n["cullable"] for n in nodes])
        planes = frustum_planes(mvp)
        vis = aabb_visible(centers, halves, planes) | ~cullable
        self.p_tex["u_mvp"].write(mb(mvp))
        self.p_tex["u_camera_pos"].value = tuple(float(v) for v in eye)
        for prog in (self.p_tex,):
            prog["uPlCount"].value = self._pl_count
            prog["uPlPos"].value = self._pl_pos
            prog["uPlCol"].value = self._pl_col
        drawn = culled = 0
        for node, v in zip(nodes, vis):
            if not v:
                culled += 1
                continue
            payload = self._asset_payloads[node["sha"]]
            M = trs(position=self._asset_effective_pos(node),
                    rotation_euler=node["transform"]["rotation"],
                    scale=node["transform"]["scale"])
            self.p_tex["u_model"].write(mb(M))
            for pi, part in enumerate(payload["parts"]):
                rec = self._asset_gpu.touch(f"{node['sha']}:{pi}", part, self._frame_no)
                if rec is None:
                    continue
                self.p_tex["u_color"].value = tuple(float(c) for c in part["color"][:3])
                if rec["tex"] is not None:
                    self.p_tex["uUseTex"].value = 1
                    rec["tex"].use(0)
                else:
                    self.p_tex["uUseTex"].value = 0
                rec["vao"].render()
                drawn += 1
        self.asset_stats["drawn_parts"] = drawn
        self.asset_stats["culled_nodes"] = culled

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

    def _rebuild_dynamic(self):
        ctx = self.ctx
        if ctx is None:
            self._links_dirty = True          # paint will call it once GL exists
            return
        self._links_dirty = False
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
        if getattr(self, "_rt_size", None) == (w, h):
            return
        for attr in ("_rt_fbo", "_rt_tex", "_rt_depth_tex", "_sao_rt", "_sao_tex",
                     "_blur_rt", "_blur_tex", "_final_rt", "_final_tex"):
            obj = getattr(self, attr, None)
            if obj is not None:
                try:
                    obj.release()
                except Exception:
                    pass
        ctx = self.ctx
        self._rt_tex = ctx.texture((w, h), 4)
        self._rt_depth_tex = ctx.depth_texture((w, h))
        self._rt_fbo = ctx.framebuffer(color_attachments=[self._rt_tex],
                                       depth_attachment=self._rt_depth_tex)
        self._sao_tex = ctx.texture((w, h), 4)
        self._sao_rt = ctx.framebuffer(color_attachments=[self._sao_tex])
        self._blur_tex = ctx.texture((w, h), 4)
        self._blur_rt = ctx.framebuffer(color_attachments=[self._blur_tex])
        self._final_tex = ctx.texture((w, h), 4)
        self._final_rt = ctx.framebuffer(color_attachments=[self._final_tex])
        self._rt_size = (w, h)

    def paintGL(self):
        ctx = self.ctx
        if ctx is None:
            return
        import time as _t
        _p0 = _t.perf_counter()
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
        if getattr(self, "_links_dirty", False):
            self._rebuild_dynamic()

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

        # per-topic point lights (shared by lambert + inst programs)
        pl_pos, pl_col = [], []
        for t in self.topics:
            if t.get("light_off") or len(pl_pos) >= 24:
                continue
            pl_pos.append((t["pos"][0], t["pos"][1] + TOPIC.light_offset[1],
                           t["pos"][2] + TOPIC.light_offset[2]))
            pl_col.append(tuple(float(c) * TOPIC.light_intensity for c in t["color"]))
        n_pl = len(pl_pos)
        while len(pl_pos) < 24:
            pl_pos.append((0.0, -9999.0, 0.0))
            pl_col.append((0.0, 0.0, 0.0))
        for prog in (self.p_lambert, self.p_text):
            prog["uPlCount"].value = n_pl
            prog["uPlPos"].value = pl_pos
            prog["uPlCol"].value = pl_col
        self._pl_count, self._pl_pos, self._pl_col = n_pl, pl_pos, pl_col

        # filler skyline (3 clusters, baked world-space geometry, 1 draw each)
        if getattr(self, "_filler_dirty", None) is not None:
            self._rebuild_filler_gpu(self._filler_dirty)
            self._filler_dirty = None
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

        # ---- GLB assets (Phase 12): frustum-culled, VRAM-budgeted ------------
        self._paint_assets(mvp, eye)

        # topic boxes
        self.p_lambert["uEm"].value = 0.55
        self.p_glitch["u_mvp"].write(mb(mvp))
        self.p_glitch["u_time"].value = self._u_time
        for t in self.topics:
            model = trs(position=(t["pos"][0], t["pos"][1] + TOPIC.box_y_offset, t["pos"][2]),
                        rotation_euler=t.get("rot", (0, 0, 0)), scale=t["scale"])
            if t.get("glitch"):
                self.p_glitch["u_model"].write(mb(model))
                self._cube_vao_glitch.render(moderngl.TRIANGLES)
                continue
            self.p_lambert["u_model"].write(mb(model))
            col = np.array(t["color"], "f4")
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

        # axis marker (insertion helper), 80 units, RGB=XYZ, at axis_marker
        mx, mz = self.axis_marker
        for axis, color in (((1, 0, 0), (1, .25, .25)), ((0, 1, 0), (.3, 1, .3)), ((0, 0, 1), (.3, .5, 1))):
            s = TOPIC.axis_marker_size
            seg = ctx.buffer(np.array([[mx, 0.5, mz],
                                       [mx + axis[0] * s, 0.5 + axis[1] * s, mz + axis[2] * s]], "f4").tobytes())
            vao = ctx.simple_vertex_array(self.p_basic, seg, "in_position")
            self.p_basic["u_color"].write(np.array(color, "f4").tobytes())
            vao.render(moderngl.LINES, vertices=2)
            vao.release(); seg.release()

        # selection wireframe (BoxHelper yellow) — topic, filler cube OR asset AABB
        sel_obj = self._sel.get("obj")
        sel_kind = self._sel.get("kind")
        if sel_obj is not None and self.select_mode:
            self.p_basic["u_color"].write(np.array([1, 1, 0], "f4").tobytes())
            e = None
            if sel_kind == "asset":
                if sel_obj.get("center") is not None:
                    e = _box_edges(np.array(sel_obj["half"], "f8") * 2.08) \
                        + np.array(sel_obj["center"], "f4")
            else:
                oy = sel_obj.get("_box_y", TOPIC.box_y_offset)
                e = _box_edges(sel_obj["scale"]) + np.array(
                    [sel_obj["pos"][0], sel_obj["pos"][1] + oy, sel_obj["pos"][2]], "f4")
            if e is not None:
                ebo = ctx.buffer(np.asarray(e, "f4").reshape(-1, 3).tobytes())
                vao = ctx.simple_vertex_array(self.p_basic, ebo, "in_position")
                vao.render(moderngl.LINES, vertices=24)
                vao.release(); ebo.release()

        # ---- 3D text labels (Phase 4) -------------------------------------
        for k in [k for k in self._text_cache if self._topic(k) is None]:
            _m0, vb, nb = self._text_cache.pop(k)
            vb.release(); nb.release()
        self.p_lambert["u_mvp"].write(mb(mvp))
        self.p_lambert["u_camera_pos"].write(cam_np.tobytes())
        self.p_text["u_mvp"].write(mb(mvp))
        self.p_text["u_camera_pos"].write(cam_np.tobytes())
        self.p_text["uEm"].value = 0.55          # same emissive level as topic boxes
        self.p_text["uSpec"].value = 1.0         # bevel highlight strength
        self.p_text["uShin"].value = 42.0        # tight-ish glint along the fillet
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
            if t.get("glitch"):
                self.p_glitch["u_model"].write(mb(m_txt))
                tvao = ctx.vertex_array(self.p_glitch, [(vb, "3f", "in_position")])
            else:
                self.p_text["u_model"].write(mb(m_txt))
                self.p_text["u_color"].write(np.array(t["color"], "f4").tobytes())
                tvao = ctx.vertex_array(self.p_text, [(vb, "3f", "in_position"),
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

        # ---- radial floating widget (Phase 10) ------------------------------
        self._paint_widget(mvp, eye)

        # ---- post chain (Phase 9): SAO mask -> blur V -> blur H -> composite ---
        ctx.disable(moderngl.DEPTH_TEST)
        if self.sao_enabled:
            self._sao_rt.use()
            ctx.clear(1.0, 1.0, 1.0, 1.0)
            self._rt_depth_tex.use(0)
            self.p_sao["uProj"].write(mb(proj))
            self.p_sao["uInvProj"].write(mb(np.linalg.inv(proj).astype("f4")))
            self.p_sao["uNear"].value = CAMERA.near
            self.p_sao["uFar"].value = CAMERA.far
            self.p_sao["uSize"].value = (w, h)
            self.p_sao["uScale"].value = WORLD.sao["saoScale"]
            self.p_sao["uIntensity"].value = WORLD.sao["saoIntensity"]
            self.p_sao["uBias"].value = WORLD.sao["saoBias"]
            self.p_sao["uKernelRadius"].value = WORLD.sao["saoKernelRadius"]
            self._quad_vaos[id(self.p_sao)].render(moderngl.TRIANGLES)

            cutoff = 0.01 * (CAMERA.far - CAMERA.near)          # saoBlurDepthCutoff
            for prog, src_tex, dst_rt in ((self.p_vblur, self._sao_tex, self._blur_rt),
                                          (self.p_hblur, self._blur_tex, self._sao_rt)):
                dst_rt.use()
                ctx.clear(1.0, 1.0, 1.0, 1.0)
                src_tex.use(0)
                self._rt_depth_tex.use(1)
                prog["uSize"].value = (w, h)
                prog["uNear"].value = CAMERA.near
                prog["uFar"].value = CAMERA.far
                prog["uDepthCutoff"].value = cutoff
                self._quad_vaos[id(prog)].render(moderngl.TRIANGLES)

        self._final_rt.use()
        ctx.clear(0.0, 0.0, 0.0, 1.0)
        self._rt_tex.use(0)
        self._sao_tex.use(1)
        self.p_comp["uUseMask"].value = 1.0 if self.sao_enabled else 0.0
        self._quad_vaos[id(self.p_comp)].render(moderngl.TRIANGLES)
        ctx.enable(moderngl.DEPTH_TEST)

        # present: blit final -> Qt's bound framebuffer
        ctx.copy_framebuffer(qt_fb, self._final_rt)

        # pending frame grab (CI smoke / golden harness) — reads the final buffer,
        # i.e. exactly what was blitted to screen this frame
        grab = getattr(self, "_grab", None)
        if grab:
            from PySide6.QtGui import QImage
            path, on_done = grab
            self._grab = None
            try:
                data = self._final_tex.read()
                arr = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1]
                img = QImage(arr.tobytes(), w, h, 4 * w, QImage.Format_RGBA8888).copy()
                ok = img.save(path, "PNG")
            except Exception as ex:
                print(f"[grab] {ex}")
                ok = False
            if on_done:
                on_done(path, ok)

        # perf accounting (Phase 12 CI gate): run N frames, then report + quit
        if self.perf_frames:
            self._perf_count += 1
            self._perf_ms += (_t.perf_counter() - _p0) * 1000.0
            if self._perf_count >= self.perf_frames:
                stats = dict(self.asset_stats)
                stats.update(cache=self._asset_gpu.stats(),
                             frame_ms_avg=round(self._perf_ms / self._perf_count, 3),
                             frames=self._perf_count,
                             visible_nodes=len(self.asset_nodes))
                if self.on_perf:
                    self.on_perf(stats)
                self.perf_frames = 0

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
        anim = bool(self.tweens.active) or getattr(self, "_grab", None) is not None
        if any(t.get("glitch") for t in self.topics):
            self._u_time += TOPIC.animated_shader_u_time_step   # web: u_time += .01/frame
            anim = True
        if self._asset_queue or self.perf_frames:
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

    # ------------------------------------------------------------------ radial widget
    def _widget_frame(self, eye):
        """Per-frame anchor/basis + world button positions (also for picking)."""
        obj = self._sel["obj"] if self.select_mode else None
        if obj is None:
            self._widget_worlds = []
            return None
        oy = obj.get("_box_y", TOPIC.box_y_offset)
        if self._sel["kind"] == "asset":
            if obj.get("center") is None:
                self._widget_worlds = []
                return None
            cx, cy, cz = obj["center"]
            sy = obj["half"][1] * 2.0
            sz = obj["half"][2] * 2.0
        else:
            cx, cy, cz = obj["pos"][0], obj["pos"][1] + oy, obj["pos"][2]
            sy, sz = obj["scale"][1], obj["scale"][2]
        anchor = np.array([cx, cy + sy / 2.0 + 25.0, cz - sz / 2.0 - 5.0])
        right, up, _n = _bb_basis(np.asarray(eye, "f8"), anchor)
        anim = self._widget_anim
        gear_xy = tuple(CLOSED_GEAR[i] + (OPEN_GEAR[i] - CLOSED_GEAR[i]) * anim
                        for i in (0, 1))
        worlds = [("settings", world_button_pos(anchor, right, up, gear_xy))]
        if anim > 0.02:
            # BTN_Light only exists for topic selections (web: lightBtn.visible=false
            # otherwise)
            fan = FAN_BUTTONS if self._sel["kind"] == "topic" else \
                tuple(n for n in FAN_BUTTONS if n != "light")
            for nm, lxy in fan_positions(fan):
                worlds.append((nm, world_button_pos(anchor, right, up, lxy)))
        self._widget_worlds = worlds
        return dict(anchor=anchor, right=right, up=up, anim=anim)

    def _paint_widget(self, mvp, eye):
        st = self._widget_frame(eye)
        if st is None:
            return
        ctx = self.ctx
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.p_bill["u_mvp"].write(mb(mvp))
        self.p_bill["uUseTex"].value = 0
        self.p_bill["u_size"].value = 1.0
        self.p_bill["u_center"].value = tuple(float(v) for v in st["anchor"])
        self.p_bill["u_right"].value = tuple(float(v) for v in st["right"])
        self.p_bill["u_up"].value = tuple(float(v) for v in st["up"])
        if st["anim"] > 0.01:
            self.p_bill["uColor"].value = (0.0, 0.0, 0.0)
            self.p_bill["uOpacity"].value = SPLASH_OPACITY * st["anim"]
            self._splash_vao.render(moderngl.TRIANGLES, vertices=self._splash_count)
        self.p_bill["uUseTex"].value = 1
        self.p_bill["u_size"].value = BUTTON_SIZE
        for name, pos in self._widget_worlds:
            tex = self._widget_tex.get(name)
            if tex is None:
                continue
            alpha = 1.0 if name == "settings" else st["anim"]
            if alpha <= 0.01:
                continue
            col = (1.0, 1.0, 1.0)
            if name == "light" and self._sel["obj"] is not None:
                col = (0.2, 0.0, 0.0) if self._sel["obj"].get("light_off") else (1, 1, 1)
            self.p_bill["u_center"].value = tuple(float(v) for v in pos)
            self.p_bill["uColor"].value = col
            self.p_bill["uOpacity"].value = alpha
            tex.use(0)
            self._bill_tex_vao.render(moderngl.TRIANGLES)
        ctx.disable(moderngl.BLEND)
        ctx.enable(moderngl.DEPTH_TEST)

    def widget_toggle(self):
        self.widget_open = not self.widget_open
        a0 = self._widget_anim
        tgt = 1.0 if self.widget_open else 0.0

        def apply(v):
            self._widget_anim = v[0]
            self.update()
        self.tweens.add(Tween((a0,), (tgt,), 350, apply, key="widget"))
        return self.widget_open

    def widget_click(self, o, d, eye):
        name = pick_button(o, d, self._widget_worlds)
        if name is None or (name != "settings" and not self.widget_open):
            return False
        if name == "settings":
            self.on_status("widget menu " +
                           ("open" if self.widget_toggle() else "closed"))
        elif name == "light":
            if self._sel["kind"] == "topic" and self._sel["obj"] is not None:
                t = self._sel["obj"]
                t["light_off"] = not t["light_off"]
                self.on_status(f"topic light -> {'OFF' if t['light_off'] else 'ON'} (BTN_Light)")
        elif name == "color":
            if self.on_widget_action:
                self.on_widget_action("color")
        else:
            self.on_status(f"BTN_{name.capitalize()}: stub (console-only in the web original)")
        self.update()
        return True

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
            o, d = self._ray(x, y)
            if self.select_mode and self._widget_worlds and \
                    self.widget_click(o, d, np.array(self.camera.position())):
                self._drag = None
                return
            sel = self.pick(x, y)
            if e.modifiers() & Qt.ShiftModifier:
                if sel:
                    self.nodes_selected.append(sel)
                    if len(self.nodes_selected) > 2:
                        self.nodes_selected = self.nodes_selected[-2:]
                self.on_status(f"multi-select: {len(self.nodes_selected)}")
            else:
                self.nodes_selected = [sel] if sel else []
                msg = self._select_at(sel)
                if msg:
                    self.on_status(msg)
            self.update()

    def mouseMoveEvent(self, e):
        x, y = e.position().x(), e.position().y()
        if self._gizmo_dragging:
            o, d = self._ray(x, y)
            if self.gizmo.drag(o, d, np.array(self.camera.position())):
                kind = self._sel["kind"]
                if kind == "filler":
                    self._filler_dirty = self._sel["filler"][0]
                elif kind == "asset":
                    self._asset_recompute(self._sel["obj"])
                elif kind == "topic":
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
            if self._sel["kind"] == "filler":
                self._filler_dirty = self._sel["filler"][0]
            self.update()
        self._drag = None

    def mouseDoubleClickEvent(self, e):
        sel = self.pick(e.position().x(), e.position().y())
        if sel:
            self._select_at(sel)
            kind, key = sel
            dest = self.sel_top_center()
            if dest is not None:
                self.fly_to(dest)
            label = key if kind != "asset" else key.get("name", "asset")
            self.on_status(f"fly-to {label}")
        else:
            o, d = self._ray(e.position().x(), e.position().y())
            if self.move_marker_to_ground(o, d):
                self.on_status("insertion marker moved (Add Topic will place here)")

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

    def add_topic(self, message, color, add_light):
        self.next_topic_idx += 1
        uid = str(uuid.uuid4())
        pos = resolve_place(list(TOPIC.default_position), self.axis_marker)
        t = {"uid": uid, "pos": pos, "rot": [0.0, 0.0, 0.0], "_box_y": TOPIC.box_y_offset,
             "scale": list(TOPIC.default_scale),
             "color": [float(x) for x in color], "message": message, "light_off": not add_light}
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
        return self.gizmo.mode

    def gizmo_toggle_space(self) -> str:
        self.gizmo.space = "world" if self.gizmo.space == "local" else "local"
        return self.gizmo.space

    def delete_selected(self):
        """Web parity (decision D15): the original's deleteSelected() loops ONLY
        filler.cubesObjs — topics are not deletable via Delete, ever.
        Assets (D20, new capability) are removable too."""
        kind = self._sel["kind"]
        if kind == "asset":
            node = self._sel["obj"]
            self.asset_nodes = [x for x in self.asset_nodes if x is not node]
            self.asset_manifest = self.nodes_to_manifest()
            self._set_selection(None, None, None, None)
            self.nodes_selected = []
            self.update()
            return ("asset", node["name"])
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
        return (ci, idx)

    def duplicate_selected(self):
        """Web parity: 'd' duplicates ONLY cubes found in filler lists (topics are
        not in cubesObjs, so d does nothing on a topic in the original).
        Assets duplicate as a D20 extension, offset +160 x so both are visible."""
        import copy as _copy
        kind = self._sel["kind"]
        if kind == "asset":
            src = self._sel["obj"]
            dup = _copy.deepcopy(src)
            dup["state"] = "pending"
            dup["sha"] = None
            dup["center"] = None
            dup["half"] = None
            dup["transform"]["position"][0] += 160.0
            self.asset_nodes.append(dup)
            if src["file"] in self._asset_files:
                self._asset_mark_ready(dup, self._asset_files[src["file"]])
            else:
                self._asset_queue.append(src["file"])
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
        return (ci, idx)

    def light_or_link(self) -> str:
        """'l' arity rule (spec §4), web parity: needs topic(s) selected;
        anything else silently does nothing."""
        ns = self.nodes_selected
        if len(ns) == 2 and ns[0][0] == "topic" and ns[1][0] == "topic":
            a, b = ns[0][1], ns[1][1]
            if self._topic(a) and self._topic(b):
                self.links.append({"a": a, "b": b})
                self._rebuild_dynamic()
                self.nodes_selected = []
                return f"link created {a} <-> {b}"
            return "link failed: not both topics"
        if len(ns) == 1 and ns[0][0] == "topic":
            t = self._topic(ns[0][1])
            t["light_off"] = not t["light_off"]
            return f"topic light -> {'OFF' if t['light_off'] else 'ON'} on {t['uid']}"
        return "l: selection is not a topic (no-op, web parity)"

    def focus_selection(self):
        """'f': fly to bbox center of whatever is selected (topic/filler/asset),
        recording the pose."""
        c = self.sel_center()
        if c is None:
            return None
        self.fly_to(c, TWEEN.focus_duration_ms, record=True)
        kind = self._sel["kind"]
        return (self._sel["uid"] if kind == "topic"
                else self._sel["filler"] if kind == "filler"
                else self._sel["obj"].get("name"))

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
        }
        return encode_scene(state)

    def load_state(self, d: dict) -> int:
        st = decode_scene(d)
        self.camera.set_state(st["camera"]["position"], st["target"])
        for t in st["topics"]:
            t["_box_y"] = TOPIC.box_y_offset
            t.setdefault("glitch", False)
        self.topics = st["topics"]
        self.links = [{"a": l["parent"], "b": l["child"], "helper": l.get("helper")}
                      for l in st["links"]]
        for c in st["fillers"]:
            for q in c["cubes"]:
                q.setdefault("_box_y", 0.0)
        self.fillers = st["fillers"]
        if not self.fillers or sum(len(c.get("cubes") or []) for c in self.fillers) == 0:
            # D21/D22: legacy saves with absent/empty fillers (incl. clusters
            # with zero cubes) must still show a skyline.
            self.fillers = boot_fillers()
        self._filler_dirty = "all"
        self.set_assets(st.get("assets", []))
        self.pose_hist = PoseHistory()
        self.tour_last = None
        self.selected_uid = self.topics[0]["uid"] if self.topics else None
        self._sel = {"kind": "topic" if self.topics else None,
                     "uid": self.selected_uid,
                     "obj": self.topics[0] if self.topics else None,
                     "filler": None, "adapter": None}
        # GL object churn (release + rebuild) must run with the widget context
        # current — Qt only guarantees it inside GL callbacks (D24: outside,
        # filler/link rebuilds silently produced nothing).
        old_texts = list(self._text_cache.values())
        self._text_cache.clear()
        if self.ctx:
            self.makeCurrent()
            try:
                for _m0, vb, nb in old_texts:
                    vb.release(); nb.release()
                self._rebuild_dynamic()
                self._rebuild_filler_gpu("all")
            finally:
                self.doneCurrent()
            self._filler_dirty = None
            self._links_dirty = False
        else:
            self._links_dirty = True          # paint will rebuild once GL exists
        self.gizmo.attach(self._sel["obj"])
        self.gizmo.visible = self.select_mode and self._sel["obj"] is not None
        self.update()
        return len(self.topics)

"""GLSL programs for the viewport preview renderer.

Split out of app/viewport.py to keep modules small; these strings are the
preview-fidelity shader set (GGX/SAO replacement lives in render/sao.py).
The f-string interpolations bake the spec constants into the sources, so
tests/scripts can assert on the compiled text.
"""

from __future__ import annotations

from mindmap.spec_constants import TOPIC, WORLD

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
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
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
    float fog = (1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth)) * (1.0 - u_fog_off);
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
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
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
    float fog = (1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth)) * (1.0 - u_fog_off);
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
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
out vec4 frag;
void main() {{
    float depth = length(v_world - u_camera_pos);
    float fog = (1.0 - exp(-{WORLD.fog_density_exp2} * {WORLD.fog_density_exp2} * depth * depth)) * (1.0 - u_fog_off);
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
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
out vec4 frag;
void main() {{
    float cell = 48.0;
    vec2 g = abs(fract(v_world.xz / cell + 0.5) - 0.5) / max(fwidth(v_world.xz / cell), 1e-5);
    float line = 1.0 - min(min(g.x, g.y) / 1.2, 1.0);
    vec3 base = vec3(0.012, 0.010, 0.13);
    vec3 col = mix(base, vec3(0.08, 0.55, 0.95), line * 0.85);
    float depth = length(v_world - u_camera_pos);
    float fog = (1.0 - exp(-{WORLD.fog_density_exp2} * {WORLD.fog_density_exp2} * depth * depth)) * (1.0 - u_fog_off);
    frag = vec4(mix(col, vec3(0.0), fog), 1.0);
}}
"""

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
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
uniform sampler2D uTex;
uniform int uUseTex;
uniform vec4 u_tone;            // Tone popup: y=gamma z=contrast w=saturation (x rides u_color)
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
    // Tone popup (b): contrast pivot, gamma, saturation — u_tone.x (brightness)
    // already rode u_color via part_tint, so it is deliberately not applied here.
    outc = (outc - 0.5) * u_tone.z + 0.5;
    outc = pow(max(outc, vec3(0.0)), vec3(1.0 / max(u_tone.y, 0.01)));
    outc = mix(vec3(dot(outc, vec3(0.2126, 0.7152, 0.0722))), outc, u_tone.w);
    float depth = length(v_world - u_camera_pos);
    float fog = (1.0 - exp(-FOG_DENSITY * FOG_DENSITY * depth * depth)) * (1.0 - u_fog_off);
    frag = vec4(mix(outc, vec3(0.0), fog), alpha);
}}
"""

# -----------------------------------------------------------------------------
# Selection outlines (Blender-style): the selected geometry is rendered SOLID
# into a 2-channel mask (R = active pick, G = additional shift-picks), then a
# post pass strokes the mask's outer edge with a screen-space-constant width.
# No depth test on the mask (the stroke reads through occluders, like
# Blender's outlines), no per-face inflation — an asset's internal parts
# union into ONE clean silhouette. FRAG_MASK writes its slot additively so
# overlapping picks keep separate channels.
VERT_MASK = """
#version 330
in vec3 in_position;
uniform mat4 u_mvp;
uniform mat4 u_model;
void main() {
    gl_Position = u_mvp * u_model * vec4(in_position, 1.0);
}
"""

FRAG_MASK = """
#version 330
uniform vec2 u_slot;
out vec4 frag;
void main() {
    frag = vec4(u_slot, 0.0, 1.0);
}
"""

FRAG_SEL_OUTLINE = """
#version 330
uniform sampler2D uScene;
uniform sampler2D uSel;
uniform vec2 uTexel;
uniform float uThick;
uniform vec3 uActive;
uniform vec3 uExtra;
in vec2 vUv;
out vec4 frag;
void main() {
    vec4 sc = texture(uScene, vUv);
    vec2 sel = texture(uSel, vUv).rg;
    float dilA = 0.0, dilE = 0.0;
    for (int i = 0; i < 16; i++) {
        float a = float(i) * 0.3926940;              // 2pi / 16
        vec2 off = vec2(cos(a), sin(a)) * uTexel * uThick;
        vec2 s = texture(uSel, vUv + off).rg;
        dilA = max(dilA, s.r);
        dilE = max(dilE, s.g);
    }
    // ring = dilated silhouette minus the silhouette itself -> a stroke
    // hugging the object's outer boundary, uThick px wide everywhere
    float ringA = clamp(dilA - clamp(sel.r, 0.0, 1.0), 0.0, 1.0);
    float ringE = clamp(dilE - clamp(sel.g, 0.0, 1.0), 0.0, 1.0);
    float strokeA = clamp(ringA * 1.6, 0.0, 1.0);
    float strokeE = clamp(ringE * 1.6, 0.0, 1.0);
    frag = vec4(sc.rgb + uActive * strokeA + uExtra * strokeE, 1.0);
}
"""

# Splat GLSL lives in render/splatshaders.py (module-size rule); re-exported
# here so every existing `from mindmap.app.shaders import VERT_SPLAT` works.
from mindmap.render.splatshaders import (FRAG_SPLAT,  # noqa: E402,F401
                                        VERT_SPLAT, VERT_SPLAT_ATTR)

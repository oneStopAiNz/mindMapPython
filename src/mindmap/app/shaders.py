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

# -----------------------------------------------------------------------------
# Gaussian splats (splat plan M2). One instanced TRIANGLE_STRIP quad per splat;
# all per-splat data arrives via texelFetch (GL 3.3-safe random access — no
# SSBO needed), so the SAME shader pair serves the CPU-sort fallback and the
# M4 compute-sort path (which only swaps the in_ord buffer contents).
# VERT mirrors the reference CUDA pipeline verbatim: computeCov3D (quaternion
# -> rotation columns, M = S*R, Sigma = M^T M), computeCov2D (Jacobian in px,
# +0.3 low-pass, conic = inv(Sigma2d)), eigenvalue quad expansion at 2.6
# sigma, and computeColorFromSH with dir mapped back into the capture frame
# (f_rest lives in that frame — see assets/splat.py). FRAG is the rasterizer
# power function + the app's exp2 fog; it also writes the scene RT's coverage
# attachment (location 1). The pass runs AFTER all opaque geometry,
# depth-tested, no depth WRITE: splats blend over what is behind them and
# nearer opaque surfaces still occlude them (supersedes decision D-b).
VERT_SPLAT = """
#version 330
in vec2 in_corner;                    // quad template, per-vertex (-1..1)
in int in_ord;                        // per-instance sorted splat index
uniform mat4 u_model, u_view, u_viewproj;
uniform vec2 u_viewport, u_focal;     // px, px (focal = 0.5*H/tan(fov/2))
uniform vec3 u_cam_pos;
uniform sampler2D u_tex_core;         // RGBA32F: center.xyz, alpha
uniform sampler2D u_tex_shape;        // RGBA16F x3/splat: quat | scale | rgb
uniform sampler2D u_tex_sh;           // RGBA16F x16/splat: coef-major RGB
uniform int u_w_core, u_w_shape, u_w_sh;
uniform int u_has_sh;
uniform float u_alpha_cut;            // skip splats fainter than this
uniform float u_max_radius;           // px cap on the quad half-extent
out vec2 v_xy;                        // fragment offset from center, px
out vec3 v_conic;                     // inverse 2D cov (a, b, c)
out vec3 v_col;                       // DC + SH sum (unclamped)
out float v_alpha, v_fogd;

vec4 fetch1(sampler2D t, int lin, int w) {
    return texelFetch(t, ivec2(lin % w, lin / w), 0);
}

vec3 sh_at(int si, int j) {           // capture-frame SH coefficient vec3
    return fetch1(u_tex_sh, si * 16 + j, u_w_sh).rgb;
}

void main() {
    int si = in_ord;
    vec4 core = fetch1(u_tex_core, si, u_w_core);
    vec4 qq = fetch1(u_tex_shape, si * 3, u_w_shape);    // packed (w,x,y,z)
    vec4 sd = fetch1(u_tex_shape, si * 3 + 1, u_w_shape);  // scale
    vec4 cd = fetch1(u_tex_shape, si * 3 + 2, u_w_shape);  // rgb (DC+0.5)
    if (core.w < u_alpha_cut) { gl_Position = vec4(2.0); return; }

    vec4 wp = u_model * vec4(core.xyz, 1.0);
    vec4 vm4 = u_view * wp;
    vec4 cv = vm4;
    float d = -cv.z;
    if (d < 0.05) { gl_Position = vec4(2.0); return; }
    vec4 cp = u_viewproj * wp;
    if (cp.w <= 0.0) { gl_Position = vec4(2.0); return; }

    // computeCov3D, reference conventions EXACTLY: R from the wxyz quaternion,
    // M = S*R (row-scaled), Sigma = M^T M — Sigma lives in the node's LOCAL
    // (payload) frame; the node transform folds into T below (the reference
    // treats covariances as bilinear forms: cov2 = T^T Sigma T).
    float r = qq.x, x = qq.y, y = qq.z, z = qq.w;
    mat3 R = mat3(vec3(1.0 - 2.0 * (y * y + z * z), 2.0 * (x * y - r * z),
                       2.0 * (x * z + r * y)),
                   vec3(2.0 * (x * y + r * z), 1.0 - 2.0 * (x * x + z * z),
                        2.0 * (y * z - r * x)),
                   vec3(2.0 * (x * z - r * y), 2.0 * (y * z + r * x),
                        1.0 - 2.0 * (x * x + y * y)));
    mat3 DS = mat3(vec3(sd.x, 0.0, 0.0), vec3(0.0, sd.y, 0.0),
                   vec3(0.0, 0.0, sd.z));
    mat3 MS = DS * R;
    mat3 S3 = transpose(MS) * MS;

    // computeCov2D: T = J * W, rows of W taken from (view*model) so the node
    // transform (incl. scale) enters the Jacobian chain, matching the folding
    // the rasterizer would do for a transformed point cloud.
    mat4 VM = u_view * u_model;
    vec3 w0 = vec3(VM[0][0], VM[1][0], VM[2][0]);
    vec3 w1 = vec3(VM[0][1], VM[1][1], VM[2][1]);
    vec3 w2 = vec3(VM[0][2], VM[1][2], VM[2][2]);
    vec3 T0 = u_focal.x * (w0 - cv.x * w2 / d) / d;
    vec3 T1 = u_focal.y * (w1 - cv.y * w2 / d) / d;
    float a = dot(T0, S3 * T0) + 0.3;
    float b = dot(T0, S3 * T1);
    float c = dot(T1, S3 * T1) + 0.3;
    float det = a * c - b * b;
    if (det <= 1e-9) { gl_Position = vec4(2.0); return; }
    v_conic = vec3(c, -b, a) / det;

    // eigen-expansion for the quad corners
    float mid = 0.5 * (a + c);
    float disc = sqrt(max(mid * mid - det, 0.0));
    float l1 = mid + disc, l2 = mid - disc;
    vec2 u1 = abs(b) > 1e-6 ? normalize(vec2(b, l1 - a))
                            : (a >= c ? vec2(1.0, 0.0) : vec2(0.0, 1.0));
    vec2 u2 = vec2(-u1.y, u1.x);
    float e1 = min(2.6 * sqrt(max(l1, 0.0)), u_max_radius);
    float e2 = min(2.6 * sqrt(max(l2, 0.0)), u_max_radius);
    vec2 off = in_corner.x * e1 * u1 + in_corner.y * e2 * u2;

    // DC color + SH bands (computeColorFromSH, capture-frame direction)
    vec3 col = cd.rgb;
    if (u_has_sh == 1) {
        vec3 daw = normalize(wp.xyz - u_cam_pos);
        vec3 dai = transpose(inverse(mat3(u_model))) * daw;   // world -> app
        vec3 dir = normalize(vec3(dai.x, -dai.z, dai.y));     // app -> capture
        float X = dir.x, Y = dir.y, Z = dir.z;
        float xx = X * X, yy = Y * Y, zz = Z * Z;
        float xy = X * Y, yz = Y * Z, xz = X * Z;
        const float C1 = 0.4886025111690151;
        col += vec3(-C1 * Y * sh_at(si, 1).r + C1 * Z * sh_at(si, 2).r
                    - C1 * X * sh_at(si, 3).r,
                    -C1 * Y * sh_at(si, 1).g + C1 * Z * sh_at(si, 2).g
                    - C1 * X * sh_at(si, 3).g,
                    -C1 * Y * sh_at(si, 1).b + C1 * Z * sh_at(si, 2).b
                    - C1 * X * sh_at(si, 3).b);
        const float D0 = 1.0925484305920792, D1 = -1.0925484305920792;
        const float D2 = 0.31539156525252005, D4 = 0.5462742152960396;
        vec3 b2 = D0 * xy * sh_at(si, 4) + D1 * yz * sh_at(si, 5)
                + D2 * (2.0 * zz - xx - yy) * sh_at(si, 6)
                + D1 * xz * sh_at(si, 7) + D4 * (xx - yy) * sh_at(si, 8);
        col += b2;
        const float E0 = -0.5900435899266435, E1 = 2.890611442640579;
        const float E2 = -0.4570457994644658, E3 = 0.3731763325901154;
        const float E5 = 1.4453057213202894;
        vec3 b3 = E0 * Y * (3.0 * xx - yy) * sh_at(si, 9)
                + E1 * xy * Z * sh_at(si, 10)
                + E2 * Y * (4.0 * zz - xx - yy) * sh_at(si, 11)
                + E3 * Z * (2.0 * zz - 3.0 * xx - 3.0 * yy) * sh_at(si, 12)
                + E2 * X * (4.0 * zz - xx - yy) * sh_at(si, 13)
                + E5 * Z * (xx - yy) * sh_at(si, 14)
                + E0 * X * (xx - 3.0 * yy) * sh_at(si, 15);
        col += b3;
    }
    v_col = col;
    v_xy = off;
    v_alpha = core.w;
    v_fogd = length(wp.xyz - u_cam_pos);
    vec2 ndc = cp.xy / cp.w + off * 2.0 / u_viewport;
    gl_Position = vec4(ndc, cp.z / cp.w, 1.0);
}
"""

FRAG_SPLAT = f"""
#version 330
in vec2 v_xy;
in vec3 v_conic;
in vec3 v_col;
in float v_alpha;
in float v_fogd;
layout(location = 0) out vec4 frag;
layout(location = 1) out vec4 fragCov;   // RT coverage channel: SAO skips these
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
const vec3 FOG_COLOR = vec3({WORLD.fog_color[0]}, {WORLD.fog_color[1]}, {WORLD.fog_color[2]});
const float FOG_DENSITY = {WORLD.fog_density_exp2};

void main() {{
    // rasterizer CUDA: power = -0.5(conic.x dx^2 + conic.z dy^2) - conic.y dxdy
    float dx = v_xy.x, dy = v_xy.y;
    float power = -0.5 * (v_conic.x * dx * dx + v_conic.z * dy * dy)
                  - v_conic.y * dx * dy;
    if (power > 0.0) discard;
    float al = min(0.99, v_alpha * exp(max(power, -12.0)));
    if (al < 0.004) discard;
    vec3 outc = max(v_col, 0.0);
    float fog = (1.0 - exp(-FOG_DENSITY * FOG_DENSITY * v_fogd * v_fogd)) * (1.0 - u_fog_off);
    outc = mix(outc, FOG_COLOR, fog);
    frag = vec4(outc, al);
    // Coverage channel: written as vec4(1,0,0,1) — under SRC_ALPHA blend the
    // attachment accumulates al*1 + (1-al)*prev = 1 - Π(1-alpha) EXACTLY,
    // i.e. "probability a splat is the visible surface here". The composite
    // pass uses it to fade SAO out over splats (the AO depth buffer only
    // knows the opaque scene). Single-attachment targets ignore this output.
    fragCov = vec4(1.0, 0.0, 0.0, 1.0);
}}
"""

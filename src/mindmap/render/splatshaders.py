"""GLSL for the Gaussian splat pass (split out of app/shaders.py).

Kept Qt-free beside render/splatgpu.py, which uploads the buffers these
programs read. app/shaders.py re-exports both names, so viewport.py, the
diag scripts and the GPU tests keep importing them from either module.

The HTML viewer (htmlexport/static/mm-shaders.js) is a token-for-token port
of VERT_SPLAT/FRAG_SPLAT: change one, change the other, and keep the token
contract in tests/unit/test_html_export.py green. VERT_SPLAT_ATTR (the F3
slim attribute program) is app-side only — WebGL has no compute pre-pass to
feed it — so it is deliberately outside that contract.
"""

from mindmap.spec_constants import WORLD


# -----------------------------------------------------------------------------
# P1 (redesignSplatRender.md): cross-fade range table capacity for the GLOBAL
# atlas draw. Keep in sync with "#define FADE_MAX" in VERT_SPLAT below —
# render/splatatlas_gpu.py sizes the uniform upload with this value.
FADE_MAX = 64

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
uniform int u_sh_stride;                 // texels per splat in u_tex_sh (1 + coeffs)
uniform int u_sh_deg;                    // SH degree uploaded: 1..3 (bands above are skipped)
uniform float u_alpha_cut;            // skip splats fainter than this
uniform float u_max_radius;           // px cap on the quad half-extent
// P1 (redesignSplatRender): per-slot cross-fade weights for the GLOBAL atlas
// draw, where one draw covers many (block, level) ranges with different
// fade states. u_fade_ranges holds up to FADE_MAX sorted (start, end-excl,
// weight) records for the slot ranges currently fading/blending; u_n_ranges=0
// disables the lookup (the per-record path passes 0 and uses u_fade alone).
#define FADE_MAX 64
uniform int u_n_ranges;
uniform vec4 u_fade_ranges[FADE_MAX];
out vec2 v_xy;                        // fragment offset from center, px
out vec3 v_conic;                     // inverse 2D cov (a, b, c)
out vec3 v_col;                       // DC + SH sum (unclamped)
out float v_alpha, v_fogd;
out float v_fade;                     // per-slot weight (1 = opaque)

vec4 fetch1(sampler2D t, int lin, int w) {
    return texelFetch(t, ivec2(lin % w, lin / w), 0);
}

float slot_weight(int si) {           // binary search: range containing slot si
    if (u_n_ranges <= 0) return 1.0;
    int lo = 0, hi = u_n_ranges - 1;
    while (lo < hi) {                 // first range whose end exceeds si
        int mid = (lo + hi) / 2;
        if (float(si) >= u_fade_ranges[mid].y) lo = mid + 1; else hi = mid;
    }
    vec4 r = u_fade_ranges[lo];
    return (float(si) >= r.x && float(si) < r.y) ? r.z : 1.0;
}

vec3 sh_at(int si, int j) {           // capture-frame SH coefficient vec3
    return fetch1(u_tex_sh, si * u_sh_stride + j, u_w_sh).rgb;
}

void main() {
    int si = in_ord;
    // M6: the sorters leave CULL_SLOT (-1) for splats the camera cannot see;
    // rejecting them BEFORE any texelFetch is what keeps a 5M capture orbitable.
    if (si < 0) { gl_Position = vec4(2.0, 2.0, 0.0, 1.0); return; }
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
    vec3 T0 = u_focal.x * (w0 + cv.x * w2 / d) / d;
    vec3 T1 = u_focal.y * (w1 + cv.y * w2 / d) / d;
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
        if (u_sh_deg >= 2) {
            vec3 b2 = D0 * xy * sh_at(si, 4) + D1 * yz * sh_at(si, 5)
                    + D2 * (2.0 * zz - xx - yy) * sh_at(si, 6)
                    + D1 * xz * sh_at(si, 7) + D4 * (xx - yy) * sh_at(si, 8);
            col += b2;
        }
        const float E0 = -0.5900435899266435, E1 = 2.890611442640579;
        const float E2 = -0.4570457994644658, E3 = 0.3731763325901154;
        const float E5 = 1.4453057213202894;
        if (u_sh_deg >= 3) {
            vec3 b3 = E0 * Y * (3.0 * xx - yy) * sh_at(si, 9)
                    + E1 * xy * Z * sh_at(si, 10)
                    + E2 * Y * (4.0 * zz - xx - yy) * sh_at(si, 11)
                    + E3 * Z * (2.0 * zz - 3.0 * xx - 3.0 * yy) * sh_at(si, 12)
                    + E2 * X * (4.0 * zz - xx - yy) * sh_at(si, 13)
                    + E5 * Z * (xx - yy) * sh_at(si, 14)
                    + E0 * X * (xx - 3.0 * yy) * sh_at(si, 15);
            col += b3;
        }
    }
    v_col = col;
    v_xy = off;
    v_alpha = core.w;
    v_fade = slot_weight(si);         // 1.0 unless this slot is cross-fading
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
in float v_fade;
layout(location = 0) out vec4 frag;
layout(location = 1) out vec4 fragCov;   // RT coverage channel: SAO skips these
uniform float u_fog_off;        // View ▸ Black Fog: 1.0 defeats the exp2 fog
uniform float u_fade;           // LOD level-switch cross-fade (1 = opaque)
uniform vec4 u_tone;            // Tone popup: x=brightness y=gamma z=contrast w=saturation
const vec3 FOG_COLOR = vec3({WORLD.fog_color[0]}, {WORLD.fog_color[1]}, {WORLD.fog_color[2]});
const float FOG_DENSITY = {WORLD.fog_density_exp2};

void main() {{
    // rasterizer CUDA: power = -0.5(conic.x dx^2 + conic.z dy^2) - conic.y dxdy
    float dx = v_xy.x, dy = v_xy.y;
    float power = -0.5 * (v_conic.x * dx * dx + v_conic.z * dy * dy)
                  - v_conic.y * dx * dy;
    if (power > 0.0) discard;
    float al = min(0.99, v_alpha * exp(max(power, -12.0))) * u_fade * v_fade;
    if (al < 0.004) discard;
    vec3 outc = v_col * u_tone.x;
    outc = (outc - 0.5) * u_tone.z + 0.5;                     // contrast
    outc = pow(max(outc, vec3(0.0)), vec3(1.0 / max(u_tone.y, 0.01)));   // gamma
    outc = mix(vec3(dot(outc, vec3(0.2126, 0.7152, 0.0722))), outc, u_tone.w);
    outc = max(outc, 0.0);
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

# F3: the slim draw program used when the compute pre-pass (render/splatattr.py
# chunk in the sorter's prep dispatch) has filled the per-splat attribute
# texture. Everything VERT_SPLAT computes — clip pos, conic, eigen quad basis,
# SH colour, alpha, fog distance — arrives as 2 bit-packed RGBA32F texels
# per splat (the P2c packed 32 B row), so the per-vertex work is one sentinel test, two
# texelFetches, their unpack and a corner offset. Same varyings, so FRAG_SPLAT
# is shared unchanged (and the exporter keeps shipping VERT_SPLAT for WebGL,
# which has no compute).
# P1.5: the same program draws the GLOBAL ATLAS (slot-indexed attr texture),
# where in_ord is an atlas slot — so the per-slot u_fade_ranges weight table
# lives here too (identical lookup to VERT_SPLAT, same #define).
VERT_SPLAT_ATTR = """
#version 430
in vec2 in_corner;                    // quad template, per-vertex (-1..1)
in int in_ord;                        // per-instance sorted attr row
uniform sampler2D u_tex_attr;         // RGBA32F, 2 packed texels/splat
uniform int u_w_attr;
uniform vec2 u_viewport;              // px (ndc -> px corner offset)
#define FADE_MAX 64
uniform int u_n_ranges;               // per-slot cross-fade table (atlas draws)
uniform vec4 u_fade_ranges[FADE_MAX];
out vec2 v_xy;                        // fragment offset from center, px
out vec3 v_conic;                     // inverse 2D cov (a, b, c)
out vec3 v_col;                       // DC + SH sum (P2c 10-bit packed)
out float v_alpha, v_fogd;
out float v_fade;                     // per-slot weight (atlas), else 1.0

vec4 fetch1(sampler2D t, int lin, int w) {
    return texelFetch(t, ivec2(lin % w, lin / w), 0);
}

vec2 ph(float pw) {                   // unpackHalf2x16 of a bit-cast word
    return unpackHalf2x16(uint(floatBitsToInt(pw)));
}

vec3 unpack_col(float pw) {           // 10+10+10 mantissas | 2-bit shared scale
    uint cw = uint(floatBitsToInt(pw));
    float sc = float(1u << ((cw >> 30u) & 3u));
    return vec3(float(cw & 0x3FFu), float((cw >> 10u) & 0x3FFu),
                float((cw >> 20u) & 0x3FFu)) * (sc / 1023.0);
}

float slot_weight(int si) {           // binary search: range containing slot si
    if (u_n_ranges <= 0) return 1.0;
    int lo = 0, hi = u_n_ranges - 1;
    while (lo < hi) {
        int mid = (lo + hi) / 2;
        if (float(si) >= u_fade_ranges[mid].y) lo = mid + 1; else hi = mid;
    }
    vec4 r = u_fade_ranges[lo];
    return (float(si) >= r.x && float(si) < r.y) ? r.z : 1.0;
}

void main() {
    int si = in_ord;
    v_fade = slot_weight(si);
    // culled slots never reach a sort's head, so their attr rows are stale —
    // reject before any fetch, exactly like VERT_SPLAT does.
    if (si < 0) { gl_Position = vec4(2.0, 2.0, 0.0, 1.0); return; }
    int b = si * 2;
    vec4 a0 = fetch1(u_tex_attr, b, u_w_attr);       // ndc.xyz f32 | col
    vec4 a1 = fetch1(u_tex_attr, b + 1, u_w_attr);   // conic|alpha|e|theta
    vec4 ab = vec4(ph(a1.x), ph(a1.y));               // a, b, c, alpha
    vec2 ef = ph(a1.z);                              // e1, e2
    vec2 tf = ph(a1.w);                              // theta, fogd
    // TDR safety net (2026-12-19): a stale/garbage attr row must never
    // rasterize. Non-finite coords or > 4096 px extents are rejected like
    // a culled slot -- an uninitialized texel cannot hang the fill rate.
    if (!(a0.x == a0.x) || !(a0.y == a0.y) || !(a0.z == a0.z)
            || !(ef.x >= 0.0) || !(ef.y >= 0.0)
            || ef.x > 4096.0 || ef.y > 4096.0) {
        gl_Position = vec4(2.0, 2.0, 0.0, 1.0); return;
    }
    float cs = cos(tf.x), sn = sin(tf.x);
    // e1*u1 = e1*(cs,sn); e2*u2 = e2*(-sn,cs) — u2 = perp(u1) exactly
    vec2 off = in_corner.x * ef.x * vec2(cs, sn)
             + in_corner.y * ef.y * vec2(-sn, cs);
    v_xy = off;
    v_conic = ab.xyz;
    v_alpha = ab.w;
    v_col = unpack_col(a0.w);
    v_fogd = tf.y;
    vec2 ndc = a0.xy + off * 2.0 / u_viewport;
    gl_Position = vec4(ndc, a0.z, 1.0);
}
"""

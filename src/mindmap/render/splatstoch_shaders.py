"""GLSL for the experimental stochastic splat renderer (P6,
redesignSplatRender.md). Opt-in (``splat.stochastic`` / ``MINDMAP_SPLAT_STOCH=1``);
the shipped sorted path is untouched.

Three passes replace the blend-sort draw:
  * FRAG_STOCH — the splat fragment keeps itself with probability = its gaussian
    alpha (per-pixel coverage), writing OPAQUE colour + depth into a private
    target. No blend sort: hardware depth test orders splats, early-Z rejects
    overdraw, and the radix chain is skipped entirely.
  * FRAG_STOCH_ACCUM — temporal accumulation: history += this frame's kept
    colour/coverage (premultiplied). Over N frames the kept fraction converges to
    the alpha composite (the upstream stochastic-splat-renderer / taa idea).
  * FRAG_STOCH_COMP — normalise history and blend it over the scene exactly where
    the sorted splat pass sits, clipping splats behind opaque geometry by a depth
    comparison, and writing the SAO coverage channel like the sorted pass.

The vertex stage is the shared VERT_SPLAT_ATTR (the P2c baked attribute row), so
the stochastic pass reuses the dense prep bake; only the order is dropped.
"""

from mindmap.spec_constants import WORLD

# Stochastic coverage fragment. Varyings match VERT_SPLAT_ATTR exactly.
FRAG_STOCH = f"""
#version 430
in vec2 v_xy;
in vec3 v_conic;
in vec3 v_col;
in float v_alpha;
in float v_fogd;
in float v_fade;
layout(location = 0) out vec4 frag;
uniform float u_seed;             // per-frame hash seed (independent samples)
uniform float u_fog_off;
uniform vec4 u_tone;
const vec3 FOG_COLOR = vec3({WORLD.fog_color[0]}, {WORLD.fog_color[1]}, {WORLD.fog_color[2]});
const float FOG_DENSITY = {WORLD.fog_density_exp2};

float hash12(vec2 p) {{
    vec3 p3 = fract(vec3(p.xyx) * 0.1031);
    p3 += dot(p3, p3.yzx + 33.33);
    return fract((p3.x + p3.y) * p3.z);
}}

void main() {{
    float dx = v_xy.x, dy = v_xy.y;
    float power = -0.5 * (v_conic.x * dx * dx + v_conic.z * dy * dy)
                  - v_conic.y * dx * dy;
    if (power > 0.0) discard;
    float al = min(0.99, v_alpha * exp(max(power, -12.0))) * v_fade;
    if (al < 0.004) discard;
    // stochastic coverage: keep this fragment with probability al. Over many
    // accumulated frames the kept fraction -> al, reproducing the alpha blend.
    if (hash12(gl_FragCoord.xy + u_seed) >= al) discard;
    vec3 outc = v_col * u_tone.x;
    outc = (outc - 0.5) * u_tone.z + 0.5;
    outc = pow(max(outc, vec3(0.0)), vec3(1.0 / max(u_tone.y, 0.01)));
    outc = mix(vec3(dot(outc, vec3(0.2126, 0.7152, 0.0722))), outc, u_tone.w);
    outc = max(outc, 0.0);
    float fog = (1.0 - exp(-FOG_DENSITY * FOG_DENSITY * v_fogd * v_fogd)) * (1.0 - u_fog_off);
    outc = mix(outc, FOG_COLOR, fog);
    frag = vec4(outc, 1.0);        // opaque kept sample (a=1 marks coverage)
}}
"""

# Temporal accumulation (exponential): history = decay*history + this frame's
# kept colour/coverage. decay = 1 - 1/N: N=64 at rest (clean), N~8 moving
# (responsive, limited ghosting). Composite normalises by 1/(1-decay).
FRAG_STOCH_ACCUM = """
#version 330
in vec2 vUv;
layout(location = 0) out vec4 frag;
uniform sampler2D u_stoch;        // this frame: rgb = kept colour, a = 1 kept
uniform sampler2D u_hist;         // running exponential sum
uniform float u_decay;
void main() {
    vec4 s = texture(u_stoch, vUv);
    vec4 h = texture(u_hist, vUv);
    frag = vec4(h.rgb * u_decay + s.rgb * s.a, h.a * u_decay + s.a);
}
"""

# Scene colour copy (composite reads the scene from a copy so it can write the
# scene RT in place — no read/write hazard on the same texture).
FRAG_STOCH_COPY = """
#version 330
in vec2 vUv;
layout(location = 0) out vec4 frag;
uniform sampler2D u_src;
void main() { frag = texture(u_src, vUv); }
"""

# Composite: normalise history, blend over the scene, clip behind opaque.
FRAG_STOCH_COMP = """
#version 330
in vec2 vUv;
layout(location = 0) out vec4 frag;
layout(location = 1) out vec4 fragCov;
uniform sampler2D u_scene;        // scene colour copy (opaque + earlier splats)
uniform sampler2D u_hist;         // accumulated splat sum
uniform sampler2D u_stoch_depth;  // this frame's nearest kept splat depth
uniform sampler2D u_scene_depth;  // opaque scene depth
uniform float u_n;                // frames accumulated (>=1)
void main() {
    vec4 h = texture(u_hist, vUv);
    vec3 scene = texture(u_scene, vUv).rgb;
    float cov = clamp(h.a / u_n, 0.0, 1.0);
    // clip splats behind opaque geometry: nearest kept splat deeper than scene
    float sd = texture(u_stoch_depth, vUv).r;
    float od = texture(u_scene_depth, vUv).r;
    if (sd >= od) cov = 0.0;
    vec3 col = h.rgb / max(h.a, 1e-4);
    frag = vec4(mix(scene, col, cov), 1.0);
    fragCov = vec4(cov, 0.0, 0.0, 1.0);   // SAO coverage, like the sorted pass
}
"""
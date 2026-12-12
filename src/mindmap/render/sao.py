"""SAO post chain — faithful port of three.js r15x SAOShader + DepthLimitedBlurShader.

Chain (matching SAOPass with the web app's params, spec §2 Post chain):
  scene RT (color+depth tex) -> SAO mask -> vBlur -> hBlur -> composite(beauty*mask)

App-set params: saoIntensity 0.009, saoBias -0.122, saoScale 3.78,
saoBlurRadius 8 (kernel), saoKernelRadius 12.87 px, output Default;
defaults from SAOPass: minResolution 0, blurStdDev 4, blurDepthCutoff 0.01.
"""

from __future__ import annotations

import math

# --------------------------------------------------------------------- constants
NUM_SAMPLES = 7
NUM_RINGS = 4
KERNEL_RADIUS = 8          # blur samples (floor(saoBlurRadius))
BLUR_STD_DEV = 4.0


def blur_weights(kernel_radius=KERNEL_RADIUS, std_dev=BLUR_STD_DEV):
    """three BlurShaderUtils.createSampleWeights — gaussian(0..radius)."""
    return [math.exp(-(i * i) / (2.0 * std_dev * std_dev)) / (math.sqrt(2.0 * math.pi) * std_dev)
            for i in range(kernel_radius + 1)]


def blur_offsets(kernel_radius=KERNEL_RADIUS, direction=(1.0, 0.0)):
    """createSampleOffsets: i * uvIncrement."""
    return [(direction[0] * i, direction[1] * i) for i in range(kernel_radius + 1)]


VERT_QUAD = """
#version 330
in vec2 in_xy;
out vec2 vUv;
void main() {
    vUv = in_xy * 0.5 + 0.5;
    gl_Position = vec4(in_xy, 0.0, 1.0);
}
"""

FRAG_SAO = """
#version 330
in vec2 vUv;
uniform sampler2D uDepth;
uniform mat4 uProj;
uniform mat4 uInvProj;
uniform float uNear;
uniform float uFar;
uniform vec2 uSize;
uniform float uScale;
uniform float uIntensity;
uniform float uBias;
uniform float uKernelRadius;
out vec4 frag;

const float EPS = 1e-6;
const float PI2 = 6.283185307179586;
const int NUM_SAMPLES = 7;
const int NUM_RINGS = 4;
const float ANGLE_STEP = PI2 * float(NUM_RINGS) / float(NUM_SAMPLES);
const float INV_NUM_SAMPLES = 1.0 / float(NUM_SAMPLES);

float rnd(vec2 co) {
    return fract(sin(dot(co, vec2(12.9898, 78.233))) * 43758.5453);
}
float getDepth(vec2 uv) { return texture(uDepth, uv).x; }
float getViewZ(float depth) { return (uNear * uFar) / ((uFar - uNear) * depth - uFar); }
vec3 getViewPosition(vec2 uv, float depth, float viewZ) {
    float clipW = uProj[2][3] * viewZ + uProj[3][3];
    vec4 clip = vec4((vec3(uv, depth) - 0.5) * 2.0, 1.0);
    clip *= clipW;
    return (uInvProj * clip).xyz;
}
float getOcclusion(vec3 cpos, vec3 cnorm, vec3 spos) {
    vec3 d = spos - cpos;
    float vd = length(d);
    float ssd = (uScale / uFar) * vd;
    return max(0.0, (dot(cnorm, d) / ssd) - uBias) / (1.0 + ssd * ssd);
}
void main() {
    float depth = getDepth(vUv);
    if (depth >= (1.0 - EPS)) discard;
    float viewZ = getViewZ(depth);
    vec3 viewPos = getViewPosition(vUv, depth, viewZ);
    vec3 N = normalize(cross(dFdx(viewPos), dFdy(viewPos)));
    float angle = rnd(vUv) * PI2;
    vec2 radius = vec2(uKernelRadius * INV_NUM_SAMPLES) / uSize;
    vec2 radiusStep = radius;
    float occSum = 0.0;
    float wSum = 0.0;
    for (int i = 0; i < NUM_SAMPLES; i++) {
        vec2 sampleUv = vUv + vec2(cos(angle), sin(angle)) * radius;
        radius += radiusStep;
        angle += ANGLE_STEP;
        float sd = getDepth(sampleUv);
        if (sd >= (1.0 - EPS)) continue;
        float svz = getViewZ(sd);
        vec3 spos = getViewPosition(sampleUv, sd, svz);
        occSum += getOcclusion(viewPos, N, spos);
        wSum += 1.0;
    }
    if (wSum == 0.0) discard;
    float ao = occSum * (uIntensity / wSum);
    frag = vec4(vec3(1.0 - ao), 1.0);
}
"""

FRAG_BLUR = """
#version 330
in vec2 vUv;
uniform sampler2D uDiffuse;
uniform sampler2D uDepth;
uniform vec2 uSize;
uniform float uNear;
uniform float uFar;
uniform float uDepthCutoff;
uniform vec2 uOffsets[9];
uniform float uWeights[9];
out vec4 frag;

const float EPS = 1e-6;
float getDepth(vec2 uv) { return texture(uDepth, uv).x; }
float getViewZ(float depth) { return (uNear * uFar) / ((uFar - uNear) * depth - uFar); }
void main() {
    float depth = getDepth(vUv);
    if (depth >= (1.0 - EPS)) discard;
    float centerViewZ = -getViewZ(depth);
    bool rBreak = false;
    bool lBreak = false;
    float weightSum = uWeights[0];
    vec4 sum = texture(uDiffuse, vUv) * weightSum;
    for (int i = 1; i <= 8; i++) {
        float w = uWeights[i];
        vec2 off = uOffsets[i] / uSize;
        vec2 suv = vUv + off;
        float vz = -getViewZ(getDepth(suv));
        if (abs(vz - centerViewZ) > uDepthCutoff) rBreak = true;
        if (!rBreak) {
            sum += texture(uDiffuse, suv) * w;
            weightSum += w;
        }
        suv = vUv - off;
        vz = -getViewZ(getDepth(suv));
        if (abs(vz - centerViewZ) > uDepthCutoff) lBreak = true;
        if (!lBreak) {
            sum += texture(uDiffuse, suv) * w;
            weightSum += w;
        }
    }
    frag = sum / weightSum;
}
"""

FRAG_COMPOSITE = """
#version 330
in vec2 vUv;
uniform sampler2D uColor;
uniform sampler2D uMask;
uniform sampler2D uCov;         // splat coverage (attachment 1 of the scene RT)
uniform float uUseMask;
out vec4 frag;
void main() {
    vec3 c = texture(uColor, vUv).rgb;
    if (uUseMask > 0.5) {
        // AO comes from the OPAQUE depth buffer only; where gaussian splats
        // are the visible surface, that depth is behind them - fade the
        // occlusion out by the accumulated splat alpha (splat plan, supersedes D-b)
        float cov = clamp(texture(uCov, vUv).r, 0.0, 1.0);
        c *= mix(texture(uMask, vUv).rgb, vec3(1.0), cov);
    }
    frag = vec4(c, 1.0);
}
"""

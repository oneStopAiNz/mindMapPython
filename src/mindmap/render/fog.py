"""Shared depth-fog contract between every fog-applying program (2026-12-26).

Before Camera ▸ Fog Settings…, colour/density were f-string constants baked
into each fragment program and only the on/off gate (u_fog_off) was dynamic.
This module owns the unified uniform set so ALL fog attributes live-edit at
runtime — no shader rebuild:

    u_fog_off      legacy gate: 1.0 defeats the fog (Black Fog toggle)
    u_fog_color    blend target (was FOG_COLOR / vec3(0.0) literals)
    u_fog_density  exp2 density (0 = no fog)
    u_fog_falloff  exponent on (density * distance); 2.0 == FogExp2
    u_fog_opacity  strength cap of the blend factor (0..1)
    u_fog_min      distance below which fog is fully clear
    u_fog_max      distance at which fog saturates (0 = open-ended window)

mindmap_fog(depth) reproduces the shipped look bit-for-bit at the spec
defaults: min 0, max 0 (open), falloff 2, opacity 1, colour black, density
0.002 -> (1 - exp(-(density*d)^2)) mixed toward black, exactly as the six
fragment programs computed it inline before.

Programs include FOG_GLSL verbatim; every frame the viewport fans the live
state out through fog_uniform_values() + set_fog_uniforms() (both Qt-free,
also used by render/splatstoch.py for its private program).
"""

from __future__ import annotations

from mindmap.spec_constants import WORLD

# --------------------------------------------------------------------- GLSL
FOG_GLSL = """
uniform float u_fog_off;        // Camera ▸ Black Fog: 1.0 defeats the fog
uniform vec3 u_fog_color;       // fog colour (blend target)
uniform float u_fog_density;    // exp2 density (0 = no fog)
uniform float u_fog_falloff;    // exponent on (density * distance), 2 = exp2
uniform float u_fog_opacity;    // blend-factor strength cap (0..1)
uniform float u_fog_min;        // near cut-off: closer than this = clear
uniform float u_fog_max;        // far saturate: beyond this = full fog (0=open)
float mindmap_fog(float depth) {
    float d = max(depth - u_fog_min, 0.0);
    if (u_fog_max > 0.0) {
        d = min(d, max(u_fog_max - u_fog_min, 0.0));
    }
    float f = 1.0 - exp(-pow(max(u_fog_density * d, 0.0), u_fog_falloff));
    return clamp(f * u_fog_opacity, 0.0, 1.0) * (1.0 - u_fog_off);
}
"""

# ------------------------------------------------------------------- python
FOG_ATTRS = ("fog_enabled", "fog_color", "fog_density", "fog_falloff",
             "fog_opacity", "fog_min_distance", "fog_max_distance")

# spec defaults — what an old scene (no camera_view key) gets, and Reset targets
FOG_DEFAULTS: dict = {
    "enabled": True,
    "color": tuple(WORLD.fog_color),
    "density": float(WORLD.fog_density_exp2),
    "falloff": float(WORLD.fog_falloff),
    "opacity": float(WORLD.fog_opacity),
    "min_distance": float(WORLD.fog_min_distance),
    "max_distance": float(WORLD.fog_max_distance),
}


def fog_uniform_values(vp) -> dict:
    """{uniform: value} from a viewport's live fog attributes. getattr with the
    spec defaults keeps stub/diag viewports (only fog_enabled, or none at all)
    rendering the original look."""
    f = FOG_DEFAULTS
    on = bool(getattr(vp, "fog_enabled", f["enabled"]))
    color = tuple(getattr(vp, "fog_color", f["color"]))
    return {
        "u_fog_off": 0.0 if on else 1.0,
        "u_fog_color": (float(color[0]), float(color[1]), float(color[2])),
        "u_fog_density": float(getattr(vp, "fog_density", f["density"])),
        "u_fog_falloff": float(getattr(vp, "fog_falloff", f["falloff"])),
        "u_fog_opacity": float(getattr(vp, "fog_opacity", f["opacity"])),
        "u_fog_min": float(getattr(vp, "fog_min_distance", f["min_distance"])),
        "u_fog_max": float(getattr(vp, "fog_max_distance", f["max_distance"])),
    }


def set_fog_uniforms(prog, vp) -> None:
    """Write the whole fog uniform set into one program. Missing uniforms
    (a variant that optimised the fog out) are skipped, like render/splatgpu._set."""
    for name, value in fog_uniform_values(vp).items():
        try:
            u = prog[name]
        except KeyError:
            continue
        u.value = value


def fog_signature(vp) -> tuple:
    """Hashable change-guard over the fog state (paint-side rewrite skip)."""
    return tuple(repr(v) for v in fog_uniform_values(vp).values())

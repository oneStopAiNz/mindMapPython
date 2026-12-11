"""Style constants handed to the HTML viewer (single source of truth).

The embedded JS viewer never hardcodes tuning values: everything the GLSL
ports and the camera math need comes from ``spec_constants`` through this
dict, so the export tracks the app's values automatically. The parity test
(tests/unit/test_html_export.py) asserts the numbers still appear in the
JS-side shaders / behaviour where they are literal.
"""

from __future__ import annotations

from mindmap.render.sao import blur_offsets, blur_weights
from mindmap.spec_constants import CAMERA, CONTROLS, TOPIC, TWEEN, WORLD


def style_dict() -> dict:
    """All tuning values the viewer needs, JSON-safe."""
    return {
        "camera": {
            "fov": CAMERA.fov, "near": CAMERA.near, "far": CAMERA.far,
            "startPosition": list(CAMERA.start_position),
            "startTarget": list(CAMERA.start_target),
        },
        "controls": {
            "minDistance": CONTROLS.min_distance,
            "maxDistance": CONTROLS.max_distance,
            # render/camera.py: orbit clamps elevation to [0, 89deg]
            "maxElevationDeg": 89.0,
            "panScale": 1.6,                 # k = dist / viewH * 1.6
            "dollyPerDelta": 0.0015,         # wheel_dolly factor step
            "targetYMin": -100.0,            # MIN_TARGET_Y (render/camera.py)
            "targetYMax": 600.0,             # MAX_TARGET_Y
            "screenSpacePanning": CONTROLS.screen_space_panning,
        },
        "tween": {
            "homeMs": TWEEN.home_duration_ms,
            "focusMs": TWEEN.focus_duration_ms,
            "dblclickMs": TWEEN.dblclick_duration_ms,
            "tourMs": TWEEN.tour_duration_ms,
            "settleOffset": list(TWEEN.settle_offset),
        },
        "world": {
            "background": list(WORLD.background),
            "fogColor": list(WORLD.fog_color),
            "fogDensity": WORLD.fog_density_exp2,
            # viewport_paint._paint_ground: quad half-extent
            "groundHalf": 4000.0,
            # viewport_paint: lambert emissive levels per pass
            "emFiller": 0.04, "emTopic": 0.55,
            "textSpec": 1.0, "textShin": 42.0,
            "uTimeStep": TOPIC.animated_shader_u_time_step,
        },
        "topic": {
            "linkColor": list(TOPIC.link_color),
            "arrowPinnedColor": list(TOPIC.arrow_pinned_color),
            # _rebuild_dynamic: arrow(direction, q, size=arrow_scale[0] * 0.9)
            "arrowSize": TOPIC.arrow_scale[0] * 0.9,
            "arrowPickRadius": TOPIC.arrow_pick_radius,
            "arrowPickFov": TOPIC.arrow_pick_fov,
            "arrowSelectBox": TOPIC.arrow_select_box,
            "markerSize": TOPIC.axis_marker_size,
            "lightDistance": TOPIC.light_distance,
        },
        "sao": {
            "intensity": WORLD.sao["saoIntensity"],
            "bias": WORLD.sao["saoBias"],
            "scale": WORLD.sao["saoScale"],
            "kernelRadius": WORLD.sao["saoKernelRadius"],
            # viewport_postfx: saoBlurDepthCutoff * (far - near)
            "blurDepthCutoff": 0.01,
            # viewport._init_gl_inner installs BlurShaderUtils radius-8 weights
            "blurWeights": list(blur_weights()),
            "blurOffsetsV": list(blur_offsets(direction=(0.0, 1.0))),
            "blurOffsetsH": list(blur_offsets(direction=(1.0, 0.0))),
        },
        "outline": {
            # app/viewport_outline.py stroke colours (FRAG_SEL_OUTLINE add-in)
            "active": [1.00, 0.92, 0.26],
            "extra": [0.90, 0.50, 0.06],
            "strokePx": 3.0,
        },
    }

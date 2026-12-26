"""Scene/control tuning constants — originally transcribed from
docs/parity-spec.md (the web-app recovery record).

HISTORY: these values used to be a hard parity contract asserted by
tests/unit/test_scene_controls_contract.py. On 2026-12-04 the parity
constraint between this app and the web app was lifted (PLAN.md §12 D25):
the numbers below are the app's own defaults, free to diverge, and the test
pins them only as regression values.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CameraSpec:
    fov: float = 60.0
    near: float = 1.0
    far: float = 1000.0
    start_position: tuple = (0.0, 200.0, -400.0)
    start_target: tuple = (0.0, 0.0, 0.0)


@dataclass(frozen=True)
class ControlsSpec:
    """OrbitControls defaults — spec §4.2. Button codes: 0=ROTATE 1=DOLLY 2=PAN."""
    enable_damping: bool = True
    damping_factor: float = 0.05
    screen_space_panning: bool = False          # default OFF (View menu toggles)
    min_distance: float = 100.0
    max_distance: float = 800.0
    max_polar_angle_deg: float = 90.0
    mouse_left: str = "PAN"
    mouse_middle: str = "PAN_VERTICAL"          # app change (D25): mid-drag pans up/down
    mouse_right: str = "ROTATE"
    wheel: str = "DOLLY"
    touch_one: str = "PAN"
    touch_two: str = "DOLLY_ROTATE"


@dataclass(frozen=True)
class TweenSpec:
    """Programmatic camera moves — spec §2/§4.2. Exponential.InOut only."""
    easing: str = "exponential_in_out"
    home_duration_ms: int = 1000
    focus_duration_ms: int = 1000               # 'f' + pose steps
    dblclick_duration_ms: int = 1500            # fly-to
    tour_duration_ms: int = 1000                # PageUp/PageDown child tour
    settle_offset: tuple = (0.0, 100.0, -200.0)  # camera settles at center + offset


@dataclass(frozen=True)
class WorldSpec:
    """Scene/world values — spec §2."""
    background: tuple = (0.0, 0.0, 0.0)
    fog_color: tuple = (0.0, 0.0, 0.0)
    fog_density_exp2: float = 0.002
    # fog shape beyond the web's FogExp2 pair (Camera ▸ Fog Settings…, 2026-12-26):
    # falloff 2.0 + opacity 1.0 + open distance window reproduce the original
    # exp2 look EXACTLY, so scenes saved before the feature change nothing.
    fog_falloff: float = 2.0            # exponent on (density * distance)
    fog_opacity: float = 1.0            # strength cap of the blend factor
    fog_min_distance: float = 0.0       # depth below which fog is fully clear
    fog_max_distance: float = 0.0       # depth at which fog saturates (0 = open)
    height_offset_px: int = 62                  # header strip; canvas = innerH - 62
    # lights (exact table from spec §2)
    dir_light_blue_color: tuple = (0.0, 0.0, 1.0)
    dir_light_blue_intensity: float = 3.0
    dir_light_blue_position: tuple = (0.0, 1500.0, 1000.0)
    dir_light_deep_blue_color_hex: int = 0x002288
    dir_light_deep_blue_intensity: float = 3.0
    dir_light_deep_blue_position: tuple = (-1.0, -1.0, -1.0)
    ambient_color_hex: int = 0x555555
    point_grey: dict = field(default_factory=lambda: {
        "color": (0.5, 0.5, 0.5), "intensity": 550.0,
        "distance": 400.0, "decay": 0.9, "position": (0.0, 200.0, 200.0),
    })
    shadow_map_size: tuple = (2048, 2048)       # configured but shadow maps never render
    # ground
    ground_scale: tuple = (1e5, 2.0, 1e5)
    ground_color_hex: int = 0xBCBCBC
    ground_roughness: float = 0.4
    ground_metalness: float = 0.1
    grid_repeat: tuple = (2048, 8192)
    # fillers: 3 clusters x 500 boxes; colors NOT clamped to [0,1]
    filler_clusters: tuple = (
        {"gridPoint": 0.0, "colors": (0.73, 0.73, 0.73)},
        {"gridPoint": 1.9, "colors": (1.0, 2.0, 0.0)},
        {"gridPoint": 3.8, "colors": (2.0, 0.0, 0.0)},
    )
    filler_count_per_cluster: int = 500
    filler_footprint: tuple = (20.0, 20.0)
    filler_height_range: tuple = (10.0, 90.0)
    # post chain — SAO params (spec §2)
    sao: dict = field(default_factory=lambda: {
        "saoIntensity": 0.009, "saoBias": -0.122, "saoScale": 3.78,
        "saoBlurRadius": 8, "saoKernelRadius": 12.87,
    })
    shadow_toggle_target_pass: int = 1          # passes[1] == SAO


@dataclass(frozen=True)
class TopicSpec:
    """Topic construction values — spec §2, §7.9."""
    default_position: tuple = (0.0, 70.0, 0.0)
    default_scale: tuple = (50.0, 100.0, 50.0)
    box_y_offset: float = -20.0
    light_offset: tuple = (0.0, 130.0, -50.0)
    light_intensity: float = 10.0
    light_distance: float = 200.0
    light_decay: float = 0.0
    text_scale: float = 0.1
    text_rotation_y_rad: float = 3.141592653589793   # math.pi
    curve_segments: int = 12
    bevel_thickness: float = 2.0
    bevel_size: float = 5.0
    bevel_enabled: bool = True
    # link arrow (spec §2)
    arrow_cone: tuple = (1.0, 2.0, 10)
    arrow_cylinder: tuple = (0.4, 0.6, 3.0, 10)
    arrow_scale: tuple = (5.0, 5.0, 5.0)
    arrow_geom_rotate_x_rad: float = 1.5707963267948966  # math.pi/2
    link_segments: int = 20
    link_mid_raise: float = 10.0
    link_color: tuple = (1.0, 1.0, 0.0)          # yellow
    # functional arrow anchors (app extension; web arrows are decorative):
    arrow_pinned_color: tuple = (1.0, 0.45, 0.0)  # orange = dragged midpoint
    arrow_pick_radius: float = 24.0               # world sphere around the anchor
    arrow_pick_fov: float = 0.02                  # distance-scaled pick slack
    arrow_select_box: float = 36.0                # selection wireframe edge size
    selection_box_color_hex: int = 0xFFFF00
    axis_marker_size: float = 80.0
    animated_shader_u_time_step: float = 0.01
    # radial widget (spec §3.6)
    splash_radius: float = 50.0
    splash_segments: int = 25
    splash_opacity: float = 0.95
    button_arc_center: tuple = (0.0, 9.0, 0.0)
    button_arc_radius: float = 30.0
    button_arc_step_rad: float = 0.7853981633974483  # math.pi/4
    button_scale_532_unused: tuple = None


CAMERA = CameraSpec()
CONTROLS = ControlsSpec()
TWEEN = TweenSpec()
WORLD = WorldSpec()
TOPIC = TopicSpec()

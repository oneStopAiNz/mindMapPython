"""World, camera, controls, tween and topic geometry constants.

These values were originally transcribed from docs/parity-spec.md; the
webApp-parity constraint was lifted on 2026-12-04 (PLAN.md §12 D25), so the
tests below pin the APP's current regression values, not a web mirror. The
mouse map reflects the app's extended scheme (middle-drag = pan up/down).
"""

import math

from mindmap.spec_constants import CAMERA, CONTROLS, TWEEN, WORLD, TOPIC


def test_camera_start_pose():
    assert (CAMERA.fov, CAMERA.near, CAMERA.far) == (60.0, 1.0, 1000.0)
    assert CAMERA.start_position == (0.0, 200.0, -400.0)
    assert CAMERA.start_target == (0.0, 0.0, 0.0)


def test_controls_button_map():
    # App scheme: left=PAN (ground), right=ROTATE, middle=PAN up/down (D25),
    # wheel=DOLLY.
    assert CONTROLS.mouse_left == "PAN"
    assert CONTROLS.mouse_right == "ROTATE"
    assert CONTROLS.mouse_middle == "PAN_VERTICAL"
    assert CONTROLS.wheel == "DOLLY"
    assert (CONTROLS.touch_one, CONTROLS.touch_two) == ("PAN", "DOLLY_ROTATE")


def test_controls_physics_and_clamps():
    assert CONTROLS.enable_damping is True
    assert CONTROLS.damping_factor == 0.05
    assert CONTROLS.screen_space_panning is False
    assert (CONTROLS.min_distance, CONTROLS.max_distance) == (100.0, 800.0)
    assert math.isclose(CONTROLS.max_polar_angle_deg, 90.0)


def test_tween_contract():
    assert TWEEN.easing == "exponential_in_out"
    assert TWEEN.home_duration_ms == 1000
    assert TWEEN.dblclick_duration_ms == 1500
    assert TWEEN.focus_duration_ms == 1000
    assert TWEEN.tour_duration_ms == 1000
    # camera settles at fly-target + (0, +100, -200)
    assert TWEEN.settle_offset == (0.0, 100.0, -200.0)


def test_world_fog_background_and_offset():
    assert WORLD.background == (0.0, 0.0, 0.0)
    assert WORLD.fog_color == (0.0, 0.0, 0.0)
    assert WORLD.fog_density_exp2 == 0.002
    # fog shaping defaults (Camera ▸ Fog Settings…, 2026-12-26) reproduce the
    # classic exp2-black look: falloff 2, full opacity, open distance window
    assert WORLD.fog_falloff == 2.0 and WORLD.fog_opacity == 1.0
    assert WORLD.fog_min_distance == 0.0 and WORLD.fog_max_distance == 0.0
    assert WORLD.height_offset_px == 62  # canvas height = innerHeight - 62


def test_light_rig_exact():
    assert WORLD.dir_light_blue_color == (0.0, 0.0, 1.0)
    assert WORLD.dir_light_blue_intensity == 3.0
    assert WORLD.dir_light_blue_position == (0.0, 1500.0, 1000.0)
    assert WORLD.dir_light_deep_blue_color_hex == 8840          # decimal from bundle
    assert WORLD.dir_light_deep_blue_intensity == 3.0
    assert WORLD.dir_light_deep_blue_position == (-1.0, -1.0, -1.0)
    assert WORLD.ambient_color_hex == 5592405                    # decimal from bundle
    p = WORLD.point_grey
    assert (p["color"], p["intensity"], p["distance"], p["decay"], p["position"]) == (
        (0.5, 0.5, 0.5), 550.0, 400.0, 0.9, (0.0, 200.0, 200.0))
    assert WORLD.shadow_map_size == (2048, 2048)  # configured but never actually rendered


def test_ground_values():
    assert WORLD.ground_scale == (1e5, 2.0, 1e5)
    assert WORLD.ground_color_hex == 12369084                    # decimal from bundle
    assert (WORLD.ground_roughness, WORLD.ground_metalness) == (0.4, 0.1)
    assert WORLD.grid_repeat == (2048, 8192)


def test_filler_clusters_not_clamped():
    # Colors like (1,2,0) and (2,0,0) exceed 1.0 and are NOT clamped in the web app.
    c = WORLD.filler_clusters
    assert len(c) == 3 and WORLD.filler_count_per_cluster == 500
    assert c[0]["colors"] == (0.73, 0.73, 0.73)
    assert c[1]["gridPoint"] == 1.9 and c[1]["colors"] == (1.0, 2.0, 0.0)
    assert c[2]["gridPoint"] == 3.8 and c[2]["colors"] == (2.0, 0.0, 0.0)


def test_sao_params():
    assert WORLD.sao == {
        "saoIntensity": 0.009, "saoBias": -0.122, "saoScale": 3.78,
        "saoBlurRadius": 8, "saoKernelRadius": 12.87,
    }
    assert WORLD.shadow_toggle_target_pass == 1


def test_topic_geometry_values():
    assert TOPIC.default_position == (0.0, 70.0, 0.0)
    assert TOPIC.default_scale == (50.0, 100.0, 50.0)
    assert TOPIC.box_y_offset == -20.0
    assert TOPIC.light_offset == (0.0, 130.0, -50.0)
    assert (TOPIC.light_intensity, TOPIC.light_distance, TOPIC.light_decay) == (10.0, 200.0, 0.0)
    assert TOPIC.text_scale == 0.1
    assert math.isclose(TOPIC.text_rotation_y_rad, math.pi)
    assert (TOPIC.curve_segments, TOPIC.bevel_thickness, TOPIC.bevel_size) == (12, 2.0, 5.0)
    assert TOPIC.bevel_enabled is True


def test_link_values():
    assert TOPIC.link_segments == 20
    assert TOPIC.link_mid_raise == 10.0
    assert TOPIC.link_color == (1.0, 1.0, 0.0)
    assert TOPIC.arrow_scale == (5.0, 5.0, 5.0)
    assert math.isclose(TOPIC.arrow_geom_rotate_x_rad, math.pi / 2)
    assert TOPIC.selection_box_color_hex == 0xFFFF00
    assert TOPIC.axis_marker_size == 80.0
    assert TOPIC.animated_shader_u_time_step == 0.01


def test_radial_widget_values():
    assert TOPIC.splash_radius == 50.0 and TOPIC.splash_segments == 25
    assert TOPIC.splash_opacity == 0.95
    assert TOPIC.button_arc_center == (0.0, 9.0, 0.0)
    assert TOPIC.button_arc_radius == 30.0
    assert math.isclose(TOPIC.button_arc_step_rad, math.pi / 4)

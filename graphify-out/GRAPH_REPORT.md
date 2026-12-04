# Graph Report - mindMapPython  (2026-12-05)

## Corpus Check
- 70 files · ~154,047 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .glb 4, (none) 2)

## Summary
- 807 nodes · 1678 edges · 41 communities (29 shown, 12 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 162 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `96134b63`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- Viewport
- math
- json
- MainWindow
- ActionsMixin
- window.py
- test_color_popup.py
- TransformAdapter
- Keymap
- main.py
- pytest
- Tween
- OrbitCamera
- spec_constants.py
- numpy
- app_state_at_capture
- Gizmo
- test_sceneops_sao.py
- test_pipeline.py
- test_gl_context_discipline.py
- viewport_actions.py
- pathlib
- repro_shadow_sao.py
- sceneops.py
- PoseHistory
- AddTopicDialog
- viewport_paint.py
- mindmapapp
- viewport.py
- check_sao_mask.py
- trs
- viewport_postfx.py
- compare_ssim.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 46 edges
2. `Viewport` - 30 edges
3. `ActionsMixin` - 30 edges
4. `OrbitCamera` - 25 edges
5. `Gizmo` - 22 edges
6. `build_text_mesh()` - 22 edges
7. `PaintMixin` - 20 edges
8. `AssetMixin` - 17 edges
9. `mb()` - 17 edges
10. `trs()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `step_load()` --indirect_call--> `vp()`  [INFERRED]
  scripts/repro_shadow_sao.py → tests/unit/test_fillers.py
- `test_point_light_uniform_uses_the_light_row()` --uses--> `PaintMixin`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/viewport_paint.py
- `test_color_apply_defers_gl_work_to_paint()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/window.py
- `test_main_window_apply_closes_popup_and_maps_colours()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/window.py
- `test_saved_scene_keeps_the_applied_overrides()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/window.py

## Import Cycles
- None detected.

## Communities (41 total, 12 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.07
Nodes (18): _bevel_levels(), _bevel_vec(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring(), _ring_movements(), classify_rings() (+10 more)

### Community 2 - "Viewport"
Cohesion: 0.05
Nodes (21): Viewport, blur_offsets(), blur_weights(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles() (+13 more)

### Community 3 - "math"
Cohesion: 0.07
Nodes (23): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), make_gizmo(), ray_between(), test_bump_size_scales_and_clamps() (+15 more)

### Community 4 - "json"
Cohesion: 0.14
Nodes (19): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), rgb01_to_hex(), _ueuler() (+11 more)

### Community 5 - "MainWindow"
Cohesion: 0.06
Nodes (5): ColorPanel, TextPanel, MainWindow, as_rgb01(), test_color_panel_rows_are_independent()

### Community 7 - "window.py"
Cohesion: 0.19
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 8 - "test_color_popup.py"
Cohesion: 0.06
Nodes (21): PanelSlider, component_colors(), set_component_color(), _FakePanel, _PaintStub, _Prog, _run(), test_box_row_keeps_the_base_colour_in_sync() (+13 more)

### Community 9 - "TransformAdapter"
Cohesion: 0.13
Nodes (3): PickMixin, TransformAdapter, test_adapter_roundtrip()

### Community 10 - "Keymap"
Cohesion: 0.12
Nodes (7): Binding, Keymap, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open()

### Community 11 - "main.py"
Cohesion: 0.12
Nodes (11): check(), _data_root(), gui(), snap(), main(), default_layout(), normalize(), scan() (+3 more)

### Community 12 - "pytest"
Cohesion: 0.16
Nodes (12): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget(), corpus_files(), _load(), rotation_is_euler_underscored() (+4 more)

### Community 13 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 14 - "OrbitCamera"
Cohesion: 0.17
Nodes (11): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+3 more)

### Community 15 - "spec_constants.py"
Cohesion: 0.11
Nodes (6): main(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 16 - "numpy"
Cohesion: 0.20
Nodes (12): _band(), build_text_mesh(), test_bevel_direction(), test_dimensions_sane(), test_empty_message_yields_none(), test_glyph_upright(), test_mesh_generation_caps_oriented(), test_mesh_orientation_outward() (+4 more)

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "Gizmo"
Cohesion: 0.12
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 19 - "test_sceneops_sao.py"
Cohesion: 0.19
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 20 - "test_pipeline.py"
Cohesion: 0.05
Nodes (20): AssetMixin, aabb_visible(), bounds_from_parts(), frustum_planes(), AssetError, file_sha1(), _has_draco(), load_payload() (+12 more)

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.18
Nodes (8): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_runs_in_a_current_context(), test_filler_rebuild_defers_too(), test_no_context_no_gl_no_crash(), test_text_gc_waits_for_a_current_context()

### Community 22 - "viewport_actions.py"
Cohesion: 0.24
Nodes (4): boot_fillers(), boot_links(), boot_topics(), test_boot_fillers_structure()

### Community 24 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 25 - "sceneops.py"
Cohesion: 0.20
Nodes (5): fillers_from_json(), fillers_to_json(), resolve_place(), test_fillers_codec_roundtrip(), test_resolve_place_zero_swap_quirk()

### Community 26 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 28 - "viewport_paint.py"
Cohesion: 0.26
Nodes (3): look_at(), perspective(), test_pick_select_and_move_asset()

### Community 35 - "viewport.py"
Cohesion: 0.23
Nodes (4): arrow(), box_edges(), catmull(), cube_geometry()

### Community 36 - "check_sao_mask.py"
Cohesion: 0.36
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 37 - "trs"
Cohesion: 0.36
Nodes (6): trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 40 - "compare_ssim.py"
Cohesion: 0.47
Nodes (3): _gray(), main(), ssim()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 292 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `viewport.py`, `MainWindow`, `ActionsMixin`, `viewport_postfx.py`, `window.py`, `TransformAdapter`, `OrbitCamera`, `Gizmo`, `test_pipeline.py`, `viewport_actions.py`?**
  _High betweenness centrality (0.123) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `MainWindow` (e.g. with `Viewport` and `test_color_apply_defers_gl_work_to_paint()`) actually correct?**
  _`MainWindow` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07399577167019028 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `Viewport`, `json`, `window.py`, `test_color_popup.py`, `Keymap`, `main.py`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `test_empty_fillers_regenerate()`) actually correct?**
  _`Viewport` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `Viewport` be split into smaller, more focused modules?**
  _Cohesion score 0.053061224489795916 - nodes in this community are weakly interconnected._
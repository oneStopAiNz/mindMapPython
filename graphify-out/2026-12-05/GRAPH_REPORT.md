# Graph Report - mindMapPython  (2026-12-05)

## Corpus Check
- 73 files · ~161,753 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .glb 4, (none) 2)

## Summary
- 1015 nodes · 2133 edges · 47 communities (37 shown, 10 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 213 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d5043cd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- Gizmo
- PanelSlider
- scene_json.py
- MainWindow
- ActionsMixin
- window.py
- test_fillers.py
- viewport_paint.py
- Keymap
- AssetMixin
- test_pipeline.py
- Tween
- math
- viewport.py
- viewport_assets.py
- app_state_at_capture
- OrbitCamera
- Viewport
- test_color_popup.py
- test_gl_context_discipline.py
- SceneEntity
- widget.py
- test_asset_annotations.py
- sceneops.py
- PoseHistory
- viewport_assets.py
- TransformAdapter
- mindmapapp
- numpy
- test_pipeline.py
- ColorPanel
- viewport.py
- entities.py
- viewport_actions.py
- GpuCache
- test_glb_corpus.py
- _PaintStub
- rgb01_to_hex
- test_sceneops_sao.py
- trs

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 58 edges
2. `Viewport` - 36 edges
3. `SceneEntity` - 35 edges
4. `AssetEntity` - 35 edges
5. `ActionsMixin` - 32 edges
6. `PaintMixin` - 26 edges
7. `TopicEntity` - 25 edges
8. `OrbitCamera` - 25 edges
9. `Gizmo` - 22 edges
10. `build_text_mesh()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_asset_annotations_survive_save_load()` --uses--> `Viewport`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/app/viewport.py
- `test_text_entities_include_ready_labelled_asset()` --uses--> `Viewport`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/app/viewport.py
- `vp()` --uses--> `Viewport`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/app/viewport.py
- `test_add_asset_paths_preserves_moved_asset()` --uses--> `Viewport`  [INFERRED]
  tests/assets/test_pipeline.py → src/mindmap/app/viewport.py

## Import Cycles
- None detected.

## Communities (47 total, 10 thin omitted)

### Community 0 - "PaintMixin"
Cohesion: 0.10
Nodes (3): PaintMixin, PostFxMixin, mb()

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "Gizmo"
Cohesion: 0.13
Nodes (3): Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter()

### Community 3 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 4 - "scene_json.py"
Cohesion: 0.15
Nodes (16): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), _ueuler(), _uv3() (+8 more)

### Community 5 - "MainWindow"
Cohesion: 0.06
Nodes (4): AddTopicDialog, AssetImportDialog, QHBoxLayout_row(), MainWindow

### Community 7 - "window.py"
Cohesion: 0.05
Nodes (33): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load(), _gray() (+25 more)

### Community 8 - "test_fillers.py"
Cohesion: 0.15
Nodes (7): _select_filler(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_slabs_hit_and_miss(), test_slabs_parallel_outside(), vp()

### Community 9 - "viewport_paint.py"
Cohesion: 0.19
Nodes (4): main(), look_at(), perspective(), test_pick_select_and_move_asset()

### Community 10 - "Keymap"
Cohesion: 0.13
Nodes (7): Binding, Keymap, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open()

### Community 12 - "test_pipeline.py"
Cohesion: 0.14
Nodes (9): FakeGpu, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction(), test_quarantine_paths() (+1 more)

### Community 13 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 14 - "math"
Cohesion: 0.14
Nodes (5): rotmat(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values()

### Community 15 - "viewport.py"
Cohesion: 0.13
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 16 - "viewport_assets.py"
Cohesion: 0.19
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.16
Nodes (11): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+3 more)

### Community 19 - "Viewport"
Cohesion: 0.12
Nodes (8): Viewport, test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 20 - "test_color_popup.py"
Cohesion: 0.22
Nodes (12): component_colors(), set_component_color(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours(), test_point_light_uniform_uses_the_light_row(), test_rgb_forms_all_land_on_the_same_component() (+4 more)

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 23 - "widget.py"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.05
Nodes (25): AssetEntity, TopicEntity, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_c_shortcut_edits_asset_colours() (+17 more)

### Community 25 - "sceneops.py"
Cohesion: 0.20
Nodes (5): fillers_from_json(), fillers_to_json(), resolve_place(), test_fillers_codec_roundtrip(), test_resolve_place_zero_swap_quirk()

### Community 26 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 27 - "viewport_assets.py"
Cohesion: 0.22
Nodes (5): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload()

### Community 28 - "TransformAdapter"
Cohesion: 0.13
Nodes (3): PickMixin, TransformAdapter, test_adapter_roundtrip()

### Community 35 - "numpy"
Cohesion: 0.41
Nodes (10): make_gizmo(), ray_between(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_local_space_basis_rotates_with_object(), test_pick_x_axis(), test_rotate_circle_delta_magnitude(), test_scale_axis_grows_only_that_axis() (+2 more)

### Community 36 - "test_pipeline.py"
Cohesion: 0.10
Nodes (15): check(), _data_root(), gui(), snap(), main(), _annotation(), default_layout(), normalize() (+7 more)

### Community 37 - "ColorPanel"
Cohesion: 0.23
Nodes (3): ColorPanel, as_rgb01(), test_color_panel_rows_are_independent()

### Community 38 - "viewport.py"
Cohesion: 0.14
Nodes (8): arrow(), box_edges(), catmull(), cube_geometry(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 39 - "entities.py"
Cohesion: 0.07
Nodes (22): TextPanel, TextPopupMixin, _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs() (+14 more)

### Community 40 - "viewport_actions.py"
Cohesion: 0.24
Nodes (4): boot_fillers(), boot_links(), boot_topics(), test_boot_fillers_structure()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 44 - "rgb01_to_hex"
Cohesion: 0.40
Nodes (4): rgb01_to_hex(), deep_close(), test_hex_roundtrip(), test_saved_scene_keeps_the_applied_overrides()

### Community 46 - "test_sceneops_sao.py"
Cohesion: 0.21
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 47 - "trs"
Cohesion: 0.36
Nodes (6): trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 363 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `Gizmo`, `test_pipeline.py`, `MainWindow`, `viewport.py`, `ActionsMixin`, `viewport_actions.py`, `window.py`, `test_fillers.py`, `AssetMixin`, `test_pipeline.py`, `OrbitCamera`, `test_asset_annotations.py`, `TransformAdapter`?**
  _High betweenness centrality (0.136) - this node is a cross-community bridge._
- **Are the 14 inferred relationships involving `MainWindow` (e.g. with `AddTopicDialog` and `AssetImportDialog`) actually correct?**
  _`MainWindow` has 14 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.09659090909090909 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `PanelSlider`, `test_pipeline.py`, `ColorPanel`, `entities.py`, `window.py`, `Keymap`, `rgb01_to_hex`, `Viewport`, `test_color_popup.py`, `test_asset_annotations.py`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Are the 18 inferred relationships involving `Viewport` (e.g. with `TopicEntity` and `MainWindow`) actually correct?**
  _`Viewport` has 18 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
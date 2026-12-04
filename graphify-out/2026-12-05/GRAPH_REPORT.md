# Graph Report - mindMapPython  (2026-12-05)

## Corpus Check
- 73 files · ~161,552 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .glb 4, (none) 2)

## Summary
- 1007 nodes · 2115 edges · 56 communities (35 shown, 21 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 207 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f1a7d373`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- TextPopupMixin
- PanelSlider
- scene_json.py
- MainWindow
- ActionsMixin
- window.py
- test_color_popup.py
- TransformAdapter
- Keymap
- AssetMixin
- test_asset_annotations.py
- Tween
- entities.py
- entities.py
- viewport_assets.py
- app_state_at_capture
- OrbitCamera
- test_sceneops_sao.py
- as_rgb01
- test_gl_context_discipline.py
- SceneEntity
- math
- AssetEntity
- sceneops.py
- PoseHistory
- .text_transform
- test_asset_interactivity.py
- mindmapapp
- viewport_postfx.py
- main.py
- write_text_size
- viewport.py
- TextPanel
- TransformAdapter
- Viewport
- test_glb_corpus.py
- Gizmo
- TopicEntity
- GpuCache
- test_sceneops_sao.py
- trs
- load_payload
- viewport_actions.py
- test_corpus_schema.py
- test_pipeline.py
- _PaintStub
- rgb01_to_hex
- ray_segment_dist

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 53 edges
2. `SceneEntity` - 35 edges
3. `AssetEntity` - 34 edges
4. `Viewport` - 33 edges
5. `ActionsMixin` - 30 edges
6. `PaintMixin` - 25 edges
7. `OrbitCamera` - 25 edges
8. `TopicEntity` - 24 edges
9. `Gizmo` - 22 edges
10. `build_text_mesh()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_normalize_scale_forms()` --calls--> `normalize()`  [INFERRED]
  tests/assets/test_pipeline.py → src/mindmap/assets/manifest.py
- `test_c_shortcut_edits_asset_colours()` --uses--> `MainWindow`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/app/window.py
- `test_l_shortcut_toggles_asset_light()` --uses--> `MainWindow`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/app/window.py

## Import Cycles
- None detected.

## Communities (56 total, 21 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 3 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 4 - "scene_json.py"
Cohesion: 0.16
Nodes (16): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), _ueuler(), _uv3() (+8 more)

### Community 5 - "MainWindow"
Cohesion: 0.06
Nodes (5): AddTopicDialog, AssetImportDialog, ColorPanel, QHBoxLayout_row(), MainWindow

### Community 7 - "window.py"
Cohesion: 0.05
Nodes (26): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load(), _gray() (+18 more)

### Community 8 - "test_color_popup.py"
Cohesion: 0.20
Nodes (13): component_colors(), set_component_color(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours(), test_point_light_uniform_uses_the_light_row() (+5 more)

### Community 10 - "Keymap"
Cohesion: 0.13
Nodes (7): Binding, Keymap, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open()

### Community 12 - "test_asset_annotations.py"
Cohesion: 0.12
Nodes (12): normalize(), test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_scene_entity_of_reuses_typed_instance() (+4 more)

### Community 13 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 14 - "entities.py"
Cohesion: 0.16
Nodes (18): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+10 more)

### Community 15 - "entities.py"
Cohesion: 0.15
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 16 - "viewport_assets.py"
Cohesion: 0.21
Nodes (6): aabb_visible(), bounds_from_parts(), frustum_planes(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_straddling_counts_visible()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.15
Nodes (11): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+3 more)

### Community 19 - "test_sceneops_sao.py"
Cohesion: 0.22
Nodes (4): blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.18
Nodes (8): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_runs_in_a_current_context(), test_filler_rebuild_defers_too(), test_no_context_no_gl_no_crash(), test_text_gc_waits_for_a_current_context()

### Community 23 - "math"
Cohesion: 0.06
Nodes (30): rotmat(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), _select_filler(), test_delete_filler_removes_cube() (+22 more)

### Community 24 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 25 - "sceneops.py"
Cohesion: 0.20
Nodes (5): fillers_from_json(), fillers_to_json(), resolve_place(), test_fillers_codec_roundtrip(), test_resolve_place_zero_swap_quirk()

### Community 26 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 28 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 36 - "main.py"
Cohesion: 0.12
Nodes (11): check(), _data_root(), gui(), snap(), main(), _annotation(), default_layout(), scan() (+3 more)

### Community 38 - "viewport.py"
Cohesion: 0.22
Nodes (4): arrow(), box_edges(), catmull(), cube_geometry()

### Community 40 - "TransformAdapter"
Cohesion: 0.13
Nodes (9): TransformAdapter, test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_t_popup_apply_bakes_absolute_and_adds_up(), test_t_shortcut_edits_asset_text(), test_adapter_roundtrip(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless() (+1 more)

### Community 41 - "Viewport"
Cohesion: 0.15
Nodes (6): Viewport, test_text_entities_include_ready_labelled_asset(), vp(), test_add_asset_paths_preserves_moved_asset(), test_readd_of_loaded_asset_becomes_ready(), vp()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 44 - "TopicEntity"
Cohesion: 0.16
Nodes (5): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 45 - "GpuCache"
Cohesion: 0.17
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 46 - "test_sceneops_sao.py"
Cohesion: 0.21
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 47 - "trs"
Cohesion: 0.20
Nodes (10): main(), look_at(), perspective(), trs(), home_mvp(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range() (+2 more)

### Community 48 - "load_payload"
Cohesion: 0.27
Nodes (5): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload()

### Community 49 - "viewport_actions.py"
Cohesion: 0.24
Nodes (4): boot_fillers(), boot_links(), boot_topics(), test_boot_fillers_structure()

### Community 50 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 52 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 53 - "rgb01_to_hex"
Cohesion: 0.40
Nodes (4): rgb01_to_hex(), deep_close(), test_hex_roundtrip(), test_saved_scene_keeps_the_applied_overrides()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 358 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `TextPopupMixin`, `PanelSlider`, `main.py`, `window.py`, `TransformAdapter`, `test_color_popup.py`, `Keymap`, `test_asset_annotations.py`, `as_rgb01`, `rgb01_to_hex`?**
  _High betweenness centrality (0.117) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `MainWindow` (e.g. with `test_c_shortcut_edits_asset_colours()` and `test_l_shortcut_toggles_asset_light()`) actually correct?**
  _`MainWindow` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.13230769230769232 - nodes in this community are weakly interconnected._
- **Why does `SceneEntity` connect `SceneEntity` to `write_text_size`, `TopicEntity`, `entities.py`, `AssetEntity`, `.text_transform`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 13 inferred relationships involving `AssetEntity` (e.g. with `AssetMixin` and `PaintMixin`) actually correct?**
  _`AssetEntity` has 13 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
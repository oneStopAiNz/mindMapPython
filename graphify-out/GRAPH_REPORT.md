# Graph Report - mindMapPython  (2026-12-05)

## Corpus Check
- 75 files · ~164,577 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .glb 4, (none) 2)

## Summary
- 1083 nodes · 2257 edges · 69 communities (42 shown, 27 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 218 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d5043cd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- OrbitCamera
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
- test_undo_history.py
- viewport.py
- viewport_assets.py
- app_state_at_capture
- entities.py
- Viewport
- test_color_popup.py
- test_gl_context_discipline.py
- SceneEntity
- math
- test_asset_annotations.py
- test_fillers_codec_roundtrip
- PoseHistory
- viewport_assets.py
- TransformAdapter
- mindmapapp
- AssetEntity
- test_pipeline.py
- ColorPanel
- viewport.py
- TextPanel
- viewport_actions.py
- GpuCache
- test_glb_corpus.py
- _PaintStub
- scene_json.py
- TopicEntity
- test_sceneops_sao.py
- trs
- repro_shadow_sao.py
- TextPopupMixin
- .text_transform
- pathlib
- AddTopicDialog
- check_sao_mask.py
- text_popup.py
- Viewport
- record_edit
- test_corpus_schema.py
- viewport_postfx.py
- sao.py
- test_asset_box_colour_tints_parts_by_brightness
- resolve_place
- test_lighted_asset_feeds_the_shared_light_pool
- write_text_offset

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 66 edges
2. `Viewport` - 39 edges
3. `SceneEntity` - 35 edges
4. `AssetEntity` - 33 edges
5. `ActionsMixin` - 30 edges
6. `PaintMixin` - 26 edges
7. `OrbitCamera` - 25 edges
8. `TopicEntity` - 24 edges
9. `Gizmo` - 22 edges
10. `build_text_mesh()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_menu_actions_track_stack_state()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_text_popup_commit_is_one_undo_step_esc_records_nothing()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_undo_blocked_while_popup_open()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py

## Import Cycles
- None detected.

## Communities (69 total, 27 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "OrbitCamera"
Cohesion: 0.07
Nodes (14): OrbitCamera, Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position() (+6 more)

### Community 3 - "PanelSlider"
Cohesion: 0.11
Nodes (8): PanelSlider, _FakePanel, _run(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 4 - "scene_json.py"
Cohesion: 0.23
Nodes (11): decode_scene(), hex_to_rgb01(), corpus_files(), deep_close(), test_assets_key_additive_only(), test_decode_encode_roundtrip(), test_dump_json_is_web_loadable_shape(), test_hex_roundtrip() (+3 more)

### Community 7 - "window.py"
Cohesion: 0.16
Nodes (6): report(), step(), _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 8 - "test_fillers.py"
Cohesion: 0.15
Nodes (7): _select_filler(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_slabs_hit_and_miss(), test_slabs_parallel_outside(), vp()

### Community 9 - "viewport_paint.py"
Cohesion: 0.23
Nodes (4): rotmat(), look_at(), perspective(), test_pick_select_and_move_asset()

### Community 10 - "Keymap"
Cohesion: 0.12
Nodes (7): Binding, Keymap, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open()

### Community 12 - "test_pipeline.py"
Cohesion: 0.17
Nodes (6): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_normalize_scale_forms(), test_quarantine_paths(), test_readd_of_loaded_asset_becomes_ready()

### Community 13 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.07
Nodes (12): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step(), test_menu_actions_track_stack_state(), test_text_popup_apply_rebases_undo_steps() (+4 more)

### Community 15 - "viewport.py"
Cohesion: 0.11
Nodes (6): main(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 16 - "viewport_assets.py"
Cohesion: 0.24
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "entities.py"
Cohesion: 0.24
Nodes (14): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+6 more)

### Community 19 - "Viewport"
Cohesion: 0.17
Nodes (6): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads()

### Community 20 - "test_color_popup.py"
Cohesion: 0.20
Nodes (12): as_rgb01(), component_colors(), set_component_color(), test_box_row_keeps_the_base_colour_in_sync(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours(), test_point_light_uniform_uses_the_light_row(), test_rgb_forms_all_land_on_the_same_component() (+4 more)

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 23 - "math"
Cohesion: 0.07
Nodes (23): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), make_gizmo(), ray_between(), test_bump_size_scales_and_clamps() (+15 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.12
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_compose_fold_delta_onto_absolute(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too() (+7 more)

### Community 25 - "test_fillers_codec_roundtrip"
Cohesion: 0.40
Nodes (3): fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip()

### Community 26 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 27 - "viewport_assets.py"
Cohesion: 0.24
Nodes (5): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload()

### Community 28 - "TransformAdapter"
Cohesion: 0.07
Nodes (7): _dig(), _fp(), HistoryMixin, wrapper(), PickMixin, TransformAdapter, test_adapter_roundtrip()

### Community 35 - "AssetEntity"
Cohesion: 0.21
Nodes (4): AssetEntity, test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 36 - "test_pipeline.py"
Cohesion: 0.08
Nodes (14): check(), _data_root(), gui(), snap(), main(), _annotation(), default_layout(), normalize() (+6 more)

### Community 38 - "viewport.py"
Cohesion: 0.23
Nodes (4): arrow(), box_edges(), catmull(), cube_geometry()

### Community 40 - "viewport_actions.py"
Cohesion: 0.24
Nodes (4): boot_fillers(), boot_links(), boot_topics(), test_boot_fillers_structure()

### Community 41 - "GpuCache"
Cohesion: 0.17
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 44 - "scene_json.py"
Cohesion: 0.20
Nodes (9): dump_scene(), encode_scene(), _euler(), link_helper(), rgb01_to_hex(), _ueuler(), _uv3(), _v() (+1 more)

### Community 45 - "TopicEntity"
Cohesion: 0.15
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain(), test_delete_topic_undo_restores_links_and_selection()

### Community 46 - "test_sceneops_sao.py"
Cohesion: 0.17
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 47 - "trs"
Cohesion: 0.36
Nodes (6): trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 48 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 51 - "pathlib"
Cohesion: 0.23
Nodes (3): _gray(), main(), ssim()

### Community 52 - "AddTopicDialog"
Cohesion: 0.21
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 53 - "check_sao_mask.py"
Cohesion: 0.36
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 54 - "text_popup.py"
Cohesion: 0.18
Nodes (3): read_text_size(), write_text_rotation(), write_text_size()

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 61 - "sao.py"
Cohesion: 0.25
Nodes (4): blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 388 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `OrbitCamera`, `test_pipeline.py`, `MainWindow`, `viewport.py`, `ActionsMixin`, `viewport_actions.py`, `window.py`, `test_fillers.py`, `AssetMixin`, `test_pipeline.py`, `viewport_postfx.py`, `test_undo_history.py`, `Viewport`, `test_asset_annotations.py`, `TransformAdapter`?**
  _High betweenness centrality (0.133) - this node is a cross-community bridge._
- **Are the 16 inferred relationships involving `MainWindow` (e.g. with `Viewport` and `test_c_shortcut_edits_asset_colours()`) actually correct?**
  _`MainWindow` has 16 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `PanelSlider`, `test_pipeline.py`, `._rebase_edit`, `window.py`, `Keymap`, `scene_json.py`, `test_undo_history.py`, `TextPopupMixin`, `test_color_popup.py`, `.on_color_apply`, `Viewport`, `test_asset_annotations.py`, `.act_color`, `._prompt_asset_import`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `test_asset_annotations_survive_save_load()`) actually correct?**
  _`Viewport` has 20 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
# Graph Report - mindMapPython  (2026-12-06)

## Corpus Check
- 87 files · ~393,791 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .glb 4, (none) 2, .csv 1)

## Summary
- 1370 nodes · 2817 edges · 85 communities (48 shown, 37 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 303 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fc685c2d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- OrbitCamera
- .text_transform
- scene_json.py
- MainWindow
- ActionsMixin
- window.py
- test_fillers.py
- viewport.py
- SceneNavHistory
- HistoryMixin
- test_pipeline.py
- test_sceneops_sao.py
- test_undo_history.py
- viewport.py
- viewport_assets.py
- app_state_at_capture
- run
- load_payload
- test_color_popup.py
- test_gl_context_discipline.py
- SceneEntity
- widget.py
- test_asset_annotations.py
- OutlinePanel
- PoseHistory
- as_rgb01
- AssetMixin
- mindmapapp
- AssetEntity
- main.py
- test_outliner.py
- subscene.py
- TextPanel
- ._rebuild
- GpuCache
- test_glb_corpus.py
- test_subscene.py
- ProgressOverlay
- TopicEntity
- viewport_actions.py
- SceneLoadFlow
- repro_shadow_sao.py
- trs
- ColorPanel
- TransformAdapter
- AddTopicDialog
- SceneOpenMixin
- entities.py
- Viewport
- TextPopupMixin
- test_corpus_schema.py
- pathlib
- PostFxMixin
- numpy
- scene_json.py
- ._prompt_asset_import
- test_asset_interactivity.py
- manifest.py
- check_sao_mask.py
- menubar.py
- PickMixin
- record_edit
- history.py
- Keymap
- OutlinerDock
- read_text_rotation
- test_monkeypaw_scene_outlines_by_assigned_text
- _OutlineTree
- _FakeViewport
- test_asset_box_colour_tints_parts_by_brightness
- Viewport
- test_lighted_asset_feeds_the_shared_light_pool
- _rows

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 74 edges
2. `Viewport` - 46 edges
3. `SceneEntity` - 35 edges
4. `AssetEntity` - 35 edges
5. `ActionsMixin` - 32 edges
6. `OutlinePanel` - 27 edges
7. `TopicEntity` - 27 edges
8. `PaintMixin` - 26 edges
9. `OrbitCamera` - 25 edges
10. `Gizmo` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_view_menu_toggle_tracks_the_dock()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_outliner.py → src/mindmap/app/window.py
- `test_menu_actions_track_stack_state()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_text_popup_commit_is_one_undo_step_esc_records_nothing()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_undo_blocked_while_popup_open()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py

## Import Cycles
- None detected.

## Communities (85 total, 37 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "OrbitCamera"
Cohesion: 0.07
Nodes (14): OrbitCamera, Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position() (+6 more)

### Community 4 - "scene_json.py"
Cohesion: 0.22
Nodes (12): decode_scene(), dump_scene(), _ueuler(), _uv3(), corpus_files(), test_assets_key_additive_only(), test_decode_encode_roundtrip(), test_dump_json_is_web_loadable_shape() (+4 more)

### Community 7 - "window.py"
Cohesion: 0.24
Nodes (3): report(), step(), SceneOpenMixin

### Community 8 - "test_fillers.py"
Cohesion: 0.14
Nodes (8): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_slabs_hit_and_miss(), test_slabs_parallel_outside(), vp()

### Community 9 - "viewport.py"
Cohesion: 0.17
Nodes (5): arrow(), box_edges(), catmull(), cube_geometry(), blur_weights()

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 12 - "test_pipeline.py"
Cohesion: 0.14
Nodes (9): FakeGpu, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction(), test_quarantine_paths() (+1 more)

### Community 13 - "test_sceneops_sao.py"
Cohesion: 0.18
Nodes (9): blur_offsets(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last() (+1 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.08
Nodes (11): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step(), test_menu_actions_track_stack_state(), test_text_popup_apply_rebases_undo_steps() (+3 more)

### Community 15 - "viewport.py"
Cohesion: 0.10
Nodes (6): main(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 16 - "viewport_assets.py"
Cohesion: 0.20
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 19 - "load_payload"
Cohesion: 0.12
Nodes (10): AssetError, file_sha1(), _has_draco(), load_payload(), test_asset_delete_and_duplicate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles() (+2 more)

### Community 20 - "test_color_popup.py"
Cohesion: 0.07
Nodes (22): PanelSlider, component_colors(), set_component_color(), _FakePanel, _PaintStub, _Prog, _run(), test_box_row_keeps_the_base_colour_in_sync() (+14 more)

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 23 - "widget.py"
Cohesion: 0.08
Nodes (13): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+5 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.12
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_compose_fold_delta_onto_absolute(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too() (+7 more)

### Community 25 - "OutlinePanel"
Cohesion: 0.15
Nodes (7): OutlinePanel, scene_signature(), test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 26 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 27 - "as_rgb01"
Cohesion: 0.33
Nodes (4): as_rgb01(), hex_to_rgb01(), deep_close(), test_hex_roundtrip()

### Community 35 - "AssetEntity"
Cohesion: 0.21
Nodes (4): AssetEntity, test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 36 - "main.py"
Cohesion: 0.16
Nodes (9): check(), _data_root(), gui(), snap(), main(), default_layout(), scan(), test_default_layout_deterministic_grid() (+1 more)

### Community 37 - "test_outliner.py"
Cohesion: 0.20
Nodes (12): _asset(), _key(), _qt(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_view_menu_toggle_tracks_the_dock(), _topic() (+4 more)

### Community 38 - "subscene.py"
Cohesion: 0.10
Nodes (10): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_basic_subscene_state_is_minimal_and_loadable(), test_resolve_subscene_link() (+2 more)

### Community 40 - "._rebuild"
Cohesion: 0.24
Nodes (6): _count(), display_name(), _dot_icon(), one_line(), add_topic(), test_assigned_text_wins_otherwise_type_and_number()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "test_subscene.py"
Cohesion: 0.24
Nodes (8): _FakeWindow, test_asset_selection_stores_link_on_node(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow(), test_missing_linked_file_is_reseeded(), test_no_selection_or_filler_is_refused(), test_open_existing_subscene_skips_popup()

### Community 45 - "TopicEntity"
Cohesion: 0.15
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain(), test_delete_topic_undo_restores_links_and_selection()

### Community 46 - "viewport_actions.py"
Cohesion: 0.13
Nodes (8): boot_fillers(), boot_links(), boot_topics(), fillers_from_json(), fillers_to_json(), ground_plane_hit(), test_fillers_codec_roundtrip(), test_ground_hit_basic()

### Community 48 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 49 - "trs"
Cohesion: 0.36
Nodes (6): trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 54 - "entities.py"
Cohesion: 0.20
Nodes (15): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+7 more)

### Community 56 - "Viewport"
Cohesion: 0.12
Nodes (10): test_boot_scene_default_unchanged(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback(), test_load_state_heals_empty_fillers(), test_main_window_boot_scene_flag() (+2 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "pathlib"
Cohesion: 0.23
Nodes (3): _gray(), main(), ssim()

### Community 61 - "numpy"
Cohesion: 0.41
Nodes (10): make_gizmo(), ray_between(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_local_space_basis_rotates_with_object(), test_pick_x_axis(), test_rotate_circle_delta_magnitude(), test_scale_axis_grows_only_that_axis() (+2 more)

### Community 62 - "scene_json.py"
Cohesion: 0.23
Nodes (6): encode_scene(), _euler(), link_helper(), rgb01_to_hex(), _v(), test_saved_scene_keeps_the_applied_overrides()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.23
Nodes (4): rotmat(), look_at(), perspective(), test_pick_select_and_move_asset()

### Community 65 - "manifest.py"
Cohesion: 0.21
Nodes (7): _annotation(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms(), test_asset_manifest_carries_subscene()

### Community 66 - "check_sao_mask.py"
Cohesion: 0.36
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 67 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 70 - "record_edit"
Cohesion: 0.17
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 73 - "Keymap"
Cohesion: 0.07
Nodes (17): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch() (+9 more)

### Community 75 - "read_text_rotation"
Cohesion: 0.25
Nodes (3): read_text_rotation(), _three(), write_text_rotation()

### Community 81 - "Viewport"
Cohesion: 0.18
Nodes (4): Viewport, test_empty_fillers_regenerate(), vpa(), test_boot_scene_skipped()

### Community 84 - "_rows"
Cohesion: 0.50
Nodes (4): _rows(), walk(), test_outliner_dock_spawns_floats_and_toggles(), test_tree_breaks_down_groups_and_names_every_row()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 491 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `OrbitCamera`, `ActionsMixin`, `window.py`, `test_fillers.py`, `viewport.py`, `HistoryMixin`, `test_pipeline.py`, `test_undo_history.py`, `load_payload`, `test_asset_annotations.py`, `AssetMixin`, `main.py`, `test_outliner.py`, `viewport_actions.py`, `ColorPanel`, `Viewport`, `PostFxMixin`, `PickMixin`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `MainWindow` (e.g. with `run()` and `test_c_shortcut_edits_asset_colours()`) actually correct?**
  _`MainWindow` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.13230769230769232 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `window.py`, `SceneNavHistory`, `test_undo_history.py`, `run`, `test_color_popup.py`, `test_asset_annotations.py`, `main.py`, `test_outliner.py`, `subscene.py`, `ColorPanel`, `AddTopicDialog`, `.on_color_apply`, `Viewport`, `TextPopupMixin`, `scene_json.py`, `._prompt_asset_import`, `menubar.py`, `._rebase_edit`, `Keymap`, `_rows`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `Viewport` (e.g. with `test_asset_annotations_survive_save_load()` and `test_text_entities_include_ready_labelled_asset()`) actually correct?**
  _`Viewport` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
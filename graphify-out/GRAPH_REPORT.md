# Graph Report - mindMapPython  (2026-12-09)

## Corpus Check
- 90 files · ~401,189 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 7 file(s) not represented in the graph (top: .glb 4, (none) 2, .csv 1)

## Summary
- 1506 nodes · 3086 edges · 81 communities (52 shown, 29 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 318 edges (avg confidence: 0.89)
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
- test_selection_outline.py
- test_pipeline.py
- test_sceneops_sao.py
- test_undo_history.py
- test_pipeline.py
- repro_shadow_sao.py
- app_state_at_capture
- run
- load_payload
- PanelSlider
- test_gl_context_discipline.py
- SceneEntity
- widget.py
- test_asset_annotations.py
- OutlinePanel
- .fly_to
- test_link_arrows.py
- AssetMixin
- mindmapapp
- AssetEntity
- normalize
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
- Viewport
- trs
- ColorPanel
- TransformAdapter
- AddTopicDialog
- check_sao_mask.py
- entities.py
- Viewport
- TextPopupMixin
- test_corpus_schema.py
- pathlib
- main.py
- numpy
- scene_json.py
- test_color_popup.py
- test_asset_interactivity.py
- HistoryMixin
- mb
- spec_constants.py
- write_text_offset
- PickMixin
- record_edit
- _PaintStub
- .open_scene
- Keymap
- OutlinerDock
- text_popup.py
- test_monkeypaw_scene_outlines_by_assigned_text
- _OutlineTree
- ._prompt_asset_import

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 75 edges
2. `Viewport` - 48 edges
3. `SceneEntity` - 35 edges
4. `ActionsMixin` - 35 edges
5. `AssetEntity` - 34 edges
6. `TopicEntity` - 29 edges
7. `OutlinePanel` - 27 edges
8. `OrbitCamera` - 25 edges
9. `PaintMixin` - 24 edges
10. `Gizmo` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_iter_load_state_matches_load_state()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/viewport.py
- `test_iter_load_state_stage_sequence()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/viewport.py
- `test_view_menu_toggle_tracks_the_dock()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_outliner.py → src/mindmap/app/window.py

## Import Cycles
- None detected.

## Communities (81 total, 29 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "OrbitCamera"
Cohesion: 0.07
Nodes (14): OrbitCamera, Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position() (+6 more)

### Community 4 - "scene_json.py"
Cohesion: 0.17
Nodes (14): decode_scene(), dump_scene(), encode_scene(), corpus_files(), test_assets_key_additive_only(), test_decode_encode_roundtrip(), test_dump_json_is_web_loadable_shape(), test_inverted_light_semantics_preserved() (+6 more)

### Community 7 - "window.py"
Cohesion: 0.14
Nodes (7): report(), step(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 8 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 9 - "viewport.py"
Cohesion: 0.10
Nodes (11): rotmat(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control() (+3 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "test_pipeline.py"
Cohesion: 0.18
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 13 - "test_sceneops_sao.py"
Cohesion: 0.24
Nodes (7): tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (13): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step(), test_menu_actions_track_stack_state() (+5 more)

### Community 15 - "test_pipeline.py"
Cohesion: 0.16
Nodes (8): default_layout(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_default_layout_deterministic_grid(), test_quarantine_paths(), test_readd_of_loaded_asset_becomes_ready(), test_set_assets_and_pump_headless()

### Community 16 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 19 - "load_payload"
Cohesion: 0.24
Nodes (5): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload()

### Community 20 - "PanelSlider"
Cohesion: 0.14
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 23 - "widget.py"
Cohesion: 0.08
Nodes (13): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+5 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.10
Nodes (16): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_compose_fold_delta_onto_absolute(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+8 more)

### Community 25 - "OutlinePanel"
Cohesion: 0.15
Nodes (7): OutlinePanel, scene_signature(), test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 26 - ".fly_to"
Cohesion: 0.23
Nodes (3): test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 27 - "test_link_arrows.py"
Cohesion: 0.11
Nodes (16): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+8 more)

### Community 35 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 36 - "normalize"
Cohesion: 0.21
Nodes (8): _annotation(), normalize(), scan(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms(), test_asset_manifest_carries_subscene()

### Community 37 - "test_outliner.py"
Cohesion: 0.22
Nodes (12): _asset(), _key(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_outliner_dock_spawns_floats_and_toggles() (+4 more)

### Community 38 - "subscene.py"
Cohesion: 0.10
Nodes (10): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_basic_subscene_state_is_minimal_and_loadable(), test_resolve_subscene_link() (+2 more)

### Community 40 - "._rebuild"
Cohesion: 0.24
Nodes (6): _count(), display_name(), _dot_icon(), one_line(), add_topic(), test_assigned_text_wins_otherwise_type_and_number()

### Community 41 - "GpuCache"
Cohesion: 0.17
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "test_subscene.py"
Cohesion: 0.14
Nodes (9): _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow(), test_missing_linked_file_is_reseeded(), test_no_selection_or_filler_is_refused() (+1 more)

### Community 45 - "TopicEntity"
Cohesion: 0.15
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain(), test_delete_topic_undo_restores_links_and_selection()

### Community 46 - "viewport_actions.py"
Cohesion: 0.10
Nodes (11): boot_fillers(), boot_links(), boot_topics(), fillers_from_json(), fillers_to_json(), ground_plane_hit(), PoseHistory, test_fillers_codec_roundtrip() (+3 more)

### Community 48 - "Viewport"
Cohesion: 0.18
Nodes (5): Viewport, vp(), _qt(), win_open(), vp()

### Community 49 - "trs"
Cohesion: 0.15
Nodes (10): main(), look_at(), perspective(), trs(), test_pick_select_and_move_asset(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range() (+2 more)

### Community 53 - "check_sao_mask.py"
Cohesion: 0.36
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 54 - "entities.py"
Cohesion: 0.24
Nodes (14): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+6 more)

### Community 56 - "Viewport"
Cohesion: 0.11
Nodes (11): test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback(), test_load_state_heals_empty_fillers() (+3 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.35
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "pathlib"
Cohesion: 0.11
Nodes (3): _gray(), main(), ssim()

### Community 60 - "main.py"
Cohesion: 0.24
Nodes (5): check(), _data_root(), gui(), snap(), main()

### Community 61 - "numpy"
Cohesion: 0.25
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 62 - "scene_json.py"
Cohesion: 0.13
Nodes (11): as_rgb01(), _euler(), hex_to_rgb01(), link_helper(), rgb01_to_hex(), _ueuler(), _uv3(), _v() (+3 more)

### Community 63 - "test_color_popup.py"
Cohesion: 0.20
Nodes (13): component_colors(), set_component_color(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours(), test_point_light_uniform_uses_the_light_row() (+5 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "HistoryMixin"
Cohesion: 0.13
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 66 - "mb"
Cohesion: 0.10
Nodes (3): OutlineMixin, PostFxMixin, mb()

### Community 67 - "spec_constants.py"
Cohesion: 0.15
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 70 - "record_edit"
Cohesion: 0.12
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 71 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 73 - "Keymap"
Cohesion: 0.07
Nodes (17): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch() (+9 more)

### Community 75 - "text_popup.py"
Cohesion: 0.18
Nodes (3): read_text_size(), write_text_rotation(), write_text_size()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 551 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **29 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `HistoryMixin`, `mb`, `OrbitCamera`, `test_asset_interactivity.py`, `PickMixin`, `ActionsMixin`, `window.py`, `MainWindow`, `viewport.py`, `test_fillers.py`, `test_selection_outline.py`, `viewport_actions.py`, `test_pipeline.py`, `test_undo_history.py`, `test_asset_annotations.py`, `Viewport`, `AssetMixin`?**
  _High betweenness centrality (0.120) - this node is a cross-community bridge._
- **Are the 21 inferred relationships involving `MainWindow` (e.g. with `run()` and `Viewport`) actually correct?**
  _`MainWindow` has 21 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.12666666666666668 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `window.py`, `SceneNavHistory`, `test_undo_history.py`, `run`, `PanelSlider`, `test_asset_annotations.py`, `test_outliner.py`, `subscene.py`, `Viewport`, `AddTopicDialog`, `.on_color_apply`, `Viewport`, `TextPopupMixin`, `main.py`, `scene_json.py`, `test_color_popup.py`, `Keymap`, `._prompt_asset_import`, `._rebase_edit`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `test_asset_annotations_survive_save_load()`) actually correct?**
  _`Viewport` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
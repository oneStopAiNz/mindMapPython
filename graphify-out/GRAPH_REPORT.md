# Graph Report - mindMapPython  (2026-12-10)

## Corpus Check
- 117 files · ~439,655 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: .glb 5, (none) 2, .csv 1)

## Summary
- 2007 nodes · 4211 edges · 103 communities (63 shown, 40 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 418 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d2d85ec1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- OrbitCamera
- ImageCanvas
- entities.py
- MainWindow
- ActionsMixin
- window.py
- test_fillers.py
- viewport.py
- SceneNavHistory
- test_selection_outline.py
- bake.py
- viewport_actions.py
- test_undo_history.py
- ProgressOverlay
- ColorPanel
- app_state_at_capture
- run
- subscene.py
- test_color_popup.py
- test_gl_context_discipline.py
- SceneEntity
- widget.py
- test_asset_annotations.py
- OutlinePanel
- PoseHistory
- test_link_arrows.py
- OutlineMixin
- GalleryWindow
- mindmapapp
- AssetEntity
- normalize
- test_outliner.py
- test_subscene.py
- TextPanel
- ._rebuild
- test_pipeline.py
- test_glb_corpus.py
- build.py
- Viewer
- TopicEntity
- viewport_actions.py
- collect.py
- repro_shadow_sao.py
- trs
- test_image_attach.py
- TextPopupMixin
- AddTopicDialog
- images.py
- Viewport
- check_sao_mask.py
- test_corpus_schema.py
- load_payload
- main.py
- numpy
- scene_json.py
- test_html_export.py
- test_asset_interactivity.py
- _OutlineTree
- test_image_store.py
- spec_constants.py
- ImageUIMixin
- PickMixin
- record_edit
- OrbitCamera
- PanelSlider
- Keymap
- OutlinerDock
- HistoryMixin
- test_monkeypaw_scene_outlines_by_assigned_text
- ColorPopupMixin
- sao.py
- ._prompt_asset_import
- GL
- htmlexport/__init__.py
- pathlib
- SceneModel
- pack.py
- BinView
- mm-math.js
- mm-pick.js
- TagChipList
- BinBuilder
- image_path
- menubar.py
- viewport_postfx.py
- history.py
- attach.py
- _Prog
- test_gizmo_drag_gesture_is_one_undo_step

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 72 edges
2. `Viewport` - 59 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 38 edges
6. `SceneEntity` - 35 edges
7. `TopicEntity` - 34 edges
8. `ActionsMixin` - 33 edges
9. `encode_scene()` - 28 edges
10. `OutlinePanel` - 27 edges

## Surprising Connections (you probably didn't know these)
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_delete_topic_undo_restores_links_and_selection()` --uses--> `TopicEntity`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/entities.py
- `test_view_menu_toggle_tracks_the_dock()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_outliner.py → src/mindmap/app/window.py
- `test_menu_actions_track_stack_state()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py

## Import Cycles
- None detected.

## Communities (103 total, 40 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "OrbitCamera"
Cohesion: 0.07
Nodes (14): OrbitCamera, Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position() (+6 more)

### Community 4 - "entities.py"
Cohesion: 0.18
Nodes (19): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+11 more)

### Community 8 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 9 - "viewport.py"
Cohesion: 0.15
Nodes (9): _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control() (+1 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.07
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "bake.py"
Cohesion: 0.18
Nodes (5): _as_list(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes()

### Community 13 - "viewport_actions.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.07
Nodes (13): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_menu_actions_track_stack_state() (+5 more)

### Community 15 - "ProgressOverlay"
Cohesion: 0.08
Nodes (3): ProgressOverlay, SceneLoadFlow, done()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 19 - "subscene.py"
Cohesion: 0.12
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 20 - "test_color_popup.py"
Cohesion: 0.21
Nodes (11): set_component_color(), _PaintStub, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently(), test_point_light_uniform_uses_the_light_row(), test_rgb_forms_all_land_on_the_same_component(), test_roundtrip_preserves_three_distinct_colours() (+3 more)

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 23 - "widget.py"
Cohesion: 0.08
Nodes (13): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+5 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.11
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_compose_fold_delta_onto_absolute(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+7 more)

### Community 25 - "OutlinePanel"
Cohesion: 0.15
Nodes (7): OutlinePanel, scene_signature(), test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 26 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 27 - "test_link_arrows.py"
Cohesion: 0.12
Nodes (18): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+10 more)

### Community 35 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 36 - "normalize"
Cohesion: 0.11
Nodes (17): _env_tune_runtime(), export_cli(), tune(), _annotation(), default_layout(), derive_uid(), normalize(), scan() (+9 more)

### Community 37 - "test_outliner.py"
Cohesion: 0.18
Nodes (14): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree() (+6 more)

### Community 38 - "test_subscene.py"
Cohesion: 0.12
Nodes (12): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_manifest_carries_subscene(), test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first() (+4 more)

### Community 40 - "._rebuild"
Cohesion: 0.24
Nodes (6): _count(), display_name(), _dot_icon(), one_line(), add_topic(), test_assigned_text_wins_otherwise_type_and_number()

### Community 41 - "test_pipeline.py"
Cohesion: 0.05
Nodes (19): AssetMixin, aabb_visible(), bounds_from_parts(), frustum_planes(), GpuCache, FakeGpu, home_mvp(), test_add_asset_paths_preserves_moved_asset() (+11 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "build.py"
Cohesion: 0.16
Nodes (10): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+2 more)

### Community 45 - "TopicEntity"
Cohesion: 0.16
Nodes (5): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 46 - "viewport_actions.py"
Cohesion: 0.15
Nodes (7): boot_fillers(), boot_links(), boot_topics(), fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip(), scene()

### Community 48 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 49 - "trs"
Cohesion: 0.13
Nodes (10): main(), look_at(), perspective(), trs(), test_pick_select_and_move_asset(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range() (+2 more)

### Community 50 - "test_image_attach.py"
Cohesion: 0.07
Nodes (32): TransformAdapter, test_adapter_roundtrip(), _isolated_image_dir(), _gallery(), _legacy_scene(), library(), _png(), _sidecar() (+24 more)

### Community 52 - "AddTopicDialog"
Cohesion: 0.19
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 54 - "images.py"
Cohesion: 0.12
Nodes (16): add_tag(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens() (+8 more)

### Community 56 - "Viewport"
Cohesion: 0.09
Nodes (14): Viewport, vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence() (+6 more)

### Community 57 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "load_payload"
Cohesion: 0.20
Nodes (5): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload()

### Community 60 - "main.py"
Cohesion: 0.15
Nodes (10): check(), _data_root(), gui(), _export_quit(), snap(), main(), stats_report(), test_boot_export_is_self_sustaining() (+2 more)

### Community 61 - "numpy"
Cohesion: 0.21
Nodes (15): rotmat(), make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+7 more)

### Community 62 - "scene_json.py"
Cohesion: 0.11
Nodes (22): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), _ueuler(), _uv3() (+14 more)

### Community 63 - "test_html_export.py"
Cohesion: 0.10
Nodes (16): runtime_from_document(), boot_document(), export_document_html(), export_scene_html(), _make_glb(), mini_root(), read_meta(), ref_off() (+8 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 66 - "test_image_store.py"
Cohesion: 0.12
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "spec_constants.py"
Cohesion: 0.13
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 70 - "record_edit"
Cohesion: 0.12
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 73 - "Keymap"
Cohesion: 0.07
Nodes (18): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_gizmo_guard() (+10 more)

### Community 74 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 77 - "ColorPopupMixin"
Cohesion: 0.16
Nodes (6): ColorPopupMixin, as_rgb01(), component_colors(), rgb01_to_hex(), test_main_window_apply_closes_popup_and_maps_colours(), test_saved_scene_keeps_the_applied_overrides()

### Community 78 - "sao.py"
Cohesion: 0.27
Nodes (3): style_dict(), blur_offsets(), blur_weights()

### Community 82 - "htmlexport/__init__.py"
Cohesion: 0.11
Nodes (8): ExportHtmlMixin, embed_images(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider()

### Community 83 - "pathlib"
Cohesion: 0.16
Nodes (5): _gray(), main(), ssim(), report(), step()

### Community 84 - "SceneModel"
Cohesion: 0.21
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 86 - "BinView"
Cohesion: 0.27
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 93 - "image_path"
Cohesion: 0.39
Nodes (4): delete_image(), image_path(), images_dir(), sidecar_path()

### Community 96 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 721 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **40 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `window.py`, `SceneNavHistory`, `test_undo_history.py`, `run`, `subscene.py`, `test_color_popup.py`, `test_asset_annotations.py`, `test_outliner.py`, `test_image_attach.py`, `TextPopupMixin`, `._slide`, `Viewport`, `main.py`, `ImageUIMixin`, `PanelSlider`, `Keymap`, `ColorPopupMixin`, `._prompt_asset_import`, `._rebase_edit`, `htmlexport/__init__.py`, `._open_edit`, `.__init__`, `menubar.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 22 inferred relationships involving `MainWindow` (e.g. with `run()` and `test_c_shortcut_edits_asset_colours()`) actually correct?**
  _`MainWindow` has 22 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.13230769230769232 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `textgeom.py`, `OrbitCamera`, `ActionsMixin`, `window.py`, `test_fillers.py`, `viewport.py`, `test_selection_outline.py`, `test_undo_history.py`, `test_asset_annotations.py`, `PoseHistory`, `test_link_arrows.py`, `OutlineMixin`, `normalize`, `test_pipeline.py`, `TopicEntity`, `viewport_actions.py`, `test_image_attach.py`, `test_asset_interactivity.py`, `PickMixin`, `Keymap`, `HistoryMixin`, `sao.py`, `.__init__`, `viewport_postfx.py`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `Viewport` (e.g. with `GpuCache` and `TopicEntity`) actually correct?**
  _`Viewport` has 39 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
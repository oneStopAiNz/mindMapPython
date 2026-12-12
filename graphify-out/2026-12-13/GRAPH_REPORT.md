# Graph Report - mindMapPython  (2026-12-12)

## Corpus Check
- 128 files · ~437,719 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .exe 1)

## Summary
- 2147 nodes · 4536 edges · 115 communities (74 shown, 41 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 435 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d207b0a8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_gl_context_discipline.py
- textgeom.py
- OrbitCamera
- test_subscene.py
- entities.py
- MainWindow
- ActionsMixin
- test_fillers.py
- scene
- SceneNavHistory
- test_selection_outline.py
- mb
- test_sceneops_sao.py
- test_undo_history.py
- window.py
- ColorPanel
- app_state_at_capture
- run
- subscene.py
- test_color_popup.py
- ImageCanvas
- SceneEntity
- widget.py
- test_asset_annotations.py
- OutlinePanel
- PoseHistory
- test_link_arrows.py
- make_icon.py
- GalleryWindow
- mindmapapp
- AssetEntity
- normalize
- test_outliner.py
- SceneLoadFlow
- TextPanel
- ._rebuild
- AssetMixin
- test_glb_corpus.py
- bake.py
- Viewer
- TopicEntity
- boot_fillers
- GpuCache
- test_splat_decode.py
- viewport.py
- test_image_attach.py
- TextPopupMixin
- viewport_paint.py
- json
- Viewport
- test_pipeline.py
- test_corpus_schema.py
- ProgressOverlay
- SplatMixin
- numpy
- json
- test_html_export.py
- test_asset_interactivity.py
- _OutlineTree
- test_image_store.py
- compose_text_rotation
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
- BinBuilder
- AddTopicDialog
- GL
- htmlexport/__init__.py
- repro_shadow_sao.py
- SceneModel
- export_html.py
- BinView
- mm-math.js
- scan_library
- mm-pick.js
- TagChipList
- bake.py
- test_splat_integration.py
- load_payload
- mb
- PostFxMixin
- pack.py
- export_cli
- check_sao_mask.py
- menubar.py
- test_splat_render.py
- test_lighted_asset_feeds_the_shared_light_pool
- ._prompt_asset_import
- boot_document
- gui
- main.py
- skipif
- test_monkeypaw_scene_outlines_by_assigned_text
- diag_filler_load.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 74 edges
2. `Viewport` - 55 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 37 edges
6. `SceneEntity` - 35 edges
7. `ActionsMixin` - 33 edges
8. `TopicEntity` - 32 edges
9. `trs()` - 29 edges
10. `encode_scene()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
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

## Communities (115 total, 41 thin omitted)

### Community 0 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "OrbitCamera"
Cohesion: 0.07
Nodes (14): OrbitCamera, Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position() (+6 more)

### Community 3 - "test_subscene.py"
Cohesion: 0.12
Nodes (12): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_manifest_carries_subscene(), test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first() (+4 more)

### Community 4 - "entities.py"
Cohesion: 0.21
Nodes (14): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset(), compose_text_size() (+6 more)

### Community 8 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 9 - "scene"
Cohesion: 0.09
Nodes (17): main(), main(), look_at(), perspective(), resort_needed(), sort_depths(), sort_order(), test_pick_select_and_move_asset() (+9 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (21): OutlineMixin, _v(), _click(), _Ctx, _Fbo, _node(), _Obj, _picks() (+13 more)

### Community 13 - "test_sceneops_sao.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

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
Cohesion: 0.11
Nodes (18): component_colors(), rgb01_to_hex(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent() (+10 more)

### Community 23 - "widget.py"
Cohesion: 0.08
Nodes (14): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+6 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.11
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_scene_entity_of_reuses_typed_instance() (+7 more)

### Community 25 - "OutlinePanel"
Cohesion: 0.15
Nodes (7): OutlinePanel, scene_signature(), test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 26 - "PoseHistory"
Cohesion: 0.27
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 27 - "test_link_arrows.py"
Cohesion: 0.12
Nodes (18): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+10 more)

### Community 28 - "make_icon.py"
Cohesion: 0.19
Nodes (8): _gray(), main(), ssim(), build(), _glow(), main(), _node(), _rounded_tile()

### Community 35 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 36 - "normalize"
Cohesion: 0.16
Nodes (10): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_scale_forms(), test_derive_uid_is_stable_and_distinct(), test_legacy_two_same_name_assets_get_distinct_uids() (+2 more)

### Community 37 - "test_outliner.py"
Cohesion: 0.24
Nodes (10): _asset(), _key(), _qt(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_view_menu_toggle_tracks_the_dock(), _topic() (+2 more)

### Community 40 - "._rebuild"
Cohesion: 0.24
Nodes (6): _count(), display_name(), _dot_icon(), one_line(), add_topic(), test_assigned_text_wins_otherwise_type_and_number()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "bake.py"
Cohesion: 0.12
Nodes (14): _as_list(), box_model(), entity_text(), _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), TextBaker, _asset_payloads() (+6 more)

### Community 45 - "TopicEntity"
Cohesion: 0.14
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula()

### Community 46 - "boot_fillers"
Cohesion: 0.27
Nodes (4): boot_fillers(), boot_links(), boot_topics(), scene()

### Community 47 - "GpuCache"
Cohesion: 0.28
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 48 - "test_splat_decode.py"
Cohesion: 0.17
Nodes (14): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_property_order_and_extras_ignored() (+6 more)

### Community 49 - "viewport.py"
Cohesion: 0.09
Nodes (11): trs(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec, project(), test_home_pose_looks_at_origin() (+3 more)

### Community 50 - "test_image_attach.py"
Cohesion: 0.07
Nodes (33): TransformAdapter, test_adapter_roundtrip(), _gallery(), _legacy_scene(), library(), _png(), _sidecar(), _StubAttachDialog (+25 more)

### Community 52 - "viewport_paint.py"
Cohesion: 0.08
Nodes (14): _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control() (+6 more)

### Community 54 - "json"
Cohesion: 0.13
Nodes (16): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+8 more)

### Community 56 - "Viewport"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 57 - "test_pipeline.py"
Cohesion: 0.15
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 61 - "numpy"
Cohesion: 0.18
Nodes (15): rotmat(), make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+7 more)

### Community 62 - "json"
Cohesion: 0.13
Nodes (20): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), _ueuler(), _uv3() (+12 more)

### Community 63 - "test_html_export.py"
Cohesion: 0.11
Nodes (10): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), test_assets_bake_textures_and_dedupe(), test_export_walks_subscenes_and_seeds_missing() (+2 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 66 - "test_image_store.py"
Cohesion: 0.12
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "compose_text_rotation"
Cohesion: 0.22
Nodes (6): clamp_rot_abs(), compose_text_rotation(), read_text_rotation(), _three(), _wrap_rad(), write_text_rotation()

### Community 68 - "ImageUIMixin"
Cohesion: 0.12
Nodes (3): AttachImagesDialog, ImageUIMixin, is_image_path()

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

### Community 75 - "HistoryMixin"
Cohesion: 0.13
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 79 - "AddTopicDialog"
Cohesion: 0.19
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 82 - "htmlexport/__init__.py"
Cohesion: 0.14
Nodes (6): norm_key(), resolve_link(), SceneLibrary, _build_meta(), export_runtime_html(), style_dict()

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.21
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "export_html.py"
Cohesion: 0.15
Nodes (4): ExportHtmlMixin, runtime_from_viewport(), export_viewport_html(), _viewport_payload_provider()

### Community 86 - "BinView"
Cohesion: 0.27
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "scan_library"
Cohesion: 0.40
Nodes (3): matches_tags(), _query_tokens(), search()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "TagChipList"
Cohesion: 0.17
Nodes (3): TagChipList, TagFilterPanel, tag_counts()

### Community 93 - "test_splat_integration.py"
Cohesion: 0.40
Nodes (7): _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_normalize_defaults_kind(), test_undo_restore_requeues_pending_splat(), _write_ply()

### Community 96 - "load_payload"
Cohesion: 0.24
Nodes (6): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_quarantine_paths()

### Community 97 - "mb"
Cohesion: 0.13
Nodes (6): _depth_mask(), pack_core(), pack_sh(), pack_shape(), SplatGpu, _tile_width()

### Community 99 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 100 - "export_cli"
Cohesion: 0.21
Nodes (7): _env_tune_runtime(), export_cli(), tune(), default_layout(), scan(), test_default_layout_deterministic_grid(), test_set_assets_and_pump_headless()

### Community 101 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 102 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 103 - "test_splat_render.py"
Cohesion: 0.26
Nodes (7): _draw_cube(), _draw_splats(), test_coverage_attachment_records_splat_alpha(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them(), _write_ply()

### Community 109 - "boot_document"
Cohesion: 0.27
Nodes (7): runtime_from_document(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_env_tune_runtime_hooks(), test_images_dedup_identical_bytes(), test_images_embedded_per_owner()

### Community 110 - "gui"
Cohesion: 0.25
Nodes (5): gui(), _export_quit(), snap(), stats_report(), test_boot_export_is_self_sustaining()

### Community 111 - "main.py"
Cohesion: 0.32
Nodes (5): check(), _data_root(), main(), test_cli_export_html(), test_cli_export_split()

### Community 112 - "skipif"
Cohesion: 0.29
Nodes (4): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_readd_of_loaded_asset_becomes_ready()

### Community 113 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.33
Nodes (5): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles(), test_tree_breaks_down_groups_and_names_every_row()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 771 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **41 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `SceneNavHistory`, `test_undo_history.py`, `window.py`, `run`, `subscene.py`, `test_color_popup.py`, `test_asset_annotations.py`, `test_outliner.py`, `test_image_attach.py`, `TextPopupMixin`, `._slide`, `Viewport`, `ImageUIMixin`, `PanelSlider`, `Keymap`, `OutlinerDock`, `ColorPopupMixin`, `._rebase_edit`, `export_html.py`, `._open_edit`, `menubar.py`, `.__init__`, `._prompt_asset_import`, `gui`, `main.py`, `test_monkeypaw_scene_outlines_by_assigned_text`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `MainWindow` (e.g. with `run()` and `OutlinerDock`) actually correct?**
  _`MainWindow` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_gl_context_discipline.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `OrbitCamera`, `MainWindow`, `ActionsMixin`, `test_fillers.py`, `test_selection_outline.py`, `mb`, `test_undo_history.py`, `window.py`, `test_asset_annotations.py`, `test_link_arrows.py`, `AssetMixin`, `boot_fillers`, `test_image_attach.py`, `viewport_paint.py`, `SplatMixin`, `test_asset_interactivity.py`, `PickMixin`, `HistoryMixin`, `PostFxMixin`, `export_cli`, `.__init__`, `skipif`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 34 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `test_asset_annotations_survive_save_load()`) actually correct?**
  _`Viewport` has 34 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
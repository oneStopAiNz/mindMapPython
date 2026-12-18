# Graph Report - mindMapPython  (2026-12-19)

## Corpus Check
- 238 files · ~809,053 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3804 nodes · 8042 edges · 191 communities (136 shown, 55 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 768 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cea4d314`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.py
- test_sog_lod_rings.py
- test_asset_annotations.py
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- SplatMixin
- test_pipeline.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- numpy
- test_undo_history.py
- pyside6_qtcore
- splatatlas_gpu.py
- GpuTimer
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- viewport_actions.py
- SplatAtlasGpu
- widget.py
- outliner.py
- distill.py
- fullscreen.py
- GalleryWindow
- relayout.py
- mindmapapp
- mb
- WalkController
- test_link_arrows.py
- encode_scene
- TextPanel
- collect.py
- AssetMixin
- test_glb_corpus.py
- htmlexport/__init__.py
- Viewer
- pipeline.py
- test_splat_refine.py
- ProgressOverlay
- test_splat_decode.py
- test_outliner.py
- test_sog_lod.py
- build_thoughtmap.py
- test_splat_bundle.py
- build_text_mesh
- images.py
- test_relayout.py
- test_html_export.py
- tree2scene.py
- RefineStatus
- asr.py
- ProgressOverlay
- viewport.py
- OutlineMixin
- test_asset_interactivity.py
- test_subscene.py
- test_image_store.py
- resolve_asset_nodes
- ImageUIMixin
- PickMixin
- test_video_pipeline.py
- OrbitCamera
- timecode.py
- draw_command
- test_splat_attr.py
- look_at
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- test_splat_sh_degree.py
- GL
- make_icon.py
- test_gl_context_discipline.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- stubglb.py
- mm-pick.js
- test_ai_core.py
- SplatBundleMixin
- PanelSlider
- Viewport
- SplatGpu
- test_ai_core.py
- test_gizmo.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- viewport_splat_refine.py
- TransformAdapter
- test_fullscreen.py
- block_boxes
- TagChipList
- ClippingDialog
- viewport_splat_atlas.py
- test_splat_atlas_mode.py
- SplatGpu
- test_color_popup.py
- pack.py
- htmlexport/__init__.py
- HistoryMixin
- Path
- normalize
- AtlasDraw
- PoseHistory
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- splatsort_dense.py
- test_pipeline.py
- look_at
- ImageCanvas
- mm-splat.js
- record_edit
- viewport_paint.py
- test_asset_path_resolution.py
- os
- build.py
- test_stub_quarantine.py
- VideoImportDialog
- test_architecture.py
- test_free_zoom.py
- json
- stage
- math
- blur_weights
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- SplatAtlasMixin
- viewport_relayout.py
- sceneops.py
- ColorPanel
- lod_diag.py
- PostFxMixin
- BinBuilder
- SplatUploadMixin
- AssetImportDialog
- glinfo.py
- viewport_assets.py
- test_splat_lod_bundles_config.py
- AddTopicDialog
- viewport_splat_bundle.py
- test_video_import_qt.py
- test_corpus_schema.py
- spec_constants.py
- TextPopupMixin
- test_outliner_badge_is_orange_in_column_one
- time
- splatprof.py
- test_glinfo.py
- make_sog_lod_fixture.py
- os
- _OutlineTree
- _StubAttachDialog
- FakeViewport
- box_vertices
- live_words
- test_monkeypaw_scene_outlines_by_assigned_text
- leaves
- _PaintStub
- history.py
- run
- test_splat_atlas_gpu.py
- _FakeViewport
- LinkHelperAdapter
- test_free_zoom.py
- snap
- _isolated_image_dir
- win

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 99 edges
2. `Viewport` - 77 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 39 edges
6. `AssetEntity` - 37 edges
7. `encode_scene()` - 37 edges
8. `SceneEntity` - 35 edges
9. `ActionsMixin` - 35 edges
10. `OrbitCamera` - 34 edges

## Surprising Connections (you probably didn't know these)
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_canvas_double_click_forwards_fullscreen()` --uses--> `ImageCanvas`  [INFERRED]
  tests/unit/test_image_attach.py → src/mindmap/app/image_canvas.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (191 total, 55 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.14
Nodes (12): check(), _data_root(), export_cli(), tune(), gui(), _export_quit(), main(), default_layout() (+4 more)

### Community 1 - "test_sog_lod_rings.py"
Cohesion: 0.13
Nodes (21): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+13 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.06
Nodes (22): TopicEntity, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool() (+14 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "test_pipeline.py"
Cohesion: 0.13
Nodes (13): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_bounds_from_parts() (+5 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 13 - "numpy"
Cohesion: 0.10
Nodes (29): _pick(), test_a_missing_level_is_never_chosen(), test_a_slow_sweep_changes_level_at_most_once_per_threshold(), test_area_shrinks_with_distance_and_behind_eye_has_negative_depth(), test_band_holds_the_coarser_level_when_refining_is_not_yet_allowed(), test_band_holds_the_finer_level_when_within_25_percent_over_target(), test_budget_coarsens_the_farthest_leaves_first(), test_budget_is_not_touched_when_it_fits() (+21 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "pyside6_qtcore"
Cohesion: 0.07
Nodes (8): report(), step(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog(), is_video_path()

### Community 16 - "splatatlas_gpu.py"
Cohesion: 0.12
Nodes (11): bytes_per_splat(), _sub(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_splat_payload_bakes_exact_gpu_bytes() (+3 more)

### Community 17 - "GpuTimer"
Cohesion: 0.36
Nodes (6): _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 18 - "OrbitCamera"
Cohesion: 0.16
Nodes (9): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis() (+1 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 24 - "viewport_actions.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 25 - "SplatAtlasGpu"
Cohesion: 0.09
Nodes (6): SplatAtlasGpu, texel_runs(), _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 26 - "widget.py"
Cohesion: 0.15
Nodes (7): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_pick_button_nearest(), test_splash_mesh_half_disc()

### Community 27 - "outliner.py"
Cohesion: 0.20
Nodes (8): format_tc(), count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 31 - "GalleryWindow"
Cohesion: 0.08
Nodes (3): GalleryWindow, delete_image(), is_image_path()

### Community 33 - "relayout.py"
Cohesion: 0.09
Nodes (18): _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure(), footprint() (+10 more)

### Community 37 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link(), test_double_click_release_via_handler() (+8 more)

### Community 38 - "encode_scene"
Cohesion: 0.12
Nodes (20): decode_scene(), dump_scene(), encode_scene(), _euler(), _num_or_none(), _ueuler(), _uv3(), _v() (+12 more)

### Community 40 - "collect.py"
Cohesion: 0.18
Nodes (4): norm_key(), resolve_link(), SceneLibrary, _build_meta()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "htmlexport/__init__.py"
Cohesion: 0.13
Nodes (13): boot_fillers(), boot_links(), boot_topics(), _env_tune_runtime(), runtime_from_document(), boot_document(), export_document_html(), test_boot_export_is_self_sustaining() (+5 more)

### Community 45 - "pipeline.py"
Cohesion: 0.11
Nodes (15): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+7 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (32): block_boxes(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible() (+24 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.12
Nodes (19): _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+11 more)

### Community 49 - "test_outliner.py"
Cohesion: 0.22
Nodes (10): _asset(), _key(), _qt(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_view_menu_toggle_tracks_the_dock(), _topic() (+2 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (19): _encode_expmap(), full(), index(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_invalid_json_is_a_parse_error() (+11 more)

### Community 51 - "build_thoughtmap.py"
Cohesion: 0.28
Nodes (12): box_scale(), walk(), die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec() (+4 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.15
Nodes (13): add_tag(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags(), read_record() (+5 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.13
Nodes (19): audit(), _load_video_scene(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive(), test_label_width_heuristic_and_face_callback(), test_plan_is_deterministic() (+11 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (17): export_scene_html(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe(), test_cli_export_html() (+9 more)

### Community 58 - "tree2scene.py"
Cohesion: 0.20
Nodes (8): build_state(), take(), _hue(), _rgb(), scene_document(), _topic(), _uid(), link_helper()

### Community 59 - "RefineStatus"
Cohesion: 0.23
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 62 - "viewport.py"
Cohesion: 0.16
Nodes (9): config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density() (+1 more)

### Community 63 - "OutlineMixin"
Cohesion: 0.12
Nodes (7): OutlineMixin, trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "test_subscene.py"
Cohesion: 0.08
Nodes (18): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node() (+10 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "resolve_asset_nodes"
Cohesion: 0.21
Nodes (4): _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 73 - "draw_command"
Cohesion: 0.18
Nodes (11): _ph(), unpack_rows(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties(), test_dense_legacy_api_still_works() (+3 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.08
Nodes (12): attr_cpu(), _h16(), visible_mask(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+4 more)

### Community 75 - "look_at"
Cohesion: 0.15
Nodes (8): main(), synth_payload(), main(), main(), look_at(), perspective(), unproject(), _screen_ray()

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.18
Nodes (7): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_tree_breaks_down_groups_and_names_every_row(), test_viewport_selection_highlights_the_row()

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+7 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.10
Nodes (11): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_format_tc(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps() (+3 more)

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "stubglb.py"
Cohesion: 0.18
Nodes (7): ensure_plan_assets(), prompt_text(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "test_ai_core.py"
Cohesion: 0.11
Nodes (17): plan_chunks(), _candidates(), salvage_json(), slugify(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h() (+9 more)

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 97 - "test_ai_core.py"
Cohesion: 0.14
Nodes (12): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), transcribe(), _picture_bytes() (+4 more)

### Community 98 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "viewport_splat_refine.py"
Cohesion: 0.08
Nodes (8): block_distances(), block_priority(), SplatRefineMixin, view_forward(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "block_boxes"
Cohesion: 0.13
Nodes (3): DiagMixin, LodRingsMixin, sphere_vertices()

### Community 108 - "TagChipList"
Cohesion: 0.13
Nodes (5): TagChipList, TagFilterPanel, owner_records(), scan_library(), tag_counts()

### Community 110 - "viewport_splat_atlas.py"
Cohesion: 0.11
Nodes (7): atlas_mode(), resolve_mode(), _slim_key(), splat_cull_params(), GpuTimer, view_resort_needed(), test_resolve_mode_precedence()

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.06
Nodes (22): fade_table(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex, _make_vp() (+14 more)

### Community 112 - "SplatGpu"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 113 - "test_color_popup.py"
Cohesion: 0.11
Nodes (18): ColorPopupMixin, as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), test_hex_roundtrip(), test_box_row_keeps_the_base_colour_in_sync() (+10 more)

### Community 114 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 115 - "htmlexport/__init__.py"
Cohesion: 0.12
Nodes (7): ExportHtmlMixin, embed_images(), runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider(), style_dict()

### Community 117 - "Path"
Cohesion: 0.38
Nodes (4): Builder, make_uid(), slugify(), warn()

### Community 118 - "normalize"
Cohesion: 0.13
Nodes (13): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_scale_forms(), test_derive_uid_is_stable_and_distinct(), test_legacy_two_same_name_assets_get_distinct_uids() (+5 more)

### Community 119 - "AtlasDraw"
Cohesion: 0.24
Nodes (3): AtlasDraw, _depth_mask(), _set()

### Community 120 - "PoseHistory"
Cohesion: 0.27
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (22): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+14 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "splatsort_dense.py"
Cohesion: 0.16
Nodes (3): draw_command(), _barrier(), _probe_barrier()

### Community 125 - "test_pipeline.py"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 126 - "look_at"
Cohesion: 0.08
Nodes (10): GpuDenseSorter, GpuSplatSorter, _ctx430(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics() (+2 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 130 - "viewport_paint.py"
Cohesion: 0.15
Nodes (7): anchor_to_control(), arrow(), box_edges(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "os"
Cohesion: 0.06
Nodes (10): main(), repo_root(), _gray(), main(), ssim(), matches_tags(), _query_tokens(), search() (+2 more)

### Community 133 - "build.py"
Cohesion: 0.12
Nodes (14): _as_list(), AssetBaker, box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3() (+6 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.07
Nodes (6): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_is_video_and_analysis_dir(), test_worker_run_emits_done_and_error()

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "test_free_zoom.py"
Cohesion: 0.24
Nodes (5): OrbitCamera, test_distance_clamps(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 138 - "json"
Cohesion: 0.18
Nodes (11): _meta(), test_malformed_documents_raise_parse_errors(), test_missing_texture_is_not_found(), test_missing_version_is_accepted_as_pre_versioning(), test_negative_offset_is_rejected(), test_out_of_range_file_index_is_rejected(), test_parses_a_minimal_valid_document(), test_undersized_texture_is_rejected() (+3 more)

### Community 140 - "math"
Cohesion: 0.14
Nodes (6): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_fan_layout_matches_spec_arc()

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.12
Nodes (11): block_cull_boxes(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box(), test_warm_pass_respects_the_upload_budget() (+3 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 147 - "sceneops.py"
Cohesion: 0.20
Nodes (5): fillers_from_json(), fillers_to_json(), resolve_place(), test_fillers_codec_roundtrip(), test_resolve_place_zero_swap_quirk()

### Community 149 - "lod_diag.py"
Cohesion: 0.24
Nodes (9): main(), _qapp(), run(), fail(), tick(), on_done(), _settled(), _snap() (+1 more)

### Community 153 - "AssetImportDialog"
Cohesion: 0.18
Nodes (3): AssetImportDialog, split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 154 - "glinfo.py"
Cohesion: 0.15
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 155 - "viewport_assets.py"
Cohesion: 0.18
Nodes (6): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_stub_glb_is_quarantined_as_stub()

### Community 156 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 158 - "viewport_splat_bundle.py"
Cohesion: 0.12
Nodes (3): _Bundle, _cull_pad(), _median_splat_radius()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "spec_constants.py"
Cohesion: 0.14
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 163 - "test_outliner_badge_is_orange_in_column_one"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_badge_is_orange_in_column_one(), __init__()

### Community 164 - "time"
Cohesion: 0.10
Nodes (11): lod_converged(), main(), measure(), pct(), splats_settled(), lod_level_stats(), ply_stats(), stats() (+3 more)

### Community 165 - "splatprof.py"
Cohesion: 0.18
Nodes (5): atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint(), span()

### Community 167 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (6): load(), main(), crop(), node(), naive_decode(), save_lossless()

### Community 169 - "os"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 173 - "box_vertices"
Cohesion: 0.22
Nodes (3): box_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent()

### Community 174 - "live_words"
Cohesion: 0.29
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 175 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.40
Nodes (4): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles()

### Community 176 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 177 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 179 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 180 - "test_splat_atlas_gpu.py"
Cohesion: 0.11
Nodes (7): _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_texel_runs_cover_exactly_the_naive_texels()

### Community 184 - "test_free_zoom.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 186 - "snap"
Cohesion: 1.00
Nodes (3): snap(), attempt(), done()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1410 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **55 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `main.py`, `viewport_paint.py`, `test_asset_annotations.py`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `SplatMixin`, `test_pipeline.py`, `test_free_zoom.py`, `json`, `test_selection_outline.py`, `test_stub_quarantine.py`, `blur_weights`, `test_undo_history.py`, `pyside6_qtcore`, `SplatAtlasMixin`, `viewport_relayout.py`, `OrbitCamera`, `Gizmo`, `test_fog_toggle.py`, `PostFxMixin`, `SplatUploadMixin`, `mb`, `time`, `test_link_arrows.py`, `AssetMixin`, `test_splat_refine.py`, `test_splat_bundle.py`, `test_relayout.py`, `viewport.py`, `OutlineMixin`, `test_asset_interactivity.py`, `PickMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `viewport_splat_refine.py`, `block_boxes`, `HistoryMixin`, `_ema`, `test_splat_integration.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1422924901185771 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `main.py`, `test_asset_annotations.py`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `pyside6_qtcore`, `test_walk_mode.py`, `viewport_relayout.py`, `test_fog_toggle.py`, `lod_diag.py`, `time`, `AssetImportDialog`, `AddTopicDialog`, `fullscreen.py`, `TextPopupMixin`, `time`, `test_monkeypaw_scene_outlines_by_assigned_text`, `test_outliner.py`, `run`, `._slide`, `test_free_zoom.py`, `test_relayout.py`, `._open_edit`, `._rebase_edit`, `win`, `test_subscene.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `PanelSlider`, `Viewport`, `test_fullscreen.py`, `ClippingDialog`, `test_color_popup.py`, `htmlexport/__init__.py`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `run()`) actually correct?**
  _`Viewport` has 46 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_sog_lod_rings.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._
# Graph Report - mindMapPython  (2026-12-22)

## Corpus Check
- 272 files · ~917,696 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4419 nodes · 9373 edges · 208 communities (155 shown, 53 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 801 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `31eaba7d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- audio.py
- numpy
- TopicEntity
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- splatattr.py
- splatsort.py
- test_pipeline.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatMixin
- test_subtitles.py
- test_camera.py
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- test_gizmo.py
- test_sceneops_sao.py
- re
- time
- viewport_diag.py
- distill.py
- fullscreen.py
- build.py
- GalleryWindow
- EntityMetaDialog
- relayout.py
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- tree2scene.py
- TextPanel
- collect.py
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- subscene.py
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- test_sog_lod_select.py
- test_splat_bundle.py
- build_text_mesh
- images.py
- draw_command
- test_relayout.py
- test_html_export.py
- GpuSplatSorter
- test_walk_rise.py
- asr.py
- timecode.py
- .__init__
- PanelSlider
- test_asset_interactivity.py
- json
- test_image_store.py
- subscene.py
- ImageUIMixin
- test_gl_context_discipline.py
- test_video_pipeline.py
- OrbitCamera
- look_at
- PaintMixin
- test_splat_attr.py
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- splatatlas_gpu.py
- GL
- make_icon.py
- math
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- test_ai_core.py
- test_splat_cull.py
- test_outliner.py
- test_scene_progress.py
- htmlexport/__init__.py
- test_color_popup.py
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SplatAtlasMixin
- SplatGpu
- test_fullscreen.py
- build_thoughtmap.py
- archive_scene_copy
- ClippingDialog
- resolve_asset_nodes
- test_splat_atlas_mode.py
- WalkController
- Tween
- entity_meta.py
- TopicEntity
- HistoryMixin
- viewport_paint.py
- GpuCache
- diag_scene_stall.py
- test_entity_meta.py
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- spec_constants.py
- stage
- TagChipList
- widget.py
- mm-splat.js
- SceneLoadFlow
- topicbox.py
- test_asset_path_resolution.py
- run
- TransformAdapter
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- SplatBundleMixin
- ollama.py
- test_splat_render.py
- SplatLodMixin
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- AtlasDraw
- blur_weights
- ColorPanel
- time
- test_glinfo.py
- test_distill_truncation.py
- is_image_path
- RelayoutTuningDialog
- spec_constants.py
- OutlineMixin
- test_html_export_walk.py
- test_video_import_qt.py
- test_distill_structure.py
- test_corpus_schema.py
- image_path
- TextPopupMixin
- BinBuilder
- AssetError
- .write_scene
- glinfo.py
- pathlib
- pyside6_qtgui
- FakeViewport
- ._rebuild
- .text_transform
- test_pure_select.py
- test_relayout_tuning.py
- pipeline.py
- test_splat_atlas_gpu.py
- splatsort.py
- splatprof.py
- menubar.py
- viewport.py
- PostFxMixin
- test_architecture.py
- PoseHistory
- .read_splats
- videojump.py
- parse_text
- SplatAtlasGpu
- test_attach_survives_legacy_subscene_reload
- leaves
- make_sog_lod_fixture.py
- diag_text_clear.py
- OrbitCamera
- attach.py
- .rearrange_map
- test_outliner_seek_stamp_is_orange_in_the_time_column
- _Bundle
- normalize
- test_fillers_codec_roundtrip
- test_video_import_qt.py
- test_priority_uploads_go_centre_first
- _StubAttachDialog
- test_viewport_diag.py
- _dig
- scene_signature

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 102 edges
2. `Viewport` - 87 edges
3. `Viewer` - 54 edges
4. `SceneEntity` - 45 edges
5. `encode_scene()` - 44 edges
6. `TopicEntity` - 42 edges
7. `AssetEntity` - 42 edges
8. `GalleryWindow` - 40 edges
9. `trs()` - 40 edges
10. `OutlinePanel` - 37 edges

## Surprising Connections (you probably didn't know these)
- `test_clamp_words()` --calls--> `clamp_words()`  [INFERRED]
  tests/unit/test_ai_core.py → src/mindmap/ai/plan_schema.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_set_entity_meta_any_kind_and_undo()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_entity_meta.py → src/mindmap/app/viewport.py
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_dialog_reset_restores_defaults()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (208 total, 53 thin omitted)

### Community 0 - "audio.py"
Cohesion: 0.17
Nodes (11): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), transcribe(), _make_wav() (+3 more)

### Community 1 - "numpy"
Cohesion: 0.13
Nodes (21): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+13 more)

### Community 2 - "TopicEntity"
Cohesion: 0.09
Nodes (17): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations() (+9 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.15
Nodes (19): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+11 more)

### Community 8 - "splatsort.py"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 9 - "test_pipeline.py"
Cohesion: 0.13
Nodes (12): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_bounds_from_parts() (+4 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.07
Nodes (7): report(), step(), EntityPanelMixin, ExportHtmlMixin, _POINT, _RECT, SceneOpenMixin

### Community 17 - "test_subtitles.py"
Cohesion: 0.14
Nodes (14): find(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated(), test_find_single_foreign_name_is_taken(), test_pipeline_auto_detects_subtitles(), test_pipeline_explicit_bad_subtitles_raise() (+6 more)

### Community 18 - "test_camera.py"
Cohesion: 0.18
Nodes (10): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+2 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.12
Nodes (13): Client, ModelMissing, OllamaError, ServerDown, transport(), test_cancel_between_units(), test_chat_json_retries_when_server_rejects_think(), transport() (+5 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.11
Nodes (12): ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk() (+4 more)

### Community 25 - "re"
Cohesion: 0.13
Nodes (13): _plan_from_candidates(), clamp_words(), _resolve(), validate_plan(), add_index(), _candidates(), DistillError, _repair_truncation() (+5 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "viewport_diag.py"
Cohesion: 0.09
Nodes (10): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance() (+2 more)

### Community 28 - "distill.py"
Cohesion: 0.10
Nodes (23): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_outline(), refine_relations() (+15 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 30 - "build.py"
Cohesion: 0.16
Nodes (10): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+2 more)

### Community 32 - "EntityMetaDialog"
Cohesion: 0.17
Nodes (4): EntityMetaDialog, _split_tags(), _line(), norm_doc()

### Community 33 - "relayout.py"
Cohesion: 0.09
Nodes (19): _spread_no_overlap(), _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _forest(), _hue() (+11 more)

### Community 35 - "PickMixin"
Cohesion: 0.07
Nodes (16): PickMixin, anchor_to_control(), LinkHelperAdapter, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat() (+8 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.14
Nodes (17): main(), qapp(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta() (+9 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.10
Nodes (11): build_state(), _hue(), _rgb(), _rings(), scene_document(), scene_filename(), _slots(), _uid() (+3 more)

### Community 40 - "collect.py"
Cohesion: 0.12
Nodes (13): boot_fillers(), boot_links(), boot_topics(), runtime_from_document(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_env_tune_runtime_hooks() (+5 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.05
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "normalize"
Cohesion: 0.09
Nodes (16): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+8 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.12
Nodes (19): _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+11 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.09
Nodes (26): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_level_switch_cross_fades_the_old_record_out(), test_a_not_yet_resident_blend_partner_only_prefetches() (+18 more)

### Community 47 - "subscene.py"
Cohesion: 0.13
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+8 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (24): _encode_expmap(), full(), index(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_invalid_json_is_a_parse_error() (+16 more)

### Community 51 - "test_sog_lod_select.py"
Cohesion: 0.10
Nodes (29): _pick(), test_a_missing_level_is_never_chosen(), test_a_slow_sweep_changes_level_at_most_once_per_threshold(), test_area_shrinks_with_distance_and_behind_eye_has_negative_depth(), test_band_holds_the_coarser_level_when_refining_is_not_yet_allowed(), test_band_holds_the_finer_level_when_within_25_percent_over_target(), test_budget_coarsens_the_farthest_leaves_first(), test_budget_is_not_touched_when_it_fits() (+21 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.13
Nodes (22): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+14 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.13
Nodes (15): add_tag(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens(), read_record() (+7 more)

### Community 55 - "draw_command"
Cohesion: 0.18
Nodes (11): _ph(), unpack_rows(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties(), test_dense_legacy_api_still_works() (+3 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.13
Nodes (23): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+15 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.10
Nodes (17): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+9 more)

### Community 58 - "GpuSplatSorter"
Cohesion: 0.09
Nodes (9): GpuDenseSorter, GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo() (+1 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 62 - ".__init__"
Cohesion: 0.13
Nodes (10): atlas_mode(), config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes() (+2 more)

### Community 63 - "PanelSlider"
Cohesion: 0.10
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "json"
Cohesion: 0.10
Nodes (24): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+16 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "subscene.py"
Cohesion: 0.12
Nodes (11): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+3 more)

### Community 69 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.07
Nodes (24): _plan_is_weak(), _de_overlap(), test_html_export_payload_carries_meta(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic() (+16 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "look_at"
Cohesion: 0.10
Nodes (4): _pick_band(), splat_ray_hits(), SplatPickMixin, ctx()

### Community 73 - "PaintMixin"
Cohesion: 0.09
Nodes (3): PaintMixin, mb(), test_lighted_asset_feeds_the_shared_light_pool()

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (14): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+6 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.13
Nodes (25): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+17 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.12
Nodes (13): OutlinePanel, test_activating_a_row_flies_the_camera(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_glyph_delegate_paints_the_icon_column(), test_glyph_icons_keep_transparent_margins(), test_icon_column_glyph_differentiates_families(), test_renames_propagate_on_the_next_poll() (+5 more)

### Community 79 - "splatatlas_gpu.py"
Cohesion: 0.14
Nodes (9): bytes_per_splat(), _depth_mask(), pack_core(), pack_sh(), sh_stride(), tile_width(), test_splat_payload_bakes_exact_gpu_bytes(), test_payload_packs_with_the_gpu_packers() (+1 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "math"
Cohesion: 0.14
Nodes (6): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_fan_layout_matches_spec_arc()

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.10
Nodes (9): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_hover_hint_badges_knowledge_fields(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps(), test_topic_badge_text() (+1 more)

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "run"
Cohesion: 0.18
Nodes (11): _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk(), _dprog() (+3 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "test_ai_core.py"
Cohesion: 0.13
Nodes (8): plan_chunks(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text(), test_plan_chunks_coverage_and_overlap(), test_plan_chunks_short_input_is_single_window()

### Community 92 - "test_splat_cull.py"
Cohesion: 0.11
Nodes (13): block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box() (+5 more)

### Community 93 - "test_outliner.py"
Cohesion: 0.15
Nodes (16): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree() (+8 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.09
Nodes (14): Viewport, vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence() (+6 more)

### Community 96 - "htmlexport/__init__.py"
Cohesion: 0.13
Nodes (10): runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider(), _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail() (+2 more)

### Community 97 - "test_color_popup.py"
Cohesion: 0.09
Nodes (19): ColorPopupMixin, as_rgb01(), component_colors(), rgb01_to_hex(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync() (+11 more)

### Community 98 - "lod_diag.py"
Cohesion: 0.10
Nodes (14): node(), RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+7 more)

### Community 103 - "SplatAtlasMixin"
Cohesion: 0.12
Nodes (3): SplatAtlasMixin, _ema(), stage

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "build_thoughtmap.py"
Cohesion: 0.25
Nodes (10): die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec(), main(), topic_message() (+2 more)

### Community 108 - "archive_scene_copy"
Cohesion: 0.06
Nodes (17): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), norm_key(), resolve_link(), SceneLibrary, _build_meta() (+9 more)

### Community 110 - "resolve_asset_nodes"
Cohesion: 0.18
Nodes (5): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb()

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 113 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 114 - "entity_meta.py"
Cohesion: 0.08
Nodes (11): _topic(), record_edit(), MetaMixin, norm_lines(), read_documents(), read_notes(), read_tags(), resolve_doc() (+3 more)

### Community 115 - "TopicEntity"
Cohesion: 0.15
Nodes (6): TopicEntity, test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula(), vp(), win()

### Community 117 - "viewport_paint.py"
Cohesion: 0.20
Nodes (8): _link_payloads(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 118 - "GpuCache"
Cohesion: 0.18
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 119 - "diag_scene_stall.py"
Cohesion: 0.31
Nodes (8): finish(), log(), mk(), w(), ms(), _probe(), run(), traced_watch()

### Community 120 - "test_entity_meta.py"
Cohesion: 0.17
Nodes (7): test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_set_entity_meta_any_kind_and_undo(), test_topics_and_assets_share_the_meta_methods()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.08
Nodes (15): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+7 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.09
Nodes (18): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_entry_kind_explicit_and_extension() (+10 more)

### Community 124 - "spec_constants.py"
Cohesion: 0.11
Nodes (16): main(), synth_payload(), main(), main(), look_at(), perspective(), trs(), unproject() (+8 more)

### Community 125 - "stage"
Cohesion: 0.12
Nodes (8): GpuTimer, _load(), _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 127 - "widget.py"
Cohesion: 0.15
Nodes (7): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_pick_button_nearest(), test_splash_mesh_half_disc()

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 130 - "topicbox.py"
Cohesion: 0.17
Nodes (6): box_scale(), message(), text_hexc(), text_size(), wrap(), add()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.09
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.18
Nodes (9): _meta(), test_malformed_documents_raise_parse_errors(), test_missing_version_is_accepted_as_pre_versioning(), test_negative_offset_is_rejected(), test_out_of_range_file_index_is_rejected(), test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected() (+1 more)

### Community 138 - "SplatBundleMixin"
Cohesion: 0.09
Nodes (3): _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 139 - "ollama.py"
Cohesion: 0.15
Nodes (8): base_url(), _http_hint(), is_asr_model(), pick_chat(), _rank_asr(), _size_of(), test_pick_chat_skips_asr_and_embeddings(), test_rank_asr_prefers_large()

### Community 140 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 142 - "SplatRefineMixin"
Cohesion: 0.11
Nodes (4): block_priority(), SplatRefineMixin, view_forward(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AddTopicDialog"
Cohesion: 0.14
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 146 - "AtlasDraw"
Cohesion: 0.15
Nodes (6): AtlasDraw, live_diff(), live_words(), _set(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 147 - "blur_weights"
Cohesion: 0.23
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 149 - "time"
Cohesion: 0.10
Nodes (11): lod_converged(), main(), measure(), pct(), splats_settled(), lod_level_stats(), ply_stats(), stats() (+3 more)

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "is_image_path"
Cohesion: 0.33
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 154 - "spec_constants.py"
Cohesion: 0.12
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 156 - "test_html_export_walk.py"
Cohesion: 0.17
Nodes (6): _js(), test_splat_payload_meta_carries_hard_bbox(), test_splat_pick_module_ports_app_constants(), test_viewer_glue_wires_walk_and_gesture(), test_walk_module_ports_app_constants(), _write_flat_ply()

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "image_path"
Cohesion: 0.27
Nodes (5): delete_image(), image_path(), images_dir(), import_image(), sidecar_path()

### Community 164 - "AssetError"
Cohesion: 0.10
Nodes (10): _load_payload_sync(), AssetError, file_sha1(), _has_draco(), load_payload(), _as_list(), bake_bundle_payload(), test_load_payload() (+2 more)

### Community 165 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 166 - "glinfo.py"
Cohesion: 0.20
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 167 - "pathlib"
Cohesion: 0.07
Nodes (7): main(), repo_root(), _gray(), main(), ssim(), main(), settle()

### Community 168 - "pyside6_qtgui"
Cohesion: 0.10
Nodes (10): _bold(), count_label(), _dot_icon(), _icon(), row_visual(), style_tree_columns(), topic_badge(), _GlyphDelegate (+2 more)

### Community 170 - "._rebuild"
Cohesion: 0.24
Nodes (4): display_name(), one_line(), shade_parent(), add_topic()

### Community 173 - "test_relayout_tuning.py"
Cohesion: 0.23
Nodes (9): _edit_actions(), _open_dlg(), pos_of(), test_auto_off_release_does_not_move(), test_dialog_rearrange_leaves_camera_put(), test_menu_entry_opens_single_instance(), test_rearrange_consumes_tuning(), test_reset_and_shuffle() (+1 more)

### Community 174 - "pipeline.py"
Cohesion: 0.18
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 175 - "test_splat_atlas_gpu.py"
Cohesion: 0.13
Nodes (5): _covered(), FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels()

### Community 176 - "splatsort.py"
Cohesion: 0.16
Nodes (5): _slim_key(), splat_cull_params(), kept_count(), view_resort_needed(), visible_mask()

### Community 177 - "splatprof.py"
Cohesion: 0.18
Nodes (5): atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint(), span()

### Community 178 - "menubar.py"
Cohesion: 0.28
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 179 - "viewport.py"
Cohesion: 0.07
Nodes (5): AssetJobMixin, _GlbJob, RelayoutMixin, RelayoutUIMixin, SplatUploadMixin

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 182 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 185 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 186 - "parse_text"
Cohesion: 0.18
Nodes (9): _clean_line(), load(), parse_text(), _seconds(), test_load_handles_bom_and_crlf(), test_parse_dedupes_consecutive_identical_cues(), test_parse_empty_on_garbage(), test_parse_srt_numbering_comma_millis_and_dashes() (+1 more)

### Community 187 - "SplatAtlasGpu"
Cohesion: 0.10
Nodes (9): SplatAtlasGpu, _sub(), pack_shape(), FakeCtx, _payload(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots() (+1 more)

### Community 188 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 189 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 190 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 192 - "OrbitCamera"
Cohesion: 0.22
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 194 - ".rearrange_map"
Cohesion: 0.29
Nodes (3): default_label_width(), face_label_width(), measure()

### Community 195 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 197 - "normalize"
Cohesion: 0.16
Nodes (8): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_scale_forms(), test_normalize_carries_asset_uid(), test_asset_manifest_carries_subscene()

### Community 199 - "test_fillers_codec_roundtrip"
Cohesion: 0.40
Nodes (3): fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip()

### Community 200 - "test_video_import_qt.py"
Cohesion: 0.25
Nodes (3): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1666 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **53 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `TopicEntity`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_pipeline.py`, `test_selection_outline.py`, `SplatLodMixin`, `SplatRefineMixin`, `window.py`, `SplatMixin`, `test_undo_history.py`, `test_fog_toggle.py`, `Gizmo`, `time`, `OutlineMixin`, `viewport_diag.py`, `PickMixin`, `WalkController`, `collect.py`, `AssetMixin`, `normalize`, `test_pure_select.py`, `test_splat_refine.py`, `viewport.py`, `PostFxMixin`, `test_splat_bundle.py`, `test_attach_survives_legacy_subscene_reload`, `.__init__`, `test_asset_interactivity.py`, `look_at`, `PaintMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `test_splat_cull.py`, `SplatAtlasMixin`, `entity_meta.py`, `TopicEntity`, `HistoryMixin`, `GpuCache`, `test_entity_meta.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `ProgressOverlay`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `AddTopicDialog`, `test_fog_toggle.py`, `time`, `time`, `fullscreen.py`, `TextPopupMixin`, `normalize`, `subscene.py`, `viewport.py`, `test_relayout.py`, `test_walk_rise.py`, `test_attach_survives_legacy_subscene_reload`, `PanelSlider`, `OrbitCamera`, `ImageUIMixin`, `test_video_import_qt.py`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `test_scene_progress.py`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `TopicEntity`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `TopicEntity` be split into smaller, more focused modules?**
  _Cohesion score 0.08831908831908832 - nodes in this community are weakly interconnected._
- **Why does `GalleryWindow` connect `GalleryWindow` to `image_path`, `ImageUIMixin`, `ImageCanvas`, `test_image_attach.py`, `window.py`, `images.py`, `is_image_path`, `TagChipList`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
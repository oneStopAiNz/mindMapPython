# Graph Report - mindMapPython  (2026-12-22)

## Corpus Check
- 306 files · ~1,347,602 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4944 nodes · 10455 edges · 232 communities (159 shown, 73 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 930 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a956078f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sog_lod_blocks.py
- PostFxMixin
- pytest
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- Tween
- AssetError
- GpuSplatSorter
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- viewport_splats.py
- FakeClient
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- test_gizmo.py
- viewport_actions.py
- pil
- relayout.py
- GpuTimer
- distill.py
- fullscreen.py
- ._bundle_refine
- GalleryWindow
- entity_meta.py
- _VP
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- SplatGpu
- TextPanel
- test_splat_atlas_mode.py
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- run
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- subscene.py
- test_splat_bundle.py
- textgeom.py
- images.py
- build_thoughtmap.py
- test_relayout.py
- test_html_export.py
- ProgressOverlay
- test_walk_rise.py
- asr.py
- test_splat_attr.py
- glinfo.py
- PoseHistory
- test_asset_interactivity.py
- encode_scene
- test_image_store.py
- build.py
- ImageUIMixin
- SplatAtlasGpu
- test_video_pipeline.py
- OrbitCamera
- test_free_zoom.py
- pathlib
- _ema
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- SplatUploadMixin
- GL
- make_icon.py
- separating_order
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- SplatDecoder
- viewport_splat_refine.py
- SplatMixin
- test_scene_progress.py
- pack.py
- test_color_popup.py
- test_snapshot.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SlotAtlas
- .__init__
- test_gl_context_discipline.py
- test_fullscreen.py
- splatsort.py
- mb
- ClippingDialog
- widget.py
- test_ai_core.py
- WalkController
- test_splat_lod_bundles_config.py
- splatatlas_gpu.py
- HistoryMixin
- SplatPickMixin
- _FakeAtlas
- ChunkTextures
- EntityMetaDialog
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- sog_lod_select.py
- _FakePlayer
- TagChipList
- build
- mm-splat.js
- AddTopicDialog
- OutlineMixin
- test_entity_meta.py
- TopicEntity
- stubglb.py
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_atlas_gpu.py
- GizmoMixin
- SplatBundleMixin
- test_monkeypaw_scene_outlines_by_assigned_text
- live_words
- steps
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- test_splat_render.py
- ._rebuild
- RefineStatus
- ColorPanel
- diag_text_clear.py
- test_distill_truncation.py
- tree2scene.py
- RelayoutTuningDialog
- test_tone_popup.py
- scenefile.py
- release.yml
- lod_diag.py
- test_distill_structure.py
- ship_assets
- test_corpus_schema.py
- SplatAtlasMixin
- GpuCache
- bake.py
- FakeCtx
- diag_scene_stall.py
- .__init__
- test_asset_path_resolution.py
- outline_data.py
- record_edit
- SnapshotOverlay
- with
- test_pure_select.py
- math
- _Rig
- timecode.py
- test_point_light_uniform_uses_the_light_row
- viewport.py
- test_video_import_qt.py
- SceneLibrary
- release
- test_architecture.py
- OverlayMixin
- tone_vec
- test_gpu_timer.py
- FakeViewport
- _OutlineTree
- _AddHost
- _VideoWorker
- ColorPopupMixin
- VideoPlayer
- test_splat_cull.py
- fade_table
- sceneops.py
- test_video_overlay.py
- MetaMixin
- .__init__
- RelayoutMixin
- TransformAdapter
- _StubAttachDialog
- make_sog_lod_fixture.py
- _StubVP
- build_mac.sh script
- history.py
- walk_pop_probe.py
- AssetJobMixin
- _FakeOverlayPlayer
- _FakeSlotAtlas
- test_outliner_seek_stamp_is_orange_in_the_time_column
- _FakePanel
- _A
- .open_scene
- FakeFbo
- resolve_mode
- _picture_bytes
- ctx
- test_gizmo_size_shortcuts_exist
- test_subscene_key_bound
- test_attach_images_key_bound
- test_jump_video_key_bound
- test_frozen_config_resolves_beside_launcher

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 108 edges
2. `Viewport` - 85 edges
3. `Viewer` - 54 edges
4. `AssetEntity` - 49 edges
5. `SceneEntity` - 45 edges
6. `encode_scene()` - 44 edges
7. `AssetError` - 41 edges
8. `TopicEntity` - 40 edges
9. `GalleryWindow` - 40 edges
10. `trs()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_delete_topic_undo_restores_links_and_selection()` --uses--> `TopicEntity`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/entities.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (232 total, 73 thin omitted)

### Community 0 - "sog_lod_blocks.py"
Cohesion: 0.15
Nodes (6): Blocks, build_blocks(), LodIndex, lod_level_stats(), stats(), test_normalize_relation_kind()

### Community 2 - "pytest"
Cohesion: 0.10
Nodes (17): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults() (+9 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.11
Nodes (21): TextPopupMixin, _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta() (+13 more)

### Community 5 - "MainWindow"
Cohesion: 0.08
Nodes (4): is_video_path(), MainWindow, test_is_video_and_analysis_dir(), win()

### Community 7 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 8 - "AssetError"
Cohesion: 0.05
Nodes (31): _GlbJob, _load_payload_sync(), _cull_pad(), _median_splat_radius(), AssetError, file_sha1(), _has_draco(), load_payload() (+23 more)

### Community 9 - "GpuSplatSorter"
Cohesion: 0.09
Nodes (9): GpuDenseSorter, GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo() (+1 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.13
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.06
Nodes (10): report(), step(), EntityPanelMixin, _POINT, _RECT, SceneOpenMixin, _action_labels(), controls_html() (+2 more)

### Community 16 - "viewport_splats.py"
Cohesion: 0.13
Nodes (10): aabb_visible(), frustum_planes(), home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_culler_basic_visibility(), test_culler_perf_20k_boxes() (+2 more)

### Community 17 - "FakeClient"
Cohesion: 0.09
Nodes (21): _clean_line(), find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match() (+13 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.15
Nodes (12): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+4 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.07
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.13
Nodes (19): make_gizmo(), ray_between(), test_auto_shrink_near_pivot(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_and_shrink_floor(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+11 more)

### Community 24 - "viewport_actions.py"
Cohesion: 0.12
Nodes (12): ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk() (+4 more)

### Community 25 - "pil"
Cohesion: 0.11
Nodes (7): _gray(), main(), ssim(), main(), verdict(), main(), settle()

### Community 26 - "relayout.py"
Cohesion: 0.07
Nodes (23): _spread_no_overlap(), _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure() (+15 more)

### Community 27 - "GpuTimer"
Cohesion: 0.08
Nodes (8): atlas_mode(), _slim_key(), splat_cull_params(), GpuTimer, _load(), stage, view_resort_needed(), test_view_gate_has_hysteresis()

### Community 28 - "distill.py"
Cohesion: 0.07
Nodes (32): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline() (+24 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 30 - "._bundle_refine"
Cohesion: 0.13
Nodes (5): block_priority(), SplatRefineMixin, view_forward(), project_area(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 31 - "GalleryWindow"
Cohesion: 0.08
Nodes (4): GalleryWindow, is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 32 - "entity_meta.py"
Cohesion: 0.17
Nodes (10): _line(), norm_doc(), norm_lines(), read_documents(), read_notes(), read_tags(), resolve_doc(), write_documents() (+2 more)

### Community 33 - "_VP"
Cohesion: 0.11
Nodes (5): _StubWalk, test_double_click_arms_rise_only_for_high_wall_pivots(), test_double_click_below_eye_arms_sink_mode(), test_double_click_falls_back_to_the_reverse_ray(), _VP

### Community 35 - "PickMixin"
Cohesion: 0.07
Nodes (15): PickMixin, LinkHelperAdapter, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals() (+7 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.10
Nodes (19): main(), _viewport_payload_provider(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta() (+11 more)

### Community 40 - "test_splat_atlas_mode.py"
Cohesion: 0.16
Nodes (10): _clip(), FakeCtx, FakeTex, _oracle(), _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics(), test_config_validator_rejects_unknown_atlas() (+2 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.17
Nodes (24): splat_face_normal(), splat_ray_hit(), _disc(), _model(), _payload(), _project(), test_centred_splat_wins_inside_the_front_shell(), test_chunked_scan_matches_unchunked() (+16 more)

### Community 43 - "normalize"
Cohesion: 0.05
Nodes (37): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+29 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.12
Nodes (20): load_payload(), ply_stats(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values() (+12 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.08
Nodes (30): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_failed_record_does_not_block_later_requests(), test_a_level_switch_cross_fades_the_old_record_out() (+22 more)

### Community 47 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.07
Nodes (27): decode_ref(), open_chunk(), sample_positions(), _encode_expmap(), full(), index(), ref(), test_bounds_contain_the_centres() (+19 more)

### Community 51 - "subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.13
Nodes (22): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunk_pseudo_nodes_mirror_the_parent_brightness() (+14 more)

### Community 53 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.11
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 55 - "build_thoughtmap.py"
Cohesion: 0.09
Nodes (27): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+19 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (22): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+14 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (14): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+6 more)

### Community 62 - "glinfo.py"
Cohesion: 0.21
Nodes (5): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib()

### Community 63 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.14
Nodes (9): test_adapter_roundtrip(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads() (+1 more)

### Community 65 - "encode_scene"
Cohesion: 0.07
Nodes (33): main(), repo_root(), save_rgba_png(), parse_lod_meta(), decode_scene(), dump_scene(), encode_scene(), _euler() (+25 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 67 - "build.py"
Cohesion: 0.09
Nodes (18): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+10 more)

### Community 69 - "SplatAtlasGpu"
Cohesion: 0.14
Nodes (6): SplatAtlasGpu, _sub(), _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (22): _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map(), test_label_anchor_is_box_face_centre() (+14 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "test_free_zoom.py"
Cohesion: 0.22
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 73 - "pathlib"
Cohesion: 0.06
Nodes (13): lod_converged(), main(), measure(), pct(), splats_settled(), prompt_text(), build_meta(), default_fade_seconds() (+5 more)

### Community 74 - "_ema"
Cohesion: 0.09
Nodes (7): SplatLodMixin, _ema(), atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint(), span()

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.10
Nodes (30): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+22 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.12
Nodes (21): OutlinePanel, _key(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree() (+13 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "separating_order"
Cohesion: 0.21
Nodes (7): separating_order(), _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.09
Nodes (13): scene_signature(), _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_format_tc(), test_hover_hint_badges_knowledge_fields() (+5 more)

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
Cohesion: 0.11
Nodes (15): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+7 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "SplatDecoder"
Cohesion: 0.14
Nodes (3): _fail(), _parse_ply_header(), SplatDecoder

### Community 92 - "viewport_splat_refine.py"
Cohesion: 0.07
Nodes (13): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_boxes(), block_distances(), box_distance(), _surface() (+5 more)

### Community 93 - "SplatMixin"
Cohesion: 0.08
Nodes (3): SplatMixin, kept_count(), visible_mask()

### Community 94 - "test_scene_progress.py"
Cohesion: 0.09
Nodes (14): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+6 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_color_popup.py"
Cohesion: 0.15
Nodes (15): component_colors(), _run(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently(), test_every_queued_panel_gets_its_own_target(), test_main_window_apply_closes_popup_and_maps_colours() (+7 more)

### Community 98 - "test_snapshot.py"
Cohesion: 0.06
Nodes (16): _moved_camera(), _StubVP, _StubWin, test_apply_meta_animate_defers_pose_to_walk(), test_apply_meta_band_widens_for_out_of_band_pose(), test_apply_meta_restores_exact_pose(), test_build_meta_captures_full_state(), test_free_zoom_ordering_keeps_out_of_band_distance() (+8 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "test_splat_sh_degree.py"
Cohesion: 0.12
Nodes (15): test_cli_lod_rejects_above_six(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+7 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.21
Nodes (8): SlotAtlas, test_free_of_unknown_key_is_a_no_op(), test_freed_ranges_merge_and_are_reused(), test_least_recently_used_record_is_evicted_when_full(), test_ranges_are_contiguous_and_disjoint(), test_records_used_this_frame_are_never_evicted(), test_same_key_keeps_its_range(), test_too_large_or_empty_requests_are_refused()

### Community 103 - ".__init__"
Cohesion: 0.14
Nodes (10): config_path(), _default_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes() (+2 more)

### Community 105 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "splatsort.py"
Cohesion: 0.15
Nodes (12): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+4 more)

### Community 110 - "widget.py"
Cohesion: 0.15
Nodes (7): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_pick_button_nearest(), test_splash_mesh_half_disc()

### Community 111 - "test_ai_core.py"
Cohesion: 0.07
Nodes (27): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+19 more)

### Community 113 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 114 - "splatatlas_gpu.py"
Cohesion: 0.05
Nodes (28): vram_slots(), AtlasDraw, bytes_per_splat(), _ph(), unpack_rows(), _depth_mask(), _set(), pack_core() (+20 more)

### Community 117 - "SplatPickMixin"
Cohesion: 0.13
Nodes (3): _pick_band(), splat_ray_hits(), SplatPickMixin

### Community 118 - "_FakeAtlas"
Cohesion: 0.14
Nodes (7): _FakeAtlas, _make_vp(), _mirror_nodes(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_mirror_check_mode_never_throttles(), test_mirror_serves_primaries_and_refuses_secondaries_when_tight()

### Community 119 - "ChunkTextures"
Cohesion: 0.19
Nodes (5): ChunkTextures, _fail(), _inv_log(), _load_rgba(), _means_only()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.14
Nodes (11): Keymap, test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_global_keys_suppressed_while_popup_open(), test_meta_panel_key_bound(), test_q_is_pure_select_not_space() (+3 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (15): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+7 more)

### Community 124 - "sog_lod_select.py"
Cohesion: 0.14
Nodes (5): Binding, leaf_bounds(), level_counts(), select_levels(), Selection

### Community 125 - "_FakePlayer"
Cohesion: 0.12
Nodes (4): _FakeAudio, _FakePlayer, _FakeSink, _Sig

### Community 127 - "build"
Cohesion: 0.18
Nodes (11): env, name, runs-on, strategy, SKIP_ASSETS, os, target, build (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 129 - "AddTopicDialog"
Cohesion: 0.17
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 131 - "test_entity_meta.py"
Cohesion: 0.13
Nodes (9): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_html_export_payload_carries_meta(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_set_entity_meta_any_kind_and_undo() (+1 more)

### Community 132 - "TopicEntity"
Cohesion: 0.16
Nodes (5): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 133 - "stubglb.py"
Cohesion: 0.22
Nodes (6): ensure_plan_assets(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_atlas_gpu.py"
Cohesion: 0.21
Nodes (5): texel_runs(), _covered(), _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 139 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.40
Nodes (4): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles()

### Community 140 - "live_words"
Cohesion: 0.25
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.07
Nodes (50): boundary_radii(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest(), _counts() (+42 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "test_splat_render.py"
Cohesion: 0.12
Nodes (15): mk(), w(), _draw_cube(), _draw_splats(), scene(), cov(), px(), test_composite_fades_ao_over_coverage() (+7 more)

### Community 146 - "._rebuild"
Cohesion: 0.24
Nodes (4): display_name(), one_line(), shade_parent(), add_topic()

### Community 147 - "RefineStatus"
Cohesion: 0.20
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 150 - "diag_text_clear.py"
Cohesion: 0.08
Nodes (4): SpyDict, RelayoutUIMixin, test_clamp_cache_bytes(), test_dead_probe_degrades_to_none()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "tree2scene.py"
Cohesion: 0.08
Nodes (17): slugify(), box_scale(), message(), text_hexc(), text_size(), wrap(), build_state(), add() (+9 more)

### Community 154 - "test_tone_popup.py"
Cohesion: 0.23
Nodes (9): _fake_asset(), _select_asset(), test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(), test_keyboard_only_tone_edits_apply_as_one_step(), test_missing_tone_keys_read_neutral(), test_tone_apply_previews_cancels_and_persists(), test_tone_opens_for_splat_assets_too(), test_tone_panel_loads_neutral_and_reports() (+1 more)

### Community 155 - "scenefile.py"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_linux.sh script

### Community 157 - "lod_diag.py"
Cohesion: 0.08
Nodes (14): node(), apply_meta(), find_sibling_video(), load_meta(), SnapshotMixin, main(), _qapp(), run() (+6 more)

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 159 - "ship_assets"
Cohesion: 0.22
Nodes (9): ship_assets, on, push, workflow_dispatch, tags, default, description, type (+1 more)

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 162 - "GpuCache"
Cohesion: 0.18
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 163 - "bake.py"
Cohesion: 0.07
Nodes (13): bounds_from_parts(), is_bundle_path(), is_splat_file(), _as_list(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes() (+5 more)

### Community 164 - "FakeCtx"
Cohesion: 0.18
Nodes (3): FakeCtx, FakeTex, test_capacity_and_attr_rows_clamp_to_free_vram()

### Community 165 - "diag_scene_stall.py"
Cohesion: 0.39
Nodes (6): finish(), log(), ms(), _probe(), run(), traced_watch()

### Community 167 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 168 - "outline_data.py"
Cohesion: 0.14
Nodes (7): format_tc(), _bold(), count_label(), _dot_icon(), _icon(), row_visual(), topic_badge()

### Community 170 - "SnapshotOverlay"
Cohesion: 0.09
Nodes (3): OverlayState, _smooth(), SnapshotOverlay

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 173 - "math"
Cohesion: 0.13
Nodes (7): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent(), test_fan_layout_matches_spec_arc()

### Community 174 - "_Rig"
Cohesion: 0.18
Nodes (4): _Rig, test_walk_azimuth_wrap_recognises_same_orientation(), test_walk_glide_is_smooth_and_lands_exactly(), test_walk_without_overlay_still_animates_and_stops()

### Community 175 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 176 - "test_point_light_uniform_uses_the_light_row"
Cohesion: 0.20
Nodes (4): _PaintStub, _Prog, test_point_light_uniform_uses_the_light_row(), _Uniform

### Community 177 - "viewport.py"
Cohesion: 0.06
Nodes (20): main(), synth_payload(), main(), main(), look_at(), perspective(), trs(), cube_geometry() (+12 more)

### Community 179 - "SceneLibrary"
Cohesion: 0.05
Nodes (19): boot_fillers(), boot_links(), boot_topics(), ExportHtmlMixin, embed_images(), norm_key(), resolve_link(), runtime_from_document() (+11 more)

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 185 - "test_gpu_timer.py"
Cohesion: 0.36
Nodes (6): _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 186 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 187 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 188 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 190 - "ColorPopupMixin"
Cohesion: 0.18
Nodes (6): ColorPopupMixin, as_rgb01(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), test_hex_roundtrip()

### Community 192 - "test_splat_cull.py"
Cohesion: 0.11
Nodes (13): block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box() (+5 more)

### Community 194 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 195 - "sceneops.py"
Cohesion: 0.25
Nodes (3): fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip()

### Community 197 - "test_video_overlay.py"
Cohesion: 0.09
Nodes (19): _Frame, meta(), _mk(), _mk_player(), _state(), test_embedded_fade_seconds_win(), test_fade_in_reaches_one_then_play_event(), test_gate_play_end_to_end() (+11 more)

### Community 203 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 204 - "_StubVP"
Cohesion: 0.22
Nodes (3): _StubVP, test_pending_survives_toImage_temporary(), test_requires_a_video()

### Community 208 - "walk_pop_probe.py"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 212 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1896 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `PostFxMixin`, `OutlineMixin`, `pytest`, `test_entity_meta.py`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `test_undo_history.py`, `window.py`, `viewport_splats.py`, `test_fog_toggle.py`, `Gizmo`, `._bundle_refine`, `SplatAtlasMixin`, `PickMixin`, `WalkController`, `.__init__`, `test_asset_path_resolution.py`, `AssetMixin`, `normalize`, `test_pure_select.py`, `test_splat_refine.py`, `viewport.py`, `test_link_arrows.py`, `test_splat_bundle.py`, `OverlayMixin`, `test_relayout.py`, `test_asset_interactivity.py`, `test_splat_cull.py`, `.mouseMoveEvent`, `MetaMixin`, `RelayoutMixin`, `pathlib`, `_ema`, `test_image_attach.py`, `SplatUploadMixin`, `AssetJobMixin`, `test_video_seek.py`, `test_fillers.py`, `viewport_splat_refine.py`, `SplatMixin`, `.__init__`, `mb`, `HistoryMixin`, `SplatPickMixin`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 51 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 51 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `pytest` be split into smaller, more focused modules?**
  _Cohesion score 0.10114942528735632 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `AddTopicDialog`, `pytest`, `entities.py`, `VideoImportDialog`, `SceneNavHistory`, `test_monkeypaw_scene_outlines_by_assigned_text`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `test_fog_toggle.py`, `diag_text_clear.py`, `RelayoutTuningDialog`, `test_tone_popup.py`, `scenefile.py`, `lod_diag.py`, `fullscreen.py`, `.__init__`, `normalize`, `run`, `SceneLibrary`, `subscene.py`, `tone_vec`, `test_relayout.py`, `FakeViewport`, `test_walk_rise.py`, `ColorPopupMixin`, `ImageUIMixin`, `.__init__`, `test_free_zoom.py`, `pathlib`, `TransformAdapter`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `walk_pop_probe.py`, `._slide`, `test_scene_progress.py`, `.keyPressEvent`, `test_color_popup.py`, `test_fullscreen.py`, `ClippingDialog`, `TransformActionsMixin`, `test_splat_integration.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `entities.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10975609756097561 - nodes in this community are weakly interconnected._
- **Why does `AssetMixin` connect `AssetMixin` to `entity_meta.py`, `record_edit`, `AssetEntity`, `viewport_splats.py`, `viewport.py`, `test_scene_progress.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
# Graph Report - mindMapPython  (2026-12-24)

## Corpus Check
- 324 files · ~1,404,436 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 5377 nodes · 11361 edges · 237 communities (164 shown, 73 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 980 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2b3783fe`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_frame_selection.py
- test_image_plane.py
- math
- check_sao_mask.py
- TopicEntity
- MainWindow
- ActionsMixin
- build.py
- json
- GpuSplatSorter
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- trs
- FakeClient
- test_camera.py
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- math
- viewport_actions.py
- sys
- relayout.py
- SplatAtlasMixin
- distill.py
- fullscreen.py
- draw_command
- GalleryWindow
- numpy
- AudioBus
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- normalize
- TextPanel
- test_splat_atlas_mode.py
- AssetMixin
- test_splat_pick.py
- PaintMixin
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- run
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- test_subscene.py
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
- PoseHistory
- .open_scene
- test_asset_interactivity.py
- json
- test_image_store.py
- _FakeAtlas
- ImageUIMixin
- ImagePlaneDialog
- test_video_pipeline.py
- OrbitCamera
- OrbitCamera
- ImagePlaneMixin
- _ema
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- SplatUploadMixin
- GL
- pathlib
- test_triggers.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- SplatDecoder
- sog_lod_select.py
- TriggerEngine
- test_scene_progress.py
- pack.py
- RefineStatus
- test_snapshot.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SlotAtlas
- .__init__
- BinBuilder
- test_fullscreen.py
- os
- topicbox.py
- ClippingDialog
- triggers.py
- test_ai_core.py
- WalkController
- tree2scene.py
- _Ctx
- _VP
- HistoryMixin
- GpuDenseSorter
- test_html_export_walk.py
- stage
- test_entity_meta.py
- TransformActionsMixin
- Tween
- test_splat_integration.py
- test_gizmo.py
- _FakePlayer
- SplatMixin
- build
- mm-splat.js
- split_supported
- record_edit
- TriggersMixin
- test_trigger_ui.py
- stubglb.py
- test_stub_quarantine.py
- VideoImportDialog
- viewport_scene.py
- GizmoMixin
- SplatBundleMixin
- splatattr.py
- SnapshotOverlay
- steps
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- test_splat_render.py
- outliner.py
- lod_diag.py
- dialogs.py
- TonePopupMixin
- diag_text_clear.py
- test_distill_truncation.py
- entity_meta.py
- RelayoutTuningDialog
- TagChipList
- archive_scene_copy
- release.yml
- splatatlas_gpu.py
- test_distill_structure.py
- ship_assets
- test_corpus_schema.py
- entities.py
- GpuCache
- resolve_asset_nodes
- _spread_no_overlap
- boot_document
- .__init__
- test_asset_path_resolution.py
- splatsort_gpu.py
- test_keymap_contract.py
- OverlayState
- with
- test_pure_select.py
- history.py
- _Rig
- timecode.py
- EntityMetaDialog
- viewport.py
- test_video_import_qt.py
- SceneLibrary
- release
- test_architecture.py
- OverlayMixin
- tone_vec
- pytest
- FakeViewport
- test_visibility.py
- _AddHost
- TextPopupMixin
- test_color_popup.py
- VideoPlayer
- ActionsStub
- FakePlayer
- fade_table
- test_glinfo.py
- test_video_overlay.py
- FrameMixin
- .__init__
- ZonePreviewMixin
- TriggerDialog
- _StubAttachDialog
- test_splat_lod_cap_state_and_cancel
- _StubVP
- verify_shot.py
- stubglb.py
- search
- walk_pop_probe.py
- WindowEditMixin
- _FakeOverlayPlayer
- viewport_splats.py
- _VideoWorker
- test_splat_cull.py
- LinkHelperAdapter
- test_outliner_seek_stamp_is_orange_in_the_time_column
- _StubWin
- cube_geometry
- build_linux.sh script
- _Prog
- test_scene_update.py
- _A
- test_toggle_visibility_is_one_undo_step
- export_html.py
- make_icon.py
- diag_scene_stall.py
- RelayoutMixin
- .mouseMoveEvent
- AssetJobMixin
- ZoneAdapter
- test_free_zoom.py
- test_load_snapshot_flow
- main.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 115 edges
2. `Viewport` - 92 edges
3. `Viewer` - 54 edges
4. `AssetEntity` - 50 edges
5. `encode_scene()` - 50 edges
6. `SceneEntity` - 48 edges
7. `AssetError` - 43 edges
8. `OutlinePanel` - 42 edges
9. `TopicEntity` - 42 edges
10. `decode_scene()` - 41 edges

## Surprising Connections (you probably didn't know these)
- `test_set_entity_meta_any_kind_and_undo()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_entity_meta.py → src/mindmap/app/viewport.py
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_dialog_reset_restores_defaults()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py
- `test_dialog_sliders_live_apply()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py
- `test_viewport_action_returns_effective_planes()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (237 total, 73 thin omitted)

### Community 0 - "test_frame_selection.py"
Cohesion: 0.14
Nodes (7): _settle(), test_frame_huge_asset_clears_dolly_max(), test_frame_small_box_dips_under_dolly_min(), test_frame_topic_centres_and_records_pose(), test_legacy_focus_still_works(), _view_axes(), vp()

### Community 1 - "test_image_plane.py"
Cohesion: 0.14
Nodes (15): _png(), Stub, test_add_makes_named_single_plane(), test_broken_png_rejected_once_with_status(), test_delete_selected_routes_plane_kind(), test_file_stores_scene_relative_and_resolves(), test_norm_plane_is_total_and_clamped(), test_opacity_visible_setters_and_delete() (+7 more)

### Community 2 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "TopicEntity"
Cohesion: 0.05
Nodes (22): TopicEntity, TransformAdapter, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_compose_fold_delta_onto_absolute(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base() (+14 more)

### Community 5 - "MainWindow"
Cohesion: 0.08
Nodes (3): is_video_path(), MainWindow, test_is_video_and_analysis_dir()

### Community 7 - "build.py"
Cohesion: 0.17
Nodes (11): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+3 more)

### Community 8 - "json"
Cohesion: 0.21
Nodes (10): main(), repo_root(), parse_lod_meta(), _meta(), test_malformed_documents_raise_parse_errors(), test_missing_version_is_accepted_as_pre_versioning(), test_negative_offset_is_rejected(), test_out_of_range_file_index_is_rejected() (+2 more)

### Community 9 - "GpuSplatSorter"
Cohesion: 0.14
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (20): OutlineMixin, _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.13
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.05
Nodes (10): report(), step(), EntityPanelMixin, SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog() (+2 more)

### Community 16 - "trs"
Cohesion: 0.06
Nodes (16): _pick_band(), splat_ray_hits(), SplatPickMixin, _splat_world_aabb(), look_at(), perspective(), trs(), test_pick_select_and_move_asset() (+8 more)

### Community 17 - "FakeClient"
Cohesion: 0.09
Nodes (21): _clean_line(), find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match() (+13 more)

### Community 18 - "test_camera.py"
Cohesion: 0.22
Nodes (7): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_pan_vertical_clamped(), test_screen_space_pan_reaches_the_camera_up_axis(), test_set_state_roundtrip_from_saved_scene()

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.07
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "math"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 24 - "viewport_actions.py"
Cohesion: 0.10
Nodes (14): fillers_from_json(), fillers_to_json(), ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+6 more)

### Community 25 - "sys"
Cohesion: 0.06
Nodes (12): lod_converged(), main(), measure(), pct(), splats_settled(), _gray(), main(), ssim() (+4 more)

### Community 26 - "relayout.py"
Cohesion: 0.11
Nodes (14): build_tree(), _compact(), effective_times(), _forest(), link_graph(), _mean_radius(), order_children(), _overlap_hits() (+6 more)

### Community 27 - "SplatAtlasMixin"
Cohesion: 0.15
Nodes (3): resolve_mode(), SplatAtlasMixin, test_resolve_mode_precedence()

### Community 28 - "distill.py"
Cohesion: 0.07
Nodes (34): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline() (+26 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.07
Nodes (13): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT (+5 more)

### Community 30 - "draw_command"
Cohesion: 0.15
Nodes (12): unpack_rows(), draw_command(), test_normalize_relation_kind(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties() (+4 more)

### Community 32 - "numpy"
Cohesion: 0.05
Nodes (47): sphere_vertices(), _cull_pad(), _median_splat_radius(), separating_order(), _as_list(), resort_needed(), sort_depths(), sort_order() (+39 more)

### Community 33 - "AudioBus"
Cohesion: 0.09
Nodes (13): AudioBus, sound_disabled(), bus(), clip(), FakeAudio, test_ambient_same_request_is_ignored(), test_ambient_starts_looping_and_fades_in(), test_ambient_stop_and_missing_files() (+5 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (14): PickMixin, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored() (+6 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.19
Nodes (13): _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level(), test_bundle_broken_index_is_quarantined() (+5 more)

### Community 38 - "normalize"
Cohesion: 0.08
Nodes (22): _env_tune_runtime(), tune(), _annotation(), default_layout(), derive_uid(), entry_kind(), normalize(), scan() (+14 more)

### Community 40 - "test_splat_atlas_mode.py"
Cohesion: 0.12
Nodes (16): _clip(), FakeCtx, FakeTex, _make_vp(), _mirror_nodes(), _oracle(), _payload(), test_age_out_frees_anything_unplaced_stalls_ago() (+8 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.17
Nodes (24): splat_face_normal(), splat_ray_hit(), _disc(), _model(), _payload(), _project(), test_centred_splat_wins_inside_the_front_shell(), test_chunked_scan_matches_unchunked() (+16 more)

### Community 43 - "PaintMixin"
Cohesion: 0.05
Nodes (13): PaintMixin, test_lighted_asset_feeds_the_shared_light_pool(), _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer() (+5 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (17): load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (34): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible() (+26 more)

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
Nodes (27): load(), main(), crop(), naive_decode(), save_lossless(), decode_ref(), open_chunk(), _encode_expmap() (+19 more)

### Community 51 - "test_subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.13
Nodes (23): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_bundle_paths_are_recognised(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot() (+15 more)

### Community 53 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.11
Nodes (18): _picture_bytes(), add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner() (+10 more)

### Community 55 - "build_thoughtmap.py"
Cohesion: 0.11
Nodes (21): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+13 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.11
Nodes (15): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe(), test_export_walks_subscenes_and_seeds_missing() (+7 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (9): _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_ensure_attr_zero_fills_and_survives_failed_growth(), test_garbage_attr_rows_never_rasterize(), test_indirect_count_is_the_sort_survivor_count() (+1 more)

### Community 62 - "PoseHistory"
Cohesion: 0.20
Nodes (5): SceneMixin, PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_adapter_roundtrip(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "json"
Cohesion: 0.10
Nodes (26): decode_scene(), _dim_or_0(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), norm_plane(), _num_or_none() (+18 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 69 - "ImagePlaneDialog"
Cohesion: 0.13
Nodes (4): ImagePlaneDialog, ImagePlaneUIMixin, apply_meta(), load_meta()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (21): scene_filename(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+13 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "OrbitCamera"
Cohesion: 0.23
Nodes (6): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.07
Nodes (33): OutlinePanel, _asset(), _key(), _qt(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree() (+25 more)

### Community 81 - "pathlib"
Cohesion: 0.03
Nodes (45): _GlbJob, _load_payload_sync(), AssetError, file_sha1(), _has_draco(), load_payload(), Blocks, build_blocks() (+37 more)

### Community 82 - "test_triggers.py"
Cohesion: 0.12
Nodes (21): norm_triggers(), test_zone_select_rejects_non_zone_rule(), _engine_with(), _rule(), test_action_exception_is_logged_not_raised(), test_disabled_rule_and_action_errors(), test_event_matching_and_video_filter(), test_norm_bbox_and_path_shapes() (+13 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.10
Nodes (11): _ASR, _Chat, _minimal_state(), test_build_cmd_per_player(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_badges_knowledge_fields(), test_hover_hint_reports_seekable_once() (+3 more)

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
Cohesion: 0.14
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "SplatDecoder"
Cohesion: 0.13
Nodes (6): _fail(), _parse_ply_header(), SplatDecoder, ply_stats(), test_payload_not_ready_guard(), test_ply_incremental_matches_full()

### Community 92 - "sog_lod_select.py"
Cohesion: 0.07
Nodes (13): box_vertices(), DiagMixin, block_distances(), box_distance(), leaf_bounds(), level_counts(), select_levels(), Selection (+5 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.08
Nodes (17): Viewport, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_readd_of_loaded_asset_becomes_ready(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end() (+9 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "RefineStatus"
Cohesion: 0.23
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 98 - "test_snapshot.py"
Cohesion: 0.09
Nodes (9): _moved_camera(), _StubVP, test_apply_meta_animate_defers_pose_to_walk(), test_apply_meta_band_widens_for_out_of_band_pose(), test_apply_meta_restores_exact_pose(), test_build_meta_captures_full_state(), test_free_zoom_ordering_keeps_out_of_band_distance(), test_no_video_restores_camera_only() (+1 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "test_splat_sh_degree.py"
Cohesion: 0.12
Nodes (15): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_frozen_config_resolves_beside_launcher(), test_full_degree_packs_the_historic_layout() (+7 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.16
Nodes (8): SlotAtlas, test_free_of_unknown_key_is_a_no_op(), test_freed_ranges_merge_and_are_reused(), test_least_recently_used_record_is_evicted_when_full(), test_ranges_are_contiguous_and_disjoint(), test_records_used_this_frame_are_never_evicted(), test_same_key_keeps_its_range(), test_too_large_or_empty_requests_are_refused()

### Community 103 - ".__init__"
Cohesion: 0.14
Nodes (10): config_path(), _default_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes() (+2 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "os"
Cohesion: 0.23
Nodes (8): format_tc(), build_cmd(), find_player(), _kind(), launch(), _os_startfile(), win(), test_format_tc()

### Community 108 - "topicbox.py"
Cohesion: 0.17
Nodes (6): box_scale(), message(), text_hexc(), text_size(), wrap(), add()

### Community 110 - "triggers.py"
Cohesion: 0.24
Nodes (7): facing_angle_deg(), _norm_action(), _norm_bbox(), _norm_facing(), _norm_on(), _num(), _vec3()

### Community 111 - "test_ai_core.py"
Cohesion: 0.07
Nodes (28): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+20 more)

### Community 113 - "tree2scene.py"
Cohesion: 0.12
Nodes (11): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _topic(), _uid() (+3 more)

### Community 114 - "_Ctx"
Cohesion: 0.12
Nodes (4): _Buf, _Ctx, _Tex, _Vao

### Community 115 - "_VP"
Cohesion: 0.11
Nodes (5): _StubWalk, test_double_click_arms_rise_only_for_high_wall_pivots(), test_double_click_below_eye_arms_sink_mode(), test_double_click_falls_back_to_the_reverse_ray(), _VP

### Community 118 - "test_html_export_walk.py"
Cohesion: 0.17
Nodes (7): read_meta(), _js(), test_splat_payload_meta_carries_hard_bbox(), test_splat_pick_module_ports_app_constants(), test_viewer_glue_wires_walk_and_gesture(), test_walk_module_ports_app_constants(), _write_flat_ply()

### Community 120 - "test_entity_meta.py"
Cohesion: 0.13
Nodes (9): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_html_export_payload_carries_meta(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_set_entity_meta_any_kind_and_undo() (+1 more)

### Community 122 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.14
Nodes (14): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once() (+6 more)

### Community 124 - "test_gizmo.py"
Cohesion: 0.13
Nodes (19): make_gizmo(), ray_between(), test_auto_shrink_near_pivot(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_and_shrink_floor(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+11 more)

### Community 125 - "_FakePlayer"
Cohesion: 0.12
Nodes (4): _FakeAudio, _FakePlayer, _FakeSink, _Sig

### Community 127 - "build"
Cohesion: 0.18
Nodes (11): env, name, runs-on, strategy, SKIP_ASSETS, os, target, build (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 132 - "test_trigger_ui.py"
Cohesion: 0.15
Nodes (12): look_angles(), _zone_thick_data(), test_act_triggers_single_instance_and_scene_reload(), test_delete_key_removes_zone_and_rearms_engine(), test_look_angles_inverse_of_engine_convention(), test_outliner_lists_and_selects_zones(), test_zone_adapter_maps_center_and_size_in_place(), test_zone_select_adapter_and_engine_aliasing() (+4 more)

### Community 133 - "stubglb.py"
Cohesion: 0.22
Nodes (6): ensure_plan_assets(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.09
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "viewport_scene.py"
Cohesion: 0.26
Nodes (5): boot_fillers(), boot_links(), boot_topics(), test_fillers_codec_roundtrip(), scene()

### Community 139 - "splatattr.py"
Cohesion: 0.20
Nodes (5): attr_cpu(), _h16(), _ph(), test_attr_texture_matches_the_numpy_oracle(), test_kept_slots_and_sentinels_agree_with_the_pack()

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.07
Nodes (29): SplatRefineMixin, boundary_radii(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest() (+21 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "test_splat_render.py"
Cohesion: 0.17
Nodes (9): _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them(), test_streamed_upload_matches_the_oneshot_upload() (+1 more)

### Community 146 - "outliner.py"
Cohesion: 0.07
Nodes (16): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+8 more)

### Community 147 - "lod_diag.py"
Cohesion: 0.11
Nodes (12): node(), find_sibling_video(), SnapshotMixin, main(), _qapp(), run(), fail(), tick() (+4 more)

### Community 148 - "dialogs.py"
Cohesion: 0.11
Nodes (5): AddTopicDialog, AssetImportDialog, AttachImagesDialog, ColorPanel, QHBoxLayout_row()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "entity_meta.py"
Cohesion: 0.11
Nodes (9): MetaMixin, norm_lines(), read_documents(), read_notes(), read_tags(), resolve_doc(), write_documents(), write_notes() (+1 more)

### Community 155 - "archive_scene_copy"
Cohesion: 0.18
Nodes (6): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), test_archive_creates_v001_then_v002(), test_numbering_isolated_per_stem_and_robust()

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_mac.sh script

### Community 157 - "splatatlas_gpu.py"
Cohesion: 0.03
Nodes (33): vram_slots(), AtlasDraw, bytes_per_splat(), live_diff(), live_words(), SplatAtlasGpu, _sub(), texel_runs() (+25 more)

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 159 - "ship_assets"
Cohesion: 0.22
Nodes (9): ship_assets, on, push, workflow_dispatch, tags, default, description, type (+1 more)

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "entities.py"
Cohesion: 0.21
Nodes (19): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+11 more)

### Community 162 - "GpuCache"
Cohesion: 0.21
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 163 - "resolve_asset_nodes"
Cohesion: 0.16
Nodes (6): is_splat_file(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), test_is_splat_file()

### Community 164 - "_spread_no_overlap"
Cohesion: 0.24
Nodes (6): _spread_no_overlap(), _asset_extent(), default_label_width(), footprint(), _num(), test_dense_import_has_no_overlapping_footprints()

### Community 165 - "boot_document"
Cohesion: 0.29
Nodes (7): boot_document(), export_document_html(), test_boot_export_is_self_sustaining(), test_boot_payload_roundtrip_fields(), test_images_dedup_identical_bytes(), test_images_embedded_per_owner(), test_export_ships_walk_modules_and_help_lines()

### Community 167 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 169 - "test_keymap_contract.py"
Cohesion: 0.07
Nodes (20): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_f_frames_selection_legacy_fly_unbound(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch() (+12 more)

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 173 - "history.py"
Cohesion: 0.31
Nodes (3): _dig(), _fp(), _plane_fp()

### Community 174 - "_Rig"
Cohesion: 0.18
Nodes (4): _Rig, test_walk_azimuth_wrap_recognises_same_orientation(), test_walk_glide_is_smooth_and_lands_exactly(), test_walk_without_overlay_still_animates_and_stops()

### Community 175 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 176 - "EntityMetaDialog"
Cohesion: 0.16
Nodes (4): EntityMetaDialog, _split_tags(), _line(), norm_doc()

### Community 177 - "viewport.py"
Cohesion: 0.03
Nodes (28): main(), synth_payload(), main(), main(), build_meta(), default_fade_seconds(), load_rgba(), save_rgba_png() (+20 more)

### Community 179 - "SceneLibrary"
Cohesion: 0.16
Nodes (5): norm_key(), resolve_link(), runtime_from_document(), SceneLibrary, _build_meta()

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 184 - "tone_vec"
Cohesion: 0.23
Nodes (9): _fake_asset(), _select_asset(), test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(), test_keyboard_only_tone_edits_apply_as_one_step(), test_missing_tone_keys_read_neutral(), test_tone_apply_previews_cancels_and_persists(), test_tone_opens_for_splat_assets_too(), test_tone_panel_loads_neutral_and_reports() (+1 more)

### Community 185 - "pytest"
Cohesion: 0.13
Nodes (11): GpuTimer, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples(), test_cpu_cache_default_and_range() (+3 more)

### Community 187 - "test_visibility.py"
Cohesion: 0.11
Nodes (13): _asset(), _PaintStub, _PickStub, test_export_drops_hidden_topics_like_hidden_assets(), test_h_key_reaches_the_toggle_through_the_window(), test_hidden_entities_leave_light_and_label_pools(), test_hidden_topic_is_not_ray_pickable(), test_outliner_shows_hidden_topic_and_slashes_its_icon() (+5 more)

### Community 188 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 190 - "test_color_popup.py"
Cohesion: 0.07
Nodes (24): ColorPopupMixin, apply_attr(), _as_vec3(), find_entity(), as_rgb01(), component_colors(), rgb01_to_hex(), set_component_color() (+16 more)

### Community 192 - "ActionsStub"
Cohesion: 0.18
Nodes (3): ActionsStub, _Cam, _Gizmo

### Community 195 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 197 - "test_video_overlay.py"
Cohesion: 0.09
Nodes (20): _Frame, meta(), _mk(), _mk_player(), _state(), test_done_hooks_report_finished_vs_aborted(), test_embedded_fade_seconds_win(), test_fade_in_reaches_one_then_play_event() (+12 more)

### Community 199 - ".__init__"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 201 - "TriggerDialog"
Cohesion: 0.13
Nodes (8): _spin(), TriggerDialog, test_add_zone_rule_captures_camera_pose(), test_camera_poll_pushes_zone_vis(), test_duplicate_and_delete(), test_event_rule_video_filter_survives_apply(), test_form_apply_updates_bbox_and_rejects_bad_json(), test_selection_sets_preview_focus_and_close_clears()

### Community 204 - "_StubVP"
Cohesion: 0.22
Nodes (3): _StubVP, test_pending_survives_toImage_temporary(), test_requires_a_video()

### Community 207 - "search"
Cohesion: 0.40
Nodes (3): matches_tags(), _query_tokens(), search()

### Community 208 - "walk_pop_probe.py"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 211 - "viewport_splats.py"
Cohesion: 0.05
Nodes (25): atlas_mode(), block_priority(), _ready(), view_forward(), _ema(), _slim_key(), splat_cull_params(), aabb_visible() (+17 more)

### Community 213 - "test_splat_cull.py"
Cohesion: 0.10
Nodes (14): block_boxes(), block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box() (+6 more)

### Community 215 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 217 - "_StubWin"
Cohesion: 0.11
Nodes (7): _StubWin, test_load_snapshot_without_metadata(), test_menu_triggered_bool_is_not_a_path(), test_menu_triggered_bool_keeps_default_fade(), test_overlay_blocks_snapshot(), test_replay_close_keeps_fullscreen(), test_settle_arms_metadata_grab()

### Community 218 - "cube_geometry"
Cohesion: 0.20
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 222 - "test_scene_update.py"
Cohesion: 0.16
Nodes (7): _StubViewport, _StubWin, test_archive_never_saved_scene_returns_none(), test_menu_wires_ctrl_u(), test_update_archives_then_overwrites_and_shows_wheel(), test_update_never_saved_scene_prompts_save_first(), _wait_update()

### Community 229 - "test_toggle_visibility_is_one_undo_step"
Cohesion: 0.11
Nodes (5): read_visible(), write_visible(), _Host, test_toggle_visibility_needs_a_selection(), test_visibility_is_shared_scene_entity_behaviour()

### Community 231 - "export_html.py"
Cohesion: 0.13
Nodes (5): ExportHtmlMixin, runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider()

### Community 234 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 235 - "diag_scene_stall.py"
Cohesion: 0.24
Nodes (10): finish(), log(), mk(), w(), ms(), _probe(), run(), traced_watch() (+2 more)

### Community 236 - "RelayoutMixin"
Cohesion: 0.22
Nodes (3): RelayoutMixin, face_label_width(), measure()

### Community 244 - "test_free_zoom.py"
Cohesion: 0.38
Nodes (4): test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 249 - "main.py"
Cohesion: 0.08
Nodes (17): check(), _data_root(), export_cli(), gui(), _export_quit(), snap(), attempt(), done() (+9 more)

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 2069 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **73 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `TriggersMixin`, `TopicEntity`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `OutlinerDock`, `test_walk_mode.py`, `lod_diag.py`, `test_fog_toggle.py`, `TonePopupMixin`, `diag_text_clear.py`, `sys`, `archive_scene_copy`, `fullscreen.py`, `test_keymap_contract.py`, `run`, `test_video_import_qt.py`, `test_subscene.py`, `test_relayout.py`, `tone_vec`, `test_visibility.py`, `test_walk_rise.py`, `TextPopupMixin`, `test_color_popup.py`, `ImageUIMixin`, `ImagePlaneDialog`, `.__init__`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `walk_pop_probe.py`, `WindowEditMixin`, `test_triggers.py`, `test_scene_progress.py`, `test_scene_update.py`, `TransformActionsMixin`, `export_html.py`, `test_fullscreen.py`, `os`, `ClippingDialog`, `._slide`, `test_free_zoom.py`, `main.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Are the 57 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 57 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_frame_selection.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13725490196078433 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `test_scene_progress.py` to `test_frame_selection.py`, `test_image_plane.py`, `TopicEntity`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `viewport_splat_refine.py`, `window.py`, `trs`, `test_undo_history.py`, `test_fog_toggle.py`, `entity_meta.py`, `sys`, `SplatAtlasMixin`, `PickMixin`, `WalkController`, `normalize`, `test_asset_path_resolution.py`, `AssetMixin`, `PaintMixin`, `test_pure_select.py`, `test_splat_refine.py`, `viewport.py`, `test_link_arrows.py`, `test_splat_bundle.py`, `OverlayMixin`, `test_relayout.py`, `PoseHistory`, `test_asset_interactivity.py`, `FrameMixin`, `ZonePreviewMixin`, `ImagePlaneMixin`, `_ema`, `test_image_attach.py`, `SplatUploadMixin`, `test_splat_cull.py`, `test_video_seek.py`, `test_fillers.py`, `cube_geometry`, `sog_lod_select.py`, `.__init__`, `RelayoutMixin`, `.mouseMoveEvent`, `AssetJobMixin`, `HistoryMixin`, `test_entity_meta.py`, `test_splat_integration.py`, `SplatMixin`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Should `test_image_plane.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13846153846153847 - nodes in this community are weakly interconnected._
- **Why does `SplatAtlasGpu` connect `splatatlas_gpu.py` to `SlotAtlas`, `test_splat_atlas_mode.py`, `viewport_splats.py`, `SplatAtlasMixin`, `test_splat_attr.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
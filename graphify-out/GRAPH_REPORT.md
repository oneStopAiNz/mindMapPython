# Graph Report - mindMapPython  (2026-12-24)

## Corpus Check
- 325 files · ~1,405,124 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 5398 nodes · 11398 edges · 235 communities (171 shown, 64 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 983 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `19c8ca69`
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
- _StubWin
- GpuSplatSorter
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatPickMixin
- FakeClient
- test_camera.py
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- sog_lod.py
- viewport_actions.py
- json
- relayout.py
- SplatRefineMixin
- distill.py
- fullscreen.py
- GpuDenseSorter
- GalleryWindow
- widget.py
- AudioBus
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- viewport_splat_bundle.py
- TextPanel
- test_splat_atlas_mode.py
- AssetMixin
- test_splat_pick.py
- PaintMixin
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- game.py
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
- SubSceneMixin
- viewport_paint.py
- .open_scene
- sog_lod_tree.py
- json
- test_image_store.py
- test_entity_meta.py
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
- EntityMetaDialog
- GL
- glb.py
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
- viewport_splat_refine.py
- TriggerEngine
- test_scene_progress.py
- pack.py
- RefineStatus
- test_snapshot.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SlotAtlas
- viewport.py
- viewport_splats.py
- test_fullscreen.py
- os
- topicbox.py
- ClippingDialog
- triggers.py
- test_ai_core.py
- WalkController
- tree2scene.py
- export_html.py
- _VP
- HistoryMixin
- test_gl_context_discipline.py
- test_overlay_hardening.py
- TopicEntity
- OverlayMixin
- TransformActionsMixin
- Tween
- test_splat_integration.py
- test_gizmo.py
- _FakePlayer
- SplatMixin
- build
- mm-splat.js
- AddTopicDialog
- SplatAtlasMixin
- TriggersMixin
- build_thoughtmap.py
- stubglb.py
- test_stub_quarantine.py
- VideoImportDialog
- .write_scene
- GizmoMixin
- SplatBundleMixin
- glinfo.py
- SnapshotOverlay
- steps
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- test_splat_render.py
- outliner.py
- viewport_meta.py
- ColorPanel
- TonePopupMixin
- diag_text_clear.py
- test_distill_truncation.py
- entity_meta.py
- RelayoutTuningDialog
- _OutlineTree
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
- sample_positions
- .__init__
- test_asset_path_resolution.py
- separating_order
- Keymap
- TagChipList
- with
- test_pure_select.py
- VideoPlayer
- _Rig
- timecode.py
- TransformAdapter
- spec_constants.py
- test_video_import_qt.py
- SceneLibrary
- release
- test_architecture.py
- OverlayState
- tone_vec
- GpuTimer
- FakeViewport
- test_visibility.py
- _AddHost
- TextPopupMixin
- test_color_popup.py
- lod_diag.py
- hashlib
- FakePlayer
- PostFxMixin
- test_video_overlay.py
- FrameMixin
- .__init__
- TriggerDialog
- _StubAttachDialog
- .act_load_image_plane
- _StubVP
- pil
- splat_face_normal
- _compact
- walk_pop_probe.py
- WindowEditMixin
- _FakeOverlayPlayer
- test_pipeline.py
- test_splat_lod_bundles_config.py
- LinkHelperAdapter
- make_sog_lod_fixture.py
- test_outliner_seek_stamp_is_orange_in_the_time_column
- leaves
- test_monkeypaw_scene_outlines_by_assigned_text
- cube_geometry
- snap
- test_scene_update.py
- build_mac.sh script
- _A
- htmlexport/__init__.py
- make_icon.py
- diag_scene_stall.py
- RelayoutMixin
- .mouseMoveEvent
- ZoneAdapter
- test_free_zoom.py
- main.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 115 edges
2. `Viewport` - 93 edges
3. `Viewer` - 54 edges
4. `AssetEntity` - 51 edges
5. `encode_scene()` - 50 edges
6. `SceneEntity` - 48 edges
7. `TopicEntity` - 44 edges
8. `AssetError` - 43 edges
9. `OutlinePanel` - 42 edges
10. `decode_scene()` - 41 edges

## Surprising Connections (you probably didn't know these)
- `test_topic_badge_text()` --calls--> `topic_badge()`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/outline_data.py
- `test_set_entity_meta_any_kind_and_undo()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_entity_meta.py → src/mindmap/app/viewport.py
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_dialog_reset_restores_defaults()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py
- `test_dialog_sliders_live_apply()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (235 total, 64 thin omitted)

### Community 0 - "test_frame_selection.py"
Cohesion: 0.14
Nodes (7): _settle(), test_frame_huge_asset_clears_dolly_max(), test_frame_small_box_dips_under_dolly_min(), test_frame_topic_centres_and_records_pose(), test_legacy_focus_still_works(), _view_axes(), vp()

### Community 1 - "test_image_plane.py"
Cohesion: 0.05
Nodes (23): ActionsStub, _Buf, _Cam, _Ctx, _Gizmo, _png(), _Prog, Stub (+15 more)

### Community 2 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "TopicEntity"
Cohesion: 0.07
Nodes (19): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_compose_fold_delta_onto_absolute(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool() (+11 more)

### Community 7 - "build.py"
Cohesion: 0.15
Nodes (11): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+3 more)

### Community 8 - "_StubWin"
Cohesion: 0.09
Nodes (8): _StubWin, test_load_snapshot_flow(), test_load_snapshot_without_metadata(), test_menu_triggered_bool_is_not_a_path(), test_menu_triggered_bool_keeps_default_fade(), test_overlay_blocks_snapshot(), test_replay_close_keeps_fullscreen(), test_settle_arms_metadata_grab()

### Community 9 - "GpuSplatSorter"
Cohesion: 0.05
Nodes (21): attr_cpu(), _h16(), GpuSplatSorter, _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program() (+13 more)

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
Cohesion: 0.06
Nodes (10): report(), step(), EntityPanelMixin, ImagePlaneUIMixin, SceneOpenMixin, _action_labels(), controls_html(), install_menus() (+2 more)

### Community 16 - "SplatPickMixin"
Cohesion: 0.12
Nodes (3): _pick_band(), splat_ray_hits(), SplatPickMixin

### Community 17 - "FakeClient"
Cohesion: 0.09
Nodes (22): _clean_line(), find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match() (+14 more)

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
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "sog_lod.py"
Cohesion: 0.08
Nodes (15): ChunkTextures, decode_ref(), _expmap_unit(), _fail(), _inv_log(), _load_rgba(), make_payload(), merge_payloads() (+7 more)

### Community 24 - "viewport_actions.py"
Cohesion: 0.08
Nodes (19): fillers_from_json(), fillers_to_json(), ground_plane_hit(), place_at_marker(), PoseHistory, resolve_place(), tour_step(), test_fillers_codec_roundtrip() (+11 more)

### Community 25 - "json"
Cohesion: 0.08
Nodes (5): main(), repo_root(), load_meta(), save_rgba_png(), write_basic_subscene()

### Community 26 - "relayout.py"
Cohesion: 0.13
Nodes (12): build_tree(), effective_times(), _forest(), _hue(), link_graph(), _num(), order_children(), plan() (+4 more)

### Community 28 - "distill.py"
Cohesion: 0.07
Nodes (32): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline() (+24 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "GpuDenseSorter"
Cohesion: 0.07
Nodes (16): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _barrier(), _probe_barrier(), test_garbage_attr_rows_never_rasterize(), _ctx430() (+8 more)

### Community 32 - "widget.py"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 33 - "AudioBus"
Cohesion: 0.09
Nodes (13): AudioBus, sound_disabled(), bus(), clip(), FakeAudio, test_ambient_same_request_is_ignored(), test_ambient_starts_looping_and_fades_in(), test_ambient_stop_and_missing_files() (+5 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (14): PickMixin, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored() (+6 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.13
Nodes (18): main(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level() (+10 more)

### Community 38 - "viewport_splat_bundle.py"
Cohesion: 0.11
Nodes (6): _Bundle, _cull_pad(), _median_splat_radius(), Blocks, build_blocks(), LodIndex

### Community 40 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.25
Nodes (18): splat_ray_hit(), _model(), _payload(), _project(), test_centred_splat_wins_inside_the_front_shell(), test_chunked_scan_matches_unchunked(), test_faint_front_floater_does_not_steal_the_click(), test_grazing_needle_yields_to_the_splat_under_the_cursor() (+10 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (20): load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_is_splat_file(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values() (+12 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (34): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible() (+26 more)

### Community 47 - "game.py"
Cohesion: 0.16
Nodes (5): ColorPopupMixin, apply_attr(), _as_vec3(), find_entity(), as_rgb01()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.07
Nodes (30): AssetError, open_chunk(), parse_lod_meta(), _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres() (+22 more)

### Community 51 - "test_subscene.py"
Cohesion: 0.12
Nodes (11): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+3 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.13
Nodes (23): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_bundle_paths_are_recognised(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot() (+15 more)

### Community 53 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.10
Nodes (19): add_tag(), delete_image(), image_path(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags() (+11 more)

### Community 55 - "build_thoughtmap.py"
Cohesion: 0.08
Nodes (15): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run() (+7 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (24): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+16 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "SubSceneMixin"
Cohesion: 0.12
Nodes (7): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 62 - "viewport_paint.py"
Cohesion: 0.20
Nodes (8): _link_payloads(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 64 - "sog_lod_tree.py"
Cohesion: 0.18
Nodes (9): _fail(), _int(), Leaf, load_lod_index(), walk(), SliceRef, _vec3(), lod_level_stats() (+1 more)

### Community 65 - "json"
Cohesion: 0.10
Nodes (26): decode_scene(), _dim_or_0(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), norm_plane(), _num_or_none() (+18 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 67 - "test_entity_meta.py"
Cohesion: 0.12
Nodes (10): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_html_export_payload_carries_meta(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_plan_survives_full_codec_and_decodes_meta() (+2 more)

### Community 68 - "ImageUIMixin"
Cohesion: 0.10
Nodes (6): AttachImagesDialog, ImageUIMixin, images_dir(), is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.07
Nodes (23): scene_filename(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+15 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "OrbitCamera"
Cohesion: 0.21
Nodes (7): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.12
Nodes (24): OutlinePanel, _key(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_camera_group_nests_the_image_plane(), test_clicking_a_row_selects_through_the_viewport(), test_columns_are_user_resizable() (+16 more)

### Community 79 - "EntityMetaDialog"
Cohesion: 0.17
Nodes (3): EntityMetaDialog, _split_tags(), norm_doc()

### Community 81 - "glb.py"
Cohesion: 0.07
Nodes (13): AssetJobMixin, _GlbJob, _load_payload_sync(), file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest() (+5 more)

### Community 82 - "test_triggers.py"
Cohesion: 0.13
Nodes (21): norm_triggers(), test_zone_select_rejects_non_zone_rule(), _engine_with(), _rule(), test_action_exception_is_logged_not_raised(), test_disabled_rule_and_action_errors(), test_event_matching_and_video_filter(), test_norm_bbox_and_path_shapes() (+13 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.10
Nodes (10): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_badges_knowledge_fields(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps() (+2 more)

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
Cohesion: 0.12
Nodes (14): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+6 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "SplatDecoder"
Cohesion: 0.13
Nodes (4): _fail(), _parse_ply_header(), SplatDecoder, ply_stats()

### Community 92 - "viewport_splat_refine.py"
Cohesion: 0.05
Nodes (21): Binding, box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_boxes(), block_distances(), block_priority() (+13 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.06
Nodes (21): Viewport, test_adapter_roundtrip(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads() (+13 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "RefineStatus"
Cohesion: 0.20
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
Nodes (16): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_frozen_config_resolves_beside_launcher(), test_full_degree_packs_the_historic_layout() (+8 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.16
Nodes (8): SlotAtlas, test_free_of_unknown_key_is_a_no_op(), test_freed_ranges_merge_and_are_reused(), test_least_recently_used_record_is_evicted_when_full(), test_ranges_are_contiguous_and_disjoint(), test_records_used_this_frame_are_never_evicted(), test_same_key_keeps_its_range(), test_too_large_or_empty_requests_are_refused()

### Community 103 - "viewport.py"
Cohesion: 0.10
Nodes (11): SplatUploadMixin, config_path(), _default_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles() (+3 more)

### Community 105 - "viewport_splats.py"
Cohesion: 0.06
Nodes (25): atlas_mode(), _ema(), _slim_key(), splat_cull_params(), atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint() (+17 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "os"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 108 - "topicbox.py"
Cohesion: 0.17
Nodes (6): box_scale(), message(), text_hexc(), text_size(), wrap(), add()

### Community 110 - "triggers.py"
Cohesion: 0.24
Nodes (7): facing_angle_deg(), _norm_action(), _norm_bbox(), _norm_facing(), _norm_on(), _num(), _vec3()

### Community 111 - "test_ai_core.py"
Cohesion: 0.07
Nodes (27): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), _candidates() (+19 more)

### Community 113 - "tree2scene.py"
Cohesion: 0.12
Nodes (9): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _uid(), _y() (+1 more)

### Community 114 - "export_html.py"
Cohesion: 0.13
Nodes (5): ExportHtmlMixin, runtime_from_viewport(), export_viewport_html(), _viewport_payload_provider(), test_provider_skips_bundle_summary()

### Community 115 - "_VP"
Cohesion: 0.11
Nodes (5): _StubWalk, test_double_click_arms_rise_only_for_high_wall_pivots(), test_double_click_below_eye_arms_sink_mode(), test_double_click_falls_back_to_the_reverse_ray(), _VP

### Community 116 - "HistoryMixin"
Cohesion: 0.12
Nodes (5): _dig(), _fp(), HistoryMixin, _plane_fp(), wrapper()

### Community 117 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 118 - "test_overlay_hardening.py"
Cohesion: 0.12
Nodes (7): _boom_factory(), _BoomVP, _spec_excludes(), test_replay_settle_reports_a_false_start(), test_replay_settle_survives_a_raising_viewport(), test_spec_keeps_qtmultimedia_bundled(), test_start_failure_leaves_no_armed_overlay()

### Community 122 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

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

### Community 129 - "AddTopicDialog"
Cohesion: 0.15
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 132 - "build_thoughtmap.py"
Cohesion: 0.25
Nodes (10): die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec(), main(), topic_message() (+2 more)

### Community 133 - "stubglb.py"
Cohesion: 0.16
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.07
Nodes (5): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 136 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 139 - "glinfo.py"
Cohesion: 0.21
Nodes (5): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib()

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.08
Nodes (50): boundary_radii(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest(), _counts() (+42 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "test_splat_render.py"
Cohesion: 0.16
Nodes (10): _draw_cube(), _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them() (+2 more)

### Community 146 - "outliner.py"
Cohesion: 0.12
Nodes (12): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+4 more)

### Community 148 - "ColorPanel"
Cohesion: 0.21
Nodes (3): ColorPanel, test_color_panel_asset_mode_hides_the_box_row(), test_color_panel_rows_are_independent()

### Community 150 - "diag_text_clear.py"
Cohesion: 0.08
Nodes (4): SpyDict, RelayoutUIMixin, test_clamp_cache_bytes(), test_dead_probe_degrades_to_none()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "entity_meta.py"
Cohesion: 0.12
Nodes (10): _topic(), _line(), norm_lines(), read_documents(), read_notes(), read_tags(), resolve_doc(), write_documents() (+2 more)

### Community 154 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 155 - "archive_scene_copy"
Cohesion: 0.19
Nodes (6): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), test_archive_creates_v001_then_v002(), test_numbering_isolated_per_stem_and_robust()

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_linux.sh script

### Community 157 - "splatatlas_gpu.py"
Cohesion: 0.04
Nodes (32): vram_slots(), AtlasDraw, bytes_per_splat(), live_diff(), live_words(), SplatAtlasGpu, _sub(), texel_runs() (+24 more)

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
Cohesion: 0.18
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 163 - "resolve_asset_nodes"
Cohesion: 0.08
Nodes (8): is_bundle_path(), is_splat_file(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), BinBuilder, bake_bundle_payload()

### Community 164 - "_spread_no_overlap"
Cohesion: 0.25
Nodes (5): _spread_no_overlap(), _asset_extent(), default_label_width(), footprint(), test_dense_import_has_no_overlapping_footprints()

### Community 165 - "sample_positions"
Cohesion: 0.18
Nodes (7): decode_slices(), _means_only(), sample_positions(), test_sample_positions_defaults_to_the_whole_level0_set(), test_sample_positions_is_deterministic(), test_sample_positions_matches_the_decoded_level0_centers(), test_sample_positions_random_subset_within_budget()

### Community 167 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 168 - "separating_order"
Cohesion: 0.26
Nodes (7): separating_order(), _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 169 - "Keymap"
Cohesion: 0.08
Nodes (19): Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_f_frames_selection_legacy_fly_unbound(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+11 more)

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 174 - "_Rig"
Cohesion: 0.15
Nodes (5): test_stop_overlay_before_the_timer_exists(), _Rig, test_walk_azimuth_wrap_recognises_same_orientation(), test_walk_glide_is_smooth_and_lands_exactly(), test_walk_without_overlay_still_animates_and_stops()

### Community 175 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 177 - "spec_constants.py"
Cohesion: 0.06
Nodes (24): main(), synth_payload(), main(), main(), _splat_world_aabb(), look_at(), mb(), perspective() (+16 more)

### Community 178 - "test_video_import_qt.py"
Cohesion: 0.25
Nodes (3): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir()

### Community 179 - "SceneLibrary"
Cohesion: 0.16
Nodes (5): norm_key(), resolve_link(), SceneLibrary, _build_meta(), export_runtime_html()

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 184 - "tone_vec"
Cohesion: 0.22
Nodes (10): tone_vec(), _fake_asset(), _select_asset(), test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(), test_keyboard_only_tone_edits_apply_as_one_step(), test_missing_tone_keys_read_neutral(), test_tone_apply_previews_cancels_and_persists(), test_tone_opens_for_splat_assets_too() (+2 more)

### Community 185 - "GpuTimer"
Cohesion: 0.10
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 186 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 187 - "test_visibility.py"
Cohesion: 0.07
Nodes (17): read_visible(), _asset(), _Host, _PaintStub, _PickStub, test_export_drops_hidden_topics_like_hidden_assets(), test_h_key_reaches_the_toggle_through_the_window(), test_hidden_entities_leave_light_and_label_pools() (+9 more)

### Community 188 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 190 - "test_color_popup.py"
Cohesion: 0.12
Nodes (17): component_colors(), rgb01_to_hex(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently() (+9 more)

### Community 191 - "lod_diag.py"
Cohesion: 0.08
Nodes (14): build_meta(), default_fade_seconds(), find_sibling_video(), SnapshotMixin, unique_dest(), main(), _qapp(), run() (+6 more)

### Community 197 - "test_video_overlay.py"
Cohesion: 0.09
Nodes (20): _Frame, meta(), _mk(), _mk_player(), _state(), test_done_hooks_report_finished_vs_aborted(), test_embedded_fade_seconds_win(), test_fade_in_reaches_one_then_play_event() (+12 more)

### Community 199 - ".__init__"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 201 - "TriggerDialog"
Cohesion: 0.06
Nodes (22): look_angles(), _spin(), TriggerDialog, _zone_thick_data(), ZonePreviewMixin, test_act_triggers_single_instance_and_scene_reload(), test_add_zone_rule_captures_camera_pose(), test_camera_poll_pushes_zone_vis() (+14 more)

### Community 204 - "_StubVP"
Cohesion: 0.22
Nodes (3): _StubVP, test_pending_survives_toImage_temporary(), test_requires_a_video()

### Community 205 - "pil"
Cohesion: 0.09
Nodes (7): _gray(), main(), ssim(), main(), verdict(), main(), settle()

### Community 206 - "splat_face_normal"
Cohesion: 0.28
Nodes (6): splat_face_normal(), _disc(), test_face_normal_follows_the_quat_and_the_node_transform(), test_face_normal_is_the_thin_axis_of_a_flat_disc(), test_face_normal_rejects_blob_needle_and_missing_rows(), test_pick_splat_queues_camera_side_normal()

### Community 207 - "_compact"
Cohesion: 0.33
Nodes (4): _compact(), _mean_radius(), _overlap_hits(), _pack()

### Community 208 - "walk_pop_probe.py"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 211 - "test_pipeline.py"
Cohesion: 0.08
Nodes (22): block_cull_boxes(), aabb_visible(), bounds_from_parts(), frustum_planes(), run(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility() (+14 more)

### Community 212 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 214 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (6): load(), main(), crop(), node(), naive_decode(), save_lossless()

### Community 215 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 216 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 217 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.40
Nodes (4): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles()

### Community 218 - "cube_geometry"
Cohesion: 0.20
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 219 - "snap"
Cohesion: 1.00
Nodes (3): snap(), attempt(), done()

### Community 222 - "test_scene_update.py"
Cohesion: 0.16
Nodes (7): _StubViewport, _StubWin, test_archive_never_saved_scene_returns_none(), test_menu_wires_ctrl_u(), test_update_archives_then_overwrites_and_shows_wheel(), test_update_never_saved_scene_prompts_save_first(), _wait_update()

### Community 231 - "htmlexport/__init__.py"
Cohesion: 0.11
Nodes (13): boot_fillers(), boot_links(), boot_topics(), SceneMixin, runtime_from_document(), boot_document(), export_document_html(), test_boot_export_is_self_sustaining() (+5 more)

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
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 249 - "main.py"
Cohesion: 0.06
Nodes (29): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), sync_splat_lod_cap() (+21 more)

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 2082 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **64 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `test_frame_selection.py`, `test_image_plane.py`, `SplatAtlasMixin`, `TopicEntity`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `test_undo_history.py`, `window.py`, `SplatPickMixin`, `viewport_meta.py`, `test_fog_toggle.py`, `SplatRefineMixin`, `PickMixin`, `test_asset_path_resolution.py`, `AssetMixin`, `PaintMixin`, `test_pure_select.py`, `test_splat_refine.py`, `test_link_arrows.py`, `test_splat_bundle.py`, `test_relayout.py`, `test_entity_meta.py`, `PostFxMixin`, `FrameMixin`, `ImagePlaneMixin`, `TriggerDialog`, `_ema`, `test_image_attach.py`, `glb.py`, `test_pipeline.py`, `test_video_seek.py`, `test_fillers.py`, `cube_geometry`, `viewport_splat_refine.py`, `.prime_look`, `.speed_step`, `viewport.py`, `htmlexport/__init__.py`, `RelayoutMixin`, `.mouseMoveEvent`, `HistoryMixin`, `TopicEntity`, `OverlayMixin`, `main.py`, `test_splat_integration.py`, `SplatMixin`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 57 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 57 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_frame_selection.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13725490196078433 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `AddTopicDialog`, `TriggersMixin`, `TopicEntity`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `OutlinerDock`, `test_walk_mode.py`, `test_fog_toggle.py`, `TonePopupMixin`, `diag_text_clear.py`, `archive_scene_copy`, `fullscreen.py`, `Keymap`, `game.py`, `TransformAdapter`, `test_video_import_qt.py`, `build_thoughtmap.py`, `test_relayout.py`, `tone_vec`, `FakeViewport`, `test_visibility.py`, `test_walk_rise.py`, `SubSceneMixin`, `TextPopupMixin`, `lod_diag.py`, `test_color_popup.py`, `ImageUIMixin`, `.__init__`, `TriggerDialog`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `walk_pop_probe.py`, `WindowEditMixin`, `test_triggers.py`, `test_monkeypaw_scene_outlines_by_assigned_text`, `test_scene_progress.py`, `test_scene_update.py`, `TransformActionsMixin`, `test_fullscreen.py`, `export_html.py`, `test_free_zoom.py`, `main.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `test_image_plane.py` be split into smaller, more focused modules?**
  _Cohesion score 0.053185271770894216 - nodes in this community are weakly interconnected._
- **Why does `SceneEntity` connect `SceneEntity` to `entities.py`, `TopicEntity`, `AssetEntity`, `TopicEntity`, `entity_meta.py`, `test_visibility.py`?**
  _High betweenness centrality (0.028) - this node is a cross-community bridge._
# Graph Report - mindMapPython  (2026-12-23)

## Corpus Check
- 320 files · ~1,399,325 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 5291 nodes · 11207 edges · 234 communities (171 shown, 63 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 973 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2b3783fe`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sog_lod_tree.py
- test_image_plane.py
- TransformAdapter
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- build.py
- glb.py
- trs
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- viewport_splat_pick.py
- FakeClient
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- math
- test_sceneops_sao.py
- pil
- relayout.py
- GpuTimer
- distill.py
- fullscreen.py
- GpuDenseSorter
- GalleryWindow
- entity_meta.py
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
- pathlib
- PoseHistory
- test_asset_interactivity.py
- json
- test_image_store.py
- build_plan
- ImageUIMixin
- ImagePlaneDialog
- test_video_pipeline.py
- OrbitCamera
- test_free_zoom.py
- ImagePlaneMixin
- _ema
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- SplatUploadMixin
- GL
- ChunkTextures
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
- test_gl_context_discipline.py
- test_fullscreen.py
- SplatAtlasGpu
- TopicEntity
- ClippingDialog
- ollama.py
- test_ai_core.py
- WalkController
- test_relayout_tuning.py
- _Ctx
- _VP
- HistoryMixin
- snapshot.py
- test_html_export_walk.py
- AssetError
- test_entity_meta.py
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- .write_scene
- _FakePlayer
- SplatMixin
- build
- mm-splat.js
- AssetImportDialog
- record_edit
- TriggersMixin
- test_trigger_ui.py
- stubglb.py
- test_stub_quarantine.py
- VideoImportDialog
- ._bundle_refine
- GizmoMixin
- SplatBundleMixin
- salvage_json
- SnapshotOverlay
- steps
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- test_splat_render.py
- outliner.py
- lod_diag.py
- ColorPanel
- TonePopupMixin
- diag_text_clear.py
- test_distill_truncation.py
- _topic
- RelayoutTuningDialog
- TagChipList
- scenefile.py
- release.yml
- splatatlas_gpu.py
- test_distill_structure.py
- ship_assets
- test_corpus_schema.py
- SplatAtlasMixin
- GpuCache
- BinBuilder
- test_splat_atlas_gpu.py
- subtitles.py
- .__init__
- test_asset_path_resolution.py
- _OutlineTree
- history.py
- OverlayState
- with
- test_pure_select.py
- sog_lod_blocks.py
- _Rig
- timecode.py
- EntityMetaDialog
- viewport.py
- test_video_import_qt.py
- htmlexport/__init__.py
- release
- test_architecture.py
- OverlayMixin
- tone_vec
- test_splat_lod_bundles_config.py
- FakeViewport
- _FakeAtlas
- _AddHost
- TextPopupMixin
- component_colors
- VideoPlayer
- ActionsStub
- FakePlayer
- game.py
- test_pending_frame_owns_its_bytes
- test_video_overlay.py
- _mk
- .__init__
- ZonePreviewMixin
- TriggerDialog
- _StubAttachDialog
- make_sog_lod_fixture.py
- _StubVP
- build_mac.sh script
- scene_json.py
- bench_splat_fps.py
- walk_pop_probe.py
- WindowEditMixin
- _FakeOverlayPlayer
- time
- _VideoWorker
- videojump.py
- place_at_marker
- live_words
- SceneMixin
- search
- _Prog
- _Prog
- w
- leaves
- test_monkeypaw_scene_outlines_by_assigned_text
- RelayoutUIMixin
- _A
- AddTopicDialog
- test_outliner_seek_stamp_is_orange_in_the_time_column
- ExportHtmlMixin
- _viewport_payload_provider

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 115 edges
2. `Viewport` - 91 edges
3. `Viewer` - 54 edges
4. `encode_scene()` - 48 edges
5. `AssetEntity` - 48 edges
6. `SceneEntity` - 45 edges
7. `AssetError` - 43 edges
8. `OutlinePanel` - 41 edges
9. `decode_scene()` - 40 edges
10. `TopicEntity` - 40 edges

## Surprising Connections (you probably didn't know these)
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_topic_badge_text()` --calls--> `topic_badge()`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/outline_data.py
- `test_act_triggers_single_instance_and_scene_reload()` --uses--> `TriggerDialog`  [INFERRED]
  tests/unit/test_trigger_ui.py → src/mindmap/app/trigger_ui.py
- `test_set_entity_meta_any_kind_and_undo()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_entity_meta.py → src/mindmap/app/viewport.py
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (234 total, 63 thin omitted)

### Community 0 - "sog_lod_tree.py"
Cohesion: 0.16
Nodes (15): _fail(), _int(), Leaf, parse_lod_meta(), walk(), SliceRef, _vec3(), _meta() (+7 more)

### Community 1 - "test_image_plane.py"
Cohesion: 0.15
Nodes (14): _png(), Stub, test_add_makes_named_single_plane(), test_broken_png_rejected_once_with_status(), test_delete_selected_routes_plane_kind(), test_file_stores_scene_relative_and_resolves(), test_opacity_visible_setters_and_delete(), test_paint_hook_matches_the_overlay_and_skips_hidden() (+6 more)

### Community 2 - "TransformAdapter"
Cohesion: 0.13
Nodes (8): TransformAdapter, test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_t_popup_applies_to_topic_too(), test_t_popup_apply_bakes_absolute_and_adds_up(), test_t_popup_sliders_preview_live_in_viewport(), test_t_shortcut_edits_asset_text(), test_c_popup_on_asset_stays_a_colour_popup()

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.14
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "build.py"
Cohesion: 0.11
Nodes (16): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+8 more)

### Community 8 - "glb.py"
Cohesion: 0.10
Nodes (7): AssetJobMixin, _GlbJob, _load_payload_sync(), file_sha1(), _has_draco(), load_payload(), test_stub_glb_is_quarantined_as_stub()

### Community 9 - "trs"
Cohesion: 0.05
Nodes (33): main(), synth_payload(), main(), _splat_world_aabb(), look_at(), trs(), GpuSplatSorter, resort_needed() (+25 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (20): OutlineMixin, _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.07
Nodes (15): AssetEntity, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_entities_share_the_abstract_base(), test_lighted_asset_feeds_the_shared_light_pool() (+7 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.05
Nodes (15): report(), step(), finish(), log(), ms(), _probe(), run(), traced_watch() (+7 more)

### Community 16 - "viewport_splat_pick.py"
Cohesion: 0.10
Nodes (4): _pick_band(), splat_ray_hits(), SplatPickMixin, ctx()

### Community 17 - "FakeClient"
Cohesion: 0.15
Nodes (13): find(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated(), test_find_single_foreign_name_is_taken(), test_pipeline_auto_detects_subtitles(), test_pipeline_explicit_bad_subtitles_raise() (+5 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.15
Nodes (12): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+4 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (3): Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.12
Nodes (13): Client, ModelMissing, OllamaError, ServerDown, transport(), test_cancel_between_units(), test_chat_json_retries_when_server_rejects_think(), transport() (+5 more)

### Community 23 - "math"
Cohesion: 0.05
Nodes (34): rotmat(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), make_gizmo(), ray_between() (+26 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 25 - "pil"
Cohesion: 0.10
Nodes (11): _gray(), main(), ssim(), build(), _glow(), main(), _node(), _rounded_tile() (+3 more)

### Community 26 - "relayout.py"
Cohesion: 0.05
Nodes (31): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _spread_no_overlap(), _uid() (+23 more)

### Community 27 - "GpuTimer"
Cohesion: 0.09
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): fill_notes(), clamp_words(), _clean(), format_candidates(), _is_placeholder(), map_topics(), normalize_relation_kind(), _real_title() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "GpuDenseSorter"
Cohesion: 0.10
Nodes (12): _ph(), unpack_rows(), GpuDenseSorter, _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties() (+4 more)

### Community 32 - "entity_meta.py"
Cohesion: 0.09
Nodes (11): MetaMixin, _annotation(), _line(), norm_lines(), read_documents(), read_notes(), read_tags(), resolve_doc() (+3 more)

### Community 33 - "AudioBus"
Cohesion: 0.09
Nodes (13): AudioBus, sound_disabled(), bus(), clip(), FakeAudio, test_ambient_same_request_is_ignored(), test_ambient_starts_looping_and_fades_in(), test_ambient_stop_and_missing_files() (+5 more)

### Community 35 - "PickMixin"
Cohesion: 0.06
Nodes (16): PickMixin, LinkHelperAdapter, ZoneAdapter, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat() (+8 more)

### Community 36 - "WalkController"
Cohesion: 0.08
Nodes (3): key(), _ready(), WalkController

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.08
Nodes (27): check(), _data_root(), gui(), _export_quit(), snap(), attempt(), done(), main() (+19 more)

### Community 38 - "normalize"
Cohesion: 0.08
Nodes (21): _env_tune_runtime(), export_cli(), tune(), default_layout(), derive_uid(), entry_kind(), normalize(), scan() (+13 more)

### Community 40 - "test_splat_atlas_mode.py"
Cohesion: 0.09
Nodes (20): fade_table(), _clip(), _FA, FakeCtx, FakeTex, _make_vp(), _mirror_nodes(), _oracle() (+12 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.14
Nodes (26): splat_face_normal(), splat_ray_hit(), qrot_wxyz(), _disc(), _model(), _payload(), _project(), test_centred_splat_wins_inside_the_front_shell() (+18 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (19): load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored() (+11 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (33): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_failed_record_does_not_block_later_requests() (+25 more)

### Community 47 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.12
Nodes (18): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+10 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.08
Nodes (22): decode_ref(), open_chunk(), _encode_expmap(), full(), index(), ref(), test_bounds_contain_the_centres(), test_cache_returns_the_same_chunk_object() (+14 more)

### Community 51 - "test_subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.13
Nodes (23): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_bundle_paths_are_recognised(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot() (+15 more)

### Community 53 - "textgeom.py"
Cohesion: 0.05
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.13
Nodes (17): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+9 more)

### Community 55 - "build_thoughtmap.py"
Cohesion: 0.25
Nodes (10): die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec(), main(), topic_message() (+2 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.12
Nodes (24): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+16 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.10
Nodes (18): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+10 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (11): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+3 more)

### Community 61 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (15): attr_cpu(), _h16(), visible_mask(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program() (+7 more)

### Community 62 - "pathlib"
Cohesion: 0.11
Nodes (5): is_bundle_path(), embed_images(), _picture_bytes(), lod_level_stats(), stats()

### Community 63 - "PoseHistory"
Cohesion: 0.27
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.20
Nodes (5): test_asset_delete_and_duplicate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads()

### Community 65 - "json"
Cohesion: 0.08
Nodes (29): main(), repo_root(), decode_scene(), _dim_or_0(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01() (+21 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 67 - "build_plan"
Cohesion: 0.10
Nodes (12): build_outline(), build_plan(), distill(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline(), _plan_is_weak() (+4 more)

### Community 69 - "ImagePlaneDialog"
Cohesion: 0.14
Nodes (4): ImagePlaneDialog, ImagePlaneUIMixin, apply_meta(), load_meta()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (21): scene_filename(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+13 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "test_free_zoom.py"
Cohesion: 0.20
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.12
Nodes (24): OutlinePanel, _key(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_camera_group_nests_the_image_plane(), test_clicking_a_row_selects_through_the_viewport(), test_columns_are_user_resizable() (+16 more)

### Community 81 - "ChunkTextures"
Cohesion: 0.19
Nodes (5): ChunkTextures, _expmap_unit(), _fail(), _load_rgba(), _normalize_quat()

### Community 82 - "test_triggers.py"
Cohesion: 0.09
Nodes (28): facing_angle_deg(), _norm_action(), _norm_bbox(), _norm_facing(), _norm_on(), norm_triggers(), _num(), _vec3() (+20 more)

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
Cohesion: 0.09
Nodes (13): fillers_from_json(), fillers_to_json(), _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop() (+5 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "run"
Cohesion: 0.13
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "SplatDecoder"
Cohesion: 0.13
Nodes (4): _fail(), _parse_ply_header(), SplatDecoder, ply_stats()

### Community 92 - "sog_lod_select.py"
Cohesion: 0.04
Nodes (23): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), atlas_mode(), block_boxes(), block_cull_boxes(), block_distances() (+15 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.07
Nodes (17): Viewport, test_empty_fillers_regenerate(), vpa(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state() (+9 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "RefineStatus"
Cohesion: 0.23
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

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
Cohesion: 0.13
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_frozen_config_resolves_beside_launcher(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+7 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.20
Nodes (8): SlotAtlas, test_free_of_unknown_key_is_a_no_op(), test_freed_ranges_merge_and_are_reused(), test_least_recently_used_record_is_evicted_when_full(), test_ranges_are_contiguous_and_disjoint(), test_records_used_this_frame_are_never_evicted(), test_same_key_keeps_its_range(), test_too_large_or_empty_requests_are_refused()

### Community 103 - ".__init__"
Cohesion: 0.14
Nodes (10): config_path(), _default_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes() (+2 more)

### Community 105 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.10
Nodes (11): settle(), test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled() (+3 more)

### Community 107 - "SplatAtlasGpu"
Cohesion: 0.08
Nodes (5): SplatAtlasGpu, _sub(), texel_runs(), test_records_round_trip_through_their_slots(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 108 - "TopicEntity"
Cohesion: 0.19
Nodes (4): TopicEntity, test_entities_are_dict_compatible(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 110 - "ollama.py"
Cohesion: 0.15
Nodes (8): base_url(), _http_hint(), is_asr_model(), pick_chat(), _rank_asr(), _size_of(), test_pick_chat_skips_asr_and_embeddings(), test_rank_asr_prefers_large()

### Community 111 - "test_ai_core.py"
Cohesion: 0.10
Nodes (20): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+12 more)

### Community 113 - "test_relayout_tuning.py"
Cohesion: 0.20
Nodes (11): _edit_actions(), _open_dlg(), pos_of(), test_auto_off_release_does_not_move(), test_dialog_rearrange_leaves_camera_put(), test_menu_entry_opens_single_instance(), test_rearrange_consumes_tuning(), test_reset_and_shuffle() (+3 more)

### Community 114 - "_Ctx"
Cohesion: 0.12
Nodes (4): _Buf, _Ctx, _Tex, _Vao

### Community 115 - "_VP"
Cohesion: 0.10
Nodes (5): test_replay_close_keeps_fullscreen(), _StubWalk, test_double_click_arms_rise_only_for_high_wall_pivots(), test_double_click_below_eye_arms_sink_mode(), _VP

### Community 117 - "snapshot.py"
Cohesion: 0.12
Nodes (5): build_meta(), default_fade_seconds(), load_rgba(), save_rgba_png(), unique_dest()

### Community 118 - "test_html_export_walk.py"
Cohesion: 0.19
Nodes (6): _js(), test_splat_payload_meta_carries_hard_bbox(), test_splat_pick_module_ports_app_constants(), test_viewer_glue_wires_walk_and_gesture(), test_walk_module_ports_app_constants(), _write_flat_ply()

### Community 119 - "AssetError"
Cohesion: 0.08
Nodes (18): AssetError, decode_slices(), _inv_log(), make_payload(), _means_only(), merge_payloads(), sample_positions(), load_lod_index() (+10 more)

### Community 120 - "test_entity_meta.py"
Cohesion: 0.13
Nodes (9): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_html_export_payload_carries_meta(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_set_entity_meta_any_kind_and_undo() (+1 more)

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.05
Nodes (27): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+19 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.09
Nodes (16): _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once() (+8 more)

### Community 124 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 125 - "_FakePlayer"
Cohesion: 0.12
Nodes (4): _FakeAudio, _FakePlayer, _FakeSink, _Sig

### Community 126 - "SplatMixin"
Cohesion: 0.05
Nodes (11): _ema(), _slim_key(), splat_cull_params(), splat_fit_scale(), SplatMixin, atlas_probe(), atlas_rpx(), perrec_rpx() (+3 more)

### Community 127 - "build"
Cohesion: 0.18
Nodes (11): env, name, runs-on, strategy, SKIP_ASSETS, os, target, build (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 129 - "AssetImportDialog"
Cohesion: 0.25
Nodes (4): is_video_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_is_video_and_analysis_dir()

### Community 132 - "test_trigger_ui.py"
Cohesion: 0.15
Nodes (12): _zone_thick_data(), test_act_triggers_single_instance_and_scene_reload(), test_delete_key_removes_zone_and_rearms_engine(), test_look_angles_inverse_of_engine_convention(), test_outliner_lists_and_selects_zones(), test_zone_adapter_maps_center_and_size_in_place(), test_zone_select_adapter_and_engine_aliasing(), test_zone_selection_survives_undo_restore() (+4 more)

### Community 133 - "stubglb.py"
Cohesion: 0.18
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 138 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 139 - "salvage_json"
Cohesion: 0.18
Nodes (9): _candidates(), DistillError, _repair_truncation(), salvage_json(), test_salvage_json_fenced_and_prose(), test_salvage_json_plain(), test_salvage_json_prefers_balanced_object(), test_salvage_json_raises_on_garbage() (+1 more)

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.06
Nodes (58): boundary_radii(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest(), separating_order() (+50 more)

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
Cohesion: 0.11
Nodes (12): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+4 more)

### Community 147 - "lod_diag.py"
Cohesion: 0.11
Nodes (12): node(), find_sibling_video(), SnapshotMixin, main(), _qapp(), run(), fail(), tick() (+4 more)

### Community 150 - "diag_text_clear.py"
Cohesion: 0.10
Nodes (3): SpyDict, test_clamp_cache_bytes(), test_dead_probe_degrades_to_none()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "_topic"
Cohesion: 0.17
Nodes (7): box_scale(), message(), text_hexc(), text_size(), wrap(), add(), _topic()

### Community 155 - "scenefile.py"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_linux.sh script

### Community 157 - "splatatlas_gpu.py"
Cohesion: 0.04
Nodes (21): _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots(), AtlasDraw, bytes_per_splat(), _depth_mask() (+13 more)

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 159 - "ship_assets"
Cohesion: 0.22
Nodes (9): ship_assets, on, push, workflow_dispatch, tags, default, description, type (+1 more)

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "SplatAtlasMixin"
Cohesion: 0.15
Nodes (3): resolve_mode(), SplatAtlasMixin, test_resolve_mode_precedence()

### Community 162 - "GpuCache"
Cohesion: 0.11
Nodes (11): GpuCache, FakeGpu, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction() (+3 more)

### Community 163 - "BinBuilder"
Cohesion: 0.10
Nodes (7): is_splat_file(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), BinBuilder, test_is_splat_file()

### Community 164 - "test_splat_atlas_gpu.py"
Cohesion: 0.11
Nodes (10): _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), _payload(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full() (+2 more)

### Community 165 - "subtitles.py"
Cohesion: 0.19
Nodes (8): _clean_line(), load(), parse_text(), _seconds(), test_parse_dedupes_consecutive_identical_cues(), test_parse_empty_on_garbage(), test_parse_srt_numbering_comma_millis_and_dashes(), test_parse_vtt_cues_times_and_junk_stripping()

### Community 167 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 168 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 169 - "history.py"
Cohesion: 0.40
Nodes (3): _dig(), _fp(), _plane_fp()

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 173 - "sog_lod_blocks.py"
Cohesion: 0.27
Nodes (3): Blocks, build_blocks(), LodIndex

### Community 174 - "_Rig"
Cohesion: 0.18
Nodes (4): _Rig, test_walk_azimuth_wrap_recognises_same_orientation(), test_walk_glide_is_smooth_and_lands_exactly(), test_walk_without_overlay_still_animates_and_stops()

### Community 175 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 176 - "EntityMetaDialog"
Cohesion: 0.18
Nodes (3): EntityMetaDialog, _split_tags(), norm_doc()

### Community 177 - "viewport.py"
Cohesion: 0.04
Nodes (17): main(), PostFxMixin, RelayoutMixin, style_dict(), clamp_cache_bytes(), mb(), anchor_to_control(), arrow() (+9 more)

### Community 179 - "htmlexport/__init__.py"
Cohesion: 0.07
Nodes (19): boot_fillers(), boot_links(), boot_topics(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary (+11 more)

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 184 - "tone_vec"
Cohesion: 0.22
Nodes (11): tone_vec(), test_adapter_roundtrip(), _fake_asset(), _select_asset(), test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(), test_keyboard_only_tone_edits_apply_as_one_step(), test_missing_tone_keys_read_neutral(), test_tone_apply_previews_cancels_and_persists() (+3 more)

### Community 185 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 186 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 188 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 190 - "component_colors"
Cohesion: 0.15
Nodes (15): component_colors(), set_component_color(), _PaintStub, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_asset_mode_hides_the_box_row(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+7 more)

### Community 192 - "ActionsStub"
Cohesion: 0.18
Nodes (3): ActionsStub, _Cam, _Gizmo

### Community 195 - "game.py"
Cohesion: 0.31
Nodes (4): apply_attr(), _as_vec3(), find_entity(), as_rgb01()

### Community 197 - "test_video_overlay.py"
Cohesion: 0.19
Nodes (9): meta(), _mk_player(), _state(), test_fade_in_reaches_one_then_play_event(), test_media_end_and_fade_out_to_done(), test_player_error_routes_to_callback(), test_player_primes_frame_zero_on_load(), test_player_wiring_and_end_of_media() (+1 more)

### Community 198 - "_mk"
Cohesion: 0.12
Nodes (10): _Frame, _mk(), test_done_hooks_report_finished_vs_aborted(), test_embedded_fade_seconds_win(), test_gate_play_end_to_end(), test_legacy_zero_fade_floors_to_default(), test_loading_timeout_fallback(), test_stop_overlay_is_idempotent() (+2 more)

### Community 199 - ".__init__"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 201 - "TriggerDialog"
Cohesion: 0.12
Nodes (9): look_angles(), _spin(), TriggerDialog, test_add_zone_rule_captures_camera_pose(), test_camera_poll_pushes_zone_vis(), test_duplicate_and_delete(), test_event_rule_video_filter_survives_apply(), test_form_apply_updates_bbox_and_rejects_bad_json() (+1 more)

### Community 203 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 204 - "_StubVP"
Cohesion: 0.22
Nodes (3): _StubVP, test_pending_survives_toImage_temporary(), test_requires_a_video()

### Community 206 - "scene_json.py"
Cohesion: 0.21
Nodes (3): ColorPopupMixin, rgb01_to_hex(), test_saved_scene_keeps_the_applied_overrides()

### Community 207 - "bench_splat_fps.py"
Cohesion: 0.29
Nodes (5): lod_converged(), main(), measure(), pct(), splats_settled()

### Community 208 - "walk_pop_probe.py"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 211 - "time"
Cohesion: 0.06
Nodes (23): aabb_visible(), bounds_from_parts(), frustum_planes(), perspective(), main(), _Rec, run(), home_mvp() (+15 more)

### Community 213 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 214 - "place_at_marker"
Cohesion: 0.29
Nodes (4): place_at_marker(), resolve_place(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk()

### Community 215 - "live_words"
Cohesion: 0.29
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 218 - "search"
Cohesion: 0.40
Nodes (3): matches_tags(), _query_tokens(), search()

### Community 222 - "w"
Cohesion: 0.50
Nodes (4): mk(), w(), cov(), px()

### Community 223 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 224 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.40
Nodes (4): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles()

### Community 228 - "AddTopicDialog"
Cohesion: 0.15
Nodes (4): AddTopicDialog, AssetImportDialog, AttachImagesDialog, QHBoxLayout_row()

### Community 229 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 2026 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **63 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `AssetImportDialog`, `TransformAdapter`, `TriggersMixin`, `test_trigger_ui.py`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `OutlinerDock`, `test_walk_mode.py`, `lod_diag.py`, `test_fog_toggle.py`, `TonePopupMixin`, `RelayoutTuningDialog`, `scenefile.py`, `fullscreen.py`, `test_html_export_bundle.py`, `run`, `test_video_import_qt.py`, `test_subscene.py`, `test_relayout.py`, `tone_vec`, `ProgressOverlay`, `FakeViewport`, `test_walk_rise.py`, `TextPopupMixin`, `component_colors`, `ImageUIMixin`, `ImagePlaneDialog`, `.__init__`, `test_free_zoom.py`, `test_clipping.py`, `test_image_attach.py`, `scene_json.py`, `bench_splat_fps.py`, `walk_pop_probe.py`, `WindowEditMixin`, `test_outliner.py`, `test_triggers.py`, `test_scene_progress.py`, `test_monkeypaw_scene_outlines_by_assigned_text`, `RelayoutUIMixin`, `ExportHtmlMixin`, `test_fullscreen.py`, `ClippingDialog`, `._slide`, `test_relayout_tuning.py`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 57 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 57 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_image_plane.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14666666666666667 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `test_scene_progress.py` to `test_image_plane.py`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `glb.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `._bundle_refine`, `AssetEntity`, `test_undo_history.py`, `window.py`, `viewport_splat_pick.py`, `OrbitCamera`, `test_fog_toggle.py`, `entity_meta.py`, `SplatAtlasMixin`, `GpuCache`, `PickMixin`, `WalkController`, `normalize`, `test_asset_path_resolution.py`, `AssetMixin`, `PaintMixin`, `test_pure_select.py`, `test_splat_refine.py`, `viewport.py`, `test_link_arrows.py`, `test_splat_bundle.py`, `OverlayMixin`, `test_relayout.py`, `PoseHistory`, `test_asset_interactivity.py`, `ZonePreviewMixin`, `ImagePlaneMixin`, `_ema`, `test_free_zoom.py`, `test_image_attach.py`, `SplatUploadMixin`, `time`, `test_video_seek.py`, `test_fillers.py`, `SceneMixin`, `sog_lod_select.py`, `.__init__`, `test_relayout_tuning.py`, `HistoryMixin`, `test_entity_meta.py`, `test_splat_integration.py`, `SplatMixin`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Should `TransformAdapter` be split into smaller, more focused modules?**
  _Cohesion score 0.1286549707602339 - nodes in this community are weakly interconnected._
- **Why does `SplatDecoder` connect `SplatDecoder` to `test_splat_decode.py`, `time`, `AssetError`, `SplatMixin`, `pathlib`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
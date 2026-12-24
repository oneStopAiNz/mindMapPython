# Graph Report - mindMapPython  (2026-12-24)

## Corpus Check
- 341 files · ~1,447,239 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 5680 nodes · 12065 edges · 233 communities (155 shown, 78 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 1062 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `acd085d7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_frame_selection.py
- test_image_plane.py
- math
- check_sao_mask.py
- LodTrack
- MainWindow
- ActionsMixin
- TopicEntity
- GpuSplatSorter
- ._bundle_refine
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- spec_constants.py
- FakeClient
- test_camera.py
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- GpuDenseSorter
- test_sceneops_sao.py
- outliner.py
- relayout.py
- test_splat_attr.py
- distill.py
- fullscreen.py
- test_splat_decode.py
- GalleryWindow
- sog_lod_tree.py
- AudioBus
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- sort_depths
- TextPanel
- test_splat_atlas_mode.py
- AssetMixin
- test_splat_pick.py
- sample_positions
- Viewer
- viewport_lod_osd.py
- test_splat_refine.py
- SubSceneMixin
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- _StubWin
- test_splat_bundle.py
- textgeom.py
- images.py
- run
- test_relayout.py
- test_html_export.py
- ProgressOverlay
- test_walk_rise.py
- asr.py
- mb
- viewport.py
- AssetError
- SplatDecoder
- json
- test_image_store.py
- test_gl_context_discipline.py
- ImageUIMixin
- record_edit
- test_video_pipeline.py
- OrbitCamera
- shutil
- ImagePlaneMixin
- SplatLodMixin
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- entity_meta.py
- GL
- splatattr.py
- test_triggers.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- test_lod_osd.py
- separating_order
- TriggerEngine
- test_scene_progress.py
- pack.py
- RefineStatus
- test_pick_splat_overlap.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SlotAtlas
- viewport.py
- SplatGpu
- test_fullscreen.py
- test_asset_entity_handles_numpy_bbox_fields
- TagChipList
- ClippingDialog
- time
- test_ai_core.py
- WalkController
- _topic
- menubar.py
- HistoryMixin
- StochRenderer
- _BoomVP
- pytest
- OverlayMixin
- TransformActionsMixin
- Tween
- test_splat_integration.py
- SplatAtlasMixin
- _FakePlayer
- osd_image
- build
- mm-splat.js
- AddTopicDialog
- GpuTimer
- TriggersMixin
- PoseHistory
- test_stub_quarantine.py
- VideoImportDialog
- bundle
- GizmoMixin
- SplatBundleMixin
- place_at_marker
- SnapshotOverlay
- steps
- numpy
- test_walk_mode.py
- OutlinerDock
- ZoneAdapter
- verify_shot.py
- triggers.py
- ColorPanel
- SplatMixin
- test_entity_meta.py
- test_distill_truncation.py
- _dig
- RelayoutTuningDialog
- test_asset_interactivity.py
- archive_scene_copy
- release.yml
- SplatAtlasGpu
- test_distill_structure.py
- ship_assets
- test_corpus_schema.py
- entities.py
- GpuCache
- bake.py
- LinkHelperAdapter
- .__init__
- test_asset_path_resolution.py
- VideoPlayer
- Keymap
- leaves
- with
- test_pure_select.py
- app/audio.py
- test_splat_atlas_gpu.py
- videojump.py
- FrameMixin
- test_free_zoom.py
- AssetJobMixin
- _Rig
- release
- test_architecture.py
- OverlayState
- TonePopupMixin
- topic_message
- htmlexport/__init__.py
- test_visibility.py
- _FakeSlotAtlas
- TextPopupMixin
- test_color_popup.py
- SpyDict
- _StubVP
- FakePlayer
- LodOsdMixin
- test_splat_perf_policy.py
- test_video_overlay.py
- build_linux.sh script
- .__init__
- test_lighted_asset_feeds_the_shared_light_pool
- TriggerDialog
- _StubAttachDialog
- build_thoughtmap.py
- make_sog_lod_fixture.py
- write_stub
- FakeCtx
- walk_pop_probe.py
- WindowEditMixin
- _FakeOverlayPlayer
- fade_table
- _StubVP
- pack_sh
- _Rec
- diag_scene_stall.py
- hashlib
- video_overlay.py
- TransformAdapter
- .toggle_visible
- _FakeAtlas
- snapshot.py
- test_splat_lod_bundles_config.py
- test_video_import_qt.py
- lod_diag.py
- make_icon.py
- test_splat_atlas_mode.py
- resolve_mode
- _Cam
- test_glinfo.py
- test_capacity_and_attr_rows_clamp_to_free_vram
- pathlib
- manifest.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 125 edges
2. `Viewport` - 102 edges
3. `Viewer` - 54 edges
4. `AssetEntity` - 50 edges
5. `encode_scene()` - 50 edges
6. `SceneEntity` - 48 edges
7. `TopicEntity` - 45 edges
8. `OrbitCamera` - 42 edges
9. `AssetError` - 42 edges
10. `OutlinePanel` - 42 edges

## Surprising Connections (you probably didn't know these)
- `test_block_priority_favors_centre_over_edge_and_behind()` --calls--> `block_priority()`  [INFERRED]
  tests/unit/test_splat_refine.py → src/mindmap/app/splat_lod_geom.py
- `test_fixture_has_one_block_per_leaf_with_matching_counts()` --calls--> `load_lod_index()`  [INFERRED]
  tests/unit/test_splat_refine.py → src/mindmap/assets/sog_lod_tree.py
- `test_delete_topic_undo_restores_links_and_selection()` --uses--> `TopicEntity`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/entities.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (233 total, 78 thin omitted)

### Community 0 - "test_frame_selection.py"
Cohesion: 0.15
Nodes (7): _settle(), test_frame_huge_asset_clears_dolly_max(), test_frame_keeps_whole_box_inside_the_frustum(), test_frame_small_box_dips_under_dolly_min(), test_frame_topic_centres_and_records_pose(), test_legacy_focus_still_works(), _view_axes()

### Community 1 - "test_image_plane.py"
Cohesion: 0.05
Nodes (24): __getitem__(), ActionsStub, _Buf, _Cam, _Ctx, _Gizmo, _png(), _Prog (+16 more)

### Community 2 - "math"
Cohesion: 0.04
Nodes (35): naive_decode(), rotmat(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), make_gizmo() (+27 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "LodTrack"
Cohesion: 0.12
Nodes (10): load_capture(), LodTrack, _now_ms(), recordings_dir(), stamp_name(), test_load_rejects_other_json(), test_track_camera_interp_and_index(), test_track_flag_events_and_sample_cap() (+2 more)

### Community 7 - "TopicEntity"
Cohesion: 0.08
Nodes (11): boot_fillers(), boot_links(), boot_topics(), SceneMixin, TopicEntity, fillers_from_json(), fillers_to_json(), test_text_offset_and_rotation_move_shared_label_for_both_kinds() (+3 more)

### Community 8 - "GpuSplatSorter"
Cohesion: 0.13
Nodes (7): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 9 - "._bundle_refine"
Cohesion: 0.05
Nodes (16): block_cull_boxes(), block_distances(), block_priority(), _ready(), view_forward(), SplatRefineMixin, box_distance(), leaf_bounds() (+8 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (20): OutlineMixin, _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.15
Nodes (4): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_light_defaults_off_and_text_key(), test_entities_share_the_abstract_base()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.04
Nodes (8): report(), step(), EntityPanelMixin, ImagePlaneUIMixin, SceneOpenMixin, TriggerUIMixin, RelayoutUIMixin, settle()

### Community 16 - "spec_constants.py"
Cohesion: 0.03
Nodes (31): main(), synth_payload(), main(), main(), _pick_band(), splat_ray_hits(), SplatPickMixin, look_at() (+23 more)

### Community 17 - "FakeClient"
Cohesion: 0.09
Nodes (21): _clean_line(), find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match() (+13 more)

### Community 18 - "test_camera.py"
Cohesion: 0.18
Nodes (10): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+2 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 21 - "Client"
Cohesion: 0.07
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "GpuDenseSorter"
Cohesion: 0.14
Nodes (14): unpack_rows(), GpuDenseSorter, draw_command(), test_normalize_relation_kind(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 25 - "outliner.py"
Cohesion: 0.07
Nodes (17): format_tc(), _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual() (+9 more)

### Community 26 - "relayout.py"
Cohesion: 0.05
Nodes (32): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _spread_no_overlap(), _uid() (+24 more)

### Community 27 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (10): _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_ensure_attr_zero_fills_and_survives_failed_growth(), test_garbage_attr_rows_never_rasterize(), test_indirect_count_is_the_sort_survivor_count() (+2 more)

### Community 28 - "distill.py"
Cohesion: 0.08
Nodes (30): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline() (+22 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "test_splat_decode.py"
Cohesion: 0.15
Nodes (18): load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+10 more)

### Community 32 - "sog_lod_tree.py"
Cohesion: 0.12
Nodes (14): Blocks, build_blocks(), _fail(), _int(), Leaf, load_lod_index(), LodIndex, parse_lod_meta() (+6 more)

### Community 33 - "AudioBus"
Cohesion: 0.11
Nodes (12): AudioBus, bus(), clip(), FakeAudio, test_ambient_same_request_is_ignored(), test_ambient_starts_looping_and_fades_in(), test_ambient_stop_and_missing_files(), test_ambient_swap_crossfades_and_frees_old() (+4 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.13
Nodes (18): main(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level() (+10 more)

### Community 38 - "sort_depths"
Cohesion: 0.13
Nodes (14): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_gpu_sort_matches_cpu_oracle_semantics(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 40 - "test_splat_atlas_mode.py"
Cohesion: 0.29
Nodes (6): _make_vp(), _mirror_nodes(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_mirror_check_mode_never_throttles(), test_mirror_serves_primaries_and_refuses_secondaries_when_tight()

### Community 42 - "test_splat_pick.py"
Cohesion: 0.06
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "sample_positions"
Cohesion: 0.08
Nodes (17): ChunkTextures, decode_slices(), _expmap_unit(), _fail(), _inv_log(), _load_rgba(), make_payload(), _means_only() (+9 more)

### Community 45 - "viewport_lod_osd.py"
Cohesion: 0.13
Nodes (11): _bundle_facts(), bundle_lines(), _bundle_name(), flags_for_snap(), _fmt_b(), _fmt_n(), _hist_list(), _hist_str() (+3 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.06
Nodes (40): block_boxes(), ref(), bundle(), test_blend_partner_keys_survive_cancellation(), test_cancelled_keeps_drawn_records(), test_superseded_decode_requests_are_cancelled(), _drive(), _open() (+32 more)

### Community 47 - "SubSceneMixin"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.05
Nodes (34): mk(), w(), settle(), _face(), _FakeMouseEvent, y(), _lk3(), _screen_ray() (+26 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.07
Nodes (29): decode_ref(), open_chunk(), _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres(), test_cache_returns_the_same_chunk_object() (+21 more)

### Community 51 - "_StubWin"
Cohesion: 0.07
Nodes (15): _moved_camera(), _StubWin, test_apply_meta_animate_defers_pose_to_walk(), test_apply_meta_band_widens_for_out_of_band_pose(), test_apply_meta_restores_exact_pose(), test_build_meta_captures_full_state(), test_load_snapshot_flow(), test_load_snapshot_without_metadata() (+7 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.13
Nodes (23): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_bundle_paths_are_recognised(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot() (+15 more)

### Community 53 - "textgeom.py"
Cohesion: 0.05
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.10
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 55 - "run"
Cohesion: 0.06
Nodes (20): gpu_state(), main(), pct(), _write_cfg(), all_assets_resolved(), build_entries(), FrameSampler, main() (+12 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.06
Nodes (33): export_cli(), boot_document(), export_document_html(), export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta() (+25 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "mb"
Cohesion: 0.04
Nodes (12): paint_eye_path(), path_geometry(), box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), PaintMixin, mb() (+4 more)

### Community 62 - "viewport.py"
Cohesion: 0.05
Nodes (24): SplatUploadMixin, _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3() (+16 more)

### Community 63 - "AssetError"
Cohesion: 0.10
Nodes (11): _GlbJob, _load_payload_sync(), AssetError, file_sha1(), _has_draco(), load_payload(), _bbox_and_percentiles(), bake_bundle_payload() (+3 more)

### Community 64 - "SplatDecoder"
Cohesion: 0.10
Nodes (8): _fail(), qmul_wxyz(), qrot_wxyz(), _sigmoid(), _parse_ply_header(), SplatDecoder, ply_stats(), test_payload_not_ready_guard()

### Community 65 - "json"
Cohesion: 0.07
Nodes (29): main(), repo_root(), decode_scene(), _dim_or_0(), dump_scene(), encode_scene(), _euler(), link_helper() (+21 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 67 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.07
Nodes (24): _plan_is_weak(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+16 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "shutil"
Cohesion: 0.19
Nodes (10): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _make_wav(), test_find_ffmpeg_env_points_at_nothing() (+2 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.06
Nodes (34): OutlinePanel, _asset(), FakeViewport, _key(), _qt(), _rows(), walk(), test_activating_a_row_flies_the_camera() (+26 more)

### Community 79 - "entity_meta.py"
Cohesion: 0.09
Nodes (11): EntityMetaDialog, _split_tags(), _annotation(), _line(), norm_doc(), norm_lines(), read_documents(), read_notes() (+3 more)

### Community 81 - "splatattr.py"
Cohesion: 0.12
Nodes (7): attr_cpu(), _h16(), _ph(), _barrier(), _probe_barrier(), test_attr_texture_matches_the_numpy_oracle(), test_kept_slots_and_sentinels_agree_with_the_pack()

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
Cohesion: 0.06
Nodes (24): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), _ASR (+16 more)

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
Cohesion: 0.10
Nodes (16): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+8 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "test_lod_osd.py"
Cohesion: 0.08
Nodes (30): _Host, _one_bundle(), _St, test_broken_font_config_falls_back(), test_budget_lines_show_effective_budget_and_consumption(), test_floor_clamps_tiny_governor_scale(), test_font_size_change_rebakes(), test_hidden_and_error_nodes_are_flagged() (+22 more)

### Community 92 - "separating_order"
Cohesion: 0.21
Nodes (7): separating_order(), _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 94 - "test_scene_progress.py"
Cohesion: 0.07
Nodes (18): Viewport, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_readd_of_loaded_asset_becomes_ready(), vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped() (+10 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "RefineStatus"
Cohesion: 0.20
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 98 - "test_pick_splat_overlap.py"
Cohesion: 0.20
Nodes (12): _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored(), test_splat_fully_in_front_still_wins() (+4 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "test_splat_sh_degree.py"
Cohesion: 0.13
Nodes (16): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_frozen_config_resolves_beside_launcher(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+8 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.16
Nodes (8): SlotAtlas, test_free_of_unknown_key_is_a_no_op(), test_freed_ranges_merge_and_are_reused(), test_least_recently_used_record_is_evicted_when_full(), test_ranges_are_contiguous_and_disjoint(), test_records_used_this_frame_are_never_evicted(), test_same_key_keeps_its_range(), test_too_large_or_empty_requests_are_refused()

### Community 103 - "viewport.py"
Cohesion: 0.09
Nodes (16): config_path(), _default_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_behind_penalty(), splat_lod_budget(), splat_lod_bundles() (+8 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 110 - "time"
Cohesion: 0.05
Nodes (31): atlas_mode(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), frustum_planes(), atlas_probe(), atlas_rpx() (+23 more)

### Community 111 - "test_ai_core.py"
Cohesion: 0.11
Nodes (16): plan_chunks(), _candidates(), _repair_truncation(), salvage_json(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h() (+8 more)

### Community 113 - "_topic"
Cohesion: 0.09
Nodes (10): box_scale(), message(), text_hexc(), text_size(), wrap(), add(), _topic(), MetaMixin (+2 more)

### Community 114 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 119 - "pytest"
Cohesion: 0.10
Nodes (14): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too() (+6 more)

### Community 122 - "Tween"
Cohesion: 0.20
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 125 - "_FakePlayer"
Cohesion: 0.12
Nodes (4): _FakeAudio, _FakePlayer, _FakeSink, _Sig

### Community 126 - "osd_image"
Cohesion: 0.33
Nodes (3): osd_image(), test_osd_image_bakes_rgba_panel(), test_osd_image_scales_with_font_px()

### Community 127 - "build"
Cohesion: 0.18
Nodes (11): env, name, runs-on, strategy, SKIP_ASSETS, os, target, build (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 129 - "AddTopicDialog"
Cohesion: 0.19
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 130 - "GpuTimer"
Cohesion: 0.07
Nodes (14): _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots(), GpuTimer, _load(), stage (+6 more)

### Community 132 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 138 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 139 - "place_at_marker"
Cohesion: 0.29
Nodes (4): place_at_marker(), resolve_place(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk()

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "numpy"
Cohesion: 0.06
Nodes (56): boundary_radii(), fit_ramp_budget(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest() (+48 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 147 - "triggers.py"
Cohesion: 0.24
Nodes (7): facing_angle_deg(), _norm_action(), _norm_bbox(), _norm_facing(), _norm_on(), _num(), _vec3()

### Community 150 - "test_entity_meta.py"
Cohesion: 0.13
Nodes (9): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_html_export_payload_carries_meta(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_set_entity_meta_any_kind_and_undo() (+1 more)

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "_dig"
Cohesion: 0.40
Nodes (3): _dig(), _fp(), _plane_fp()

### Community 154 - "test_asset_interactivity.py"
Cohesion: 0.14
Nodes (9): test_adapter_roundtrip(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_gizmo_center_on_adapter(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads() (+1 more)

### Community 155 - "archive_scene_copy"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_mac.sh script

### Community 157 - "SplatAtlasGpu"
Cohesion: 0.11
Nodes (7): SplatAtlasGpu, _sub(), FakeCtx, _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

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
Cohesion: 0.19
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 162 - "GpuCache"
Cohesion: 0.21
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 163 - "bake.py"
Cohesion: 0.08
Nodes (10): bounds_from_parts(), is_bundle_path(), is_splat_file(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb() (+2 more)

### Community 167 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 169 - "Keymap"
Cohesion: 0.06
Nodes (21): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_f_frames_selection_legacy_fly_unbound(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch() (+13 more)

### Community 170 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 174 - "test_splat_atlas_gpu.py"
Cohesion: 0.12
Nodes (7): texel_runs(), _covered(), FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 175 - "videojump.py"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 177 - "test_free_zoom.py"
Cohesion: 0.22
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 179 - "_Rig"
Cohesion: 0.10
Nodes (10): _boom_factory(), _spec_excludes(), test_replay_settle_reports_a_false_start(), test_spec_keeps_qtmultimedia_bundled(), test_start_failure_leaves_no_armed_overlay(), test_stop_overlay_before_the_timer_exists(), _Rig, test_walk_azimuth_wrap_recognises_same_orientation() (+2 more)

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 184 - "TonePopupMixin"
Cohesion: 0.12
Nodes (11): TonePopupMixin, tone_vec(), _fake_asset(), _select_asset(), test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(), test_keyboard_only_tone_edits_apply_as_one_step(), test_missing_tone_keys_read_neutral(), test_tone_apply_previews_cancels_and_persists() (+3 more)

### Community 186 - "htmlexport/__init__.py"
Cohesion: 0.09
Nodes (10): ExportHtmlMixin, norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_runtime_html() (+2 more)

### Community 187 - "test_visibility.py"
Cohesion: 0.07
Nodes (16): read_visible(), _asset(), _Host, _PaintStub, _PickStub, test_h_key_reaches_the_toggle_through_the_window(), test_hidden_entities_leave_light_and_label_pools(), test_hidden_topic_is_not_ray_pickable() (+8 more)

### Community 190 - "test_color_popup.py"
Cohesion: 0.07
Nodes (24): ColorPopupMixin, apply_attr(), _as_vec3(), find_entity(), as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex() (+16 more)

### Community 196 - "test_splat_perf_policy.py"
Cohesion: 0.22
Nodes (8): test_budget_fps_signal_coarsens_under_a_slow_frame(), test_budget_governor_floors_and_recovers(), test_budget_governor_noop_in_fixed_mode(), test_budget_governor_shrinks_when_over_target(), test_budget_ratchet_coarsen_is_never_waited(), test_budget_ratchet_raises_slowly_and_band_gated(), test_gate_fallback_moves_only_when_the_budget_is_exhausted(), _VP

### Community 197 - "test_video_overlay.py"
Cohesion: 0.09
Nodes (20): _Frame, meta(), _mk(), _mk_player(), _state(), test_done_hooks_report_finished_vs_aborted(), test_embedded_fade_seconds_win(), test_fade_in_reaches_one_then_play_event() (+12 more)

### Community 199 - ".__init__"
Cohesion: 0.10
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 201 - "TriggerDialog"
Cohesion: 0.06
Nodes (22): look_angles(), _spin(), TriggerDialog, _zone_thick_data(), ZonePreviewMixin, test_act_triggers_single_instance_and_scene_reload(), test_add_zone_rule_captures_camera_pose(), test_camera_poll_pushes_zone_vis() (+14 more)

### Community 203 - "build_thoughtmap.py"
Cohesion: 0.18
Nodes (15): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+7 more)

### Community 204 - "make_sog_lod_fixture.py"
Cohesion: 0.53
Nodes (4): load(), main(), crop(), save_lossless()

### Community 205 - "write_stub"
Cohesion: 0.18
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 206 - "FakeCtx"
Cohesion: 0.22
Nodes (5): FakeCtx, FakeTex, _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics()

### Community 208 - "walk_pop_probe.py"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 211 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 212 - "_StubVP"
Cohesion: 0.22
Nodes (3): _StubVP, test_pending_survives_toImage_temporary(), test_requires_a_video()

### Community 213 - "pack_sh"
Cohesion: 0.21
Nodes (5): bytes_per_splat(), pack_sh(), sh_stride(), test_payload_packs_with_the_gpu_packers(), test_bytes_per_splat_matches_the_three_textures()

### Community 217 - "diag_scene_stall.py"
Cohesion: 0.39
Nodes (6): finish(), log(), ms(), _probe(), run(), traced_watch()

### Community 219 - "video_overlay.py"
Cohesion: 0.20
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 220 - "TransformAdapter"
Cohesion: 0.22
Nodes (3): TransformAdapter, test_t_popup_apply_bakes_absolute_and_adds_up(), test_c_popup_on_asset_stays_a_colour_popup()

### Community 226 - "snapshot.py"
Cohesion: 0.06
Nodes (6): build_meta(), default_fade_seconds(), load_rgba(), save_rgba_png(), unique_dest(), PostFxMixin

### Community 229 - "test_splat_lod_bundles_config.py"
Cohesion: 0.21
Nodes (6): split_supported(), test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_non_boolean_is_rejected(), _write()

### Community 233 - "lod_diag.py"
Cohesion: 0.06
Nodes (15): node(), ImagePlaneDialog, apply_meta(), find_sibling_video(), load_meta(), SnapshotMixin, main(), _qapp() (+7 more)

### Community 234 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 235 - "test_splat_atlas_mode.py"
Cohesion: 0.24
Nodes (7): live_words(), test_live_words_set_exactly_the_ranges_bits(), _clip(), _oracle(), test_config_validator_rejects_unknown_atlas(), test_live_words_matches_the_bit_array_oracle(), test_live_words_random_ranges_match_oracle()

### Community 243 - "pathlib"
Cohesion: 0.17
Nodes (4): _gray(), main(), ssim(), main()

### Community 249 - "manifest.py"
Cohesion: 0.06
Nodes (32): check(), _data_root(), _env_tune_runtime(), tune(), gui(), _export_quit(), _lod_after_load(), _lod_start() (+24 more)

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 2195 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **78 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `test_image_plane.py`, `PoseHistory`, `MainWindow`, `ActionsMixin`, `TopicEntity`, `bundle`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `._bundle_refine`, `test_stub_quarantine.py`, `test_undo_history.py`, `window.py`, `spec_constants.py`, `test_camera.py`, `test_fog_toggle.py`, `Gizmo`, `SplatMixin`, `test_entity_meta.py`, `relayout.py`, `test_asset_interactivity.py`, `GpuCache`, `PickMixin`, `.mouseMoveEvent`, `WalkController`, `test_asset_path_resolution.py`, `AssetMixin`, `test_pure_select.py`, `test_splat_refine.py`, `FrameMixin`, `test_link_arrows.py`, `AssetJobMixin`, `test_splat_bundle.py`, `textgeom.py`, `test_relayout.py`, `mb`, `viewport.py`, `LodOsdMixin`, `ImagePlaneMixin`, `TriggerDialog`, `SplatLodMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `snapshot.py`, `viewport.py`, `time`, `_topic`, `HistoryMixin`, `StochRenderer`, `pytest`, `OverlayMixin`, `manifest.py`, `Tween`, `test_splat_integration.py`, `SplatAtlasMixin`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 67 inferred relationships involving `MainWindow` (e.g. with `main()` and `run()`) actually correct?**
  _`MainWindow` has 67 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_image_plane.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0519774011299435 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `AddTopicDialog`, `TriggersMixin`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `OutlinerDock`, `test_walk_mode.py`, `test_fog_toggle.py`, `ColorPanel`, `RelayoutTuningDialog`, `archive_scene_copy`, `fullscreen.py`, `.__init__`, `TextPanel`, `Keymap`, `SubSceneMixin`, `test_free_zoom.py`, `run`, `TonePopupMixin`, `test_relayout.py`, `ProgressOverlay`, `htmlexport/__init__.py`, `test_visibility.py`, `TextPopupMixin`, `test_color_popup.py`, `test_walk_rise.py`, `ImageUIMixin`, `.__init__`, `TriggerDialog`, `test_clipping.py`, `test_image_attach.py`, `OutlinePanel`, `walk_pop_probe.py`, `WindowEditMixin`, `test_triggers.py`, `video_overlay.py`, `TransformAdapter`, `test_scene_progress.py`, `TransformActionsMixin`, `lod_diag.py`, `test_fullscreen.py`, `ClippingDialog`, `menubar.py`, `pytest`, `manifest.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Should `math` be split into smaller, more focused modules?**
  _Cohesion score 0.04368752313957793 - nodes in this community are weakly interconnected._
- **Why does `SceneEntity` connect `SceneEntity` to `entities.py`, `TopicEntity`, `AssetEntity`, `entity_meta.py`, `_topic`, `test_visibility.py`, `.toggle_visible`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
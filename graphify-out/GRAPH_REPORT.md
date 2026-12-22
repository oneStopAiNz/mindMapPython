# Graph Report - mindMapPython  (2026-12-22)

## Corpus Check
- 298 files · ~1,244,896 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4704 nodes · 10070 edges · 207 communities (151 shown, 56 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 907 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `75b19d76`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- sog_lod_tree.py
- SplatGpu
- pytest
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- Tween
- bake.py
- GpuSplatSorter
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- AssetJobMixin
- test_subtitles.py
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- test_gizmo.py
- test_sceneops_sao.py
- pathlib
- time
- GpuTimer
- distill.py
- fullscreen.py
- build.py
- GalleryWindow
- entity_meta.py
- relayout.py
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- tree2scene.py
- TextPanel
- _FakeAtlas
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- build_thoughtmap.py
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- separating_order
- test_splat_bundle.py
- build_text_mesh
- images.py
- GpuSplatSorter
- test_relayout.py
- test_html_export.py
- viewport_splat_bundle.py
- test_walk_rise.py
- asr.py
- test_splat_attr.py
- glinfo.py
- test_asset_interactivity.py
- encode_scene
- test_image_store.py
- test_subscene.py
- ImageUIMixin
- AtlasDraw
- test_video_pipeline.py
- OrbitCamera
- FakeCtx
- PaintMixin
- mb
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- SplatUploadMixin
- GL
- make_icon.py
- numpy
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- SplatDecoder
- test_splat_cull.py
- SplatMixin
- test_scene_progress.py
- pack.py
- test_color_popup.py
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SlotAtlas
- .__init__
- test_gl_context_discipline.py
- test_fullscreen.py
- sort_depths
- SceneLibrary
- ClippingDialog
- sog_lod_select.py
- fade_table
- WalkController
- test_splat_lod_bundles_config.py
- ._bundle_refine
- test_splat_render.py
- HistoryMixin
- SplatPickMixin
- _FakeSlotAtlas
- ChunkTextures
- test_relayout_tuning.py
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- TextPopupMixin
- resolve_mode
- TagChipList
- build
- mm-splat.js
- SceneLoadFlow
- topicbox.py
- re
- run
- ._init_gl_inner
- test_stub_quarantine.py
- VideoImportDialog
- SplatAtlasMixin
- GizmoMixin
- SplatBundleMixin
- box_vertices
- GpuCache
- steps
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- matrix.py
- record_edit
- ColorPanel
- _OutlineTree
- test_glinfo.py
- test_distill_truncation.py
- spring_seed
- RelayoutTuningDialog
- SplatAtlasGpu
- scenefile.py
- release.yml
- FakeClient
- test_distill_structure.py
- ship_assets
- test_corpus_schema.py
- camera.py
- trs
- bake.py
- test_scene_update.py
- time
- .__init__
- test_asset_path_resolution.py
- outliner.py
- MetaMixin
- ColorPopupMixin
- with
- test_pure_select.py
- math
- SplatLodMixin
- timecode.py
- test_tone_popup.py
- viewport_splats.py
- split_supported
- viewport.py
- release
- test_architecture.py
- PoseHistory
- tone_vec
- videojump.py
- FakeViewport
- place_at_marker
- test_ai_core.py
- attach.py
- FakeTex
- test_pipeline_empty_transcript_raises
- .rearrange_map
- test_priority_uploads_go_centre_first
- SpyDict
- TopicEntity
- RelayoutMixin
- PanelSlider
- test_video_import_qt.py
- spring_settings
- _StubAttachDialog
- make_sog_lod_fixture.py
- test_lighted_asset_feeds_the_shared_light_pool
- build_mac.sh script
- .open_scene

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 107 edges
2. `Viewport` - 92 edges
3. `Viewer` - 54 edges
4. `AssetEntity` - 48 edges
5. `SceneEntity` - 45 edges
6. `encode_scene()` - 44 edges
7. `AssetError` - 41 edges
8. `TopicEntity` - 41 edges
9. `GalleryWindow` - 40 edges
10. `trs()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `test_dialog_reset_restores_defaults()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py
- `test_dialog_sliders_live_apply()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py
- `test_viewport_action_returns_effective_planes()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py
- `test_view_menu_toggle_tracks_the_dock()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_outliner.py → src/mindmap/app/window.py
- `test_edit_menu_has_rearrange_with_ctrl_r()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_relayout.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (207 total, 56 thin omitted)

### Community 0 - "sog_lod_tree.py"
Cohesion: 0.11
Nodes (13): Blocks, build_blocks(), _fail(), _int(), Leaf, load_lod_index(), LodIndex, walk() (+5 more)

### Community 2 - "pytest"
Cohesion: 0.10
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+7 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 8 - "bake.py"
Cohesion: 0.08
Nodes (17): _load_payload_sync(), AssetError, file_sha1(), _has_draco(), load_payload(), make_payload(), merge_payloads(), is_splat_file() (+9 more)

### Community 9 - "GpuSplatSorter"
Cohesion: 0.10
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
Cohesion: 0.05
Nodes (10): report(), step(), EntityPanelMixin, SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog() (+2 more)

### Community 17 - "test_subtitles.py"
Cohesion: 0.18
Nodes (12): find(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated(), test_find_single_foreign_name_is_taken(), test_pipeline_auto_detects_subtitles(), test_pipeline_explicit_bad_subtitles_raise() (+4 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.14
Nodes (14): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+6 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.13
Nodes (19): make_gizmo(), ray_between(), test_auto_shrink_near_pivot(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_and_shrink_floor(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+11 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 25 - "pathlib"
Cohesion: 0.05
Nodes (16): main(), repo_root(), _gray(), main(), ssim(), main(), verdict(), ensure_plan_assets() (+8 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "GpuTimer"
Cohesion: 0.10
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 28 - "distill.py"
Cohesion: 0.07
Nodes (33): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline() (+25 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "build.py"
Cohesion: 0.09
Nodes (19): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+11 more)

### Community 32 - "entity_meta.py"
Cohesion: 0.08
Nodes (14): EntityMetaDialog, _split_tags(), _annotation(), _xyz(), _line(), norm_doc(), norm_lines(), read_documents() (+6 more)

### Community 33 - "relayout.py"
Cohesion: 0.15
Nodes (12): _spread_no_overlap(), _asset_extent(), _compact(), footprint(), _hue(), link_graph(), _mean_radius(), _num() (+4 more)

### Community 35 - "PickMixin"
Cohesion: 0.07
Nodes (16): PickMixin, anchor_to_control(), LinkHelperAdapter, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat() (+8 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.16
Nodes (16): main(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level() (+8 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.14
Nodes (8): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _y(), link_helper()

### Community 40 - "_FakeAtlas"
Cohesion: 0.14
Nodes (7): _FakeAtlas, _make_vp(), _mirror_nodes(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_mirror_check_mode_never_throttles(), test_mirror_serves_primaries_and_refuses_secondaries_when_tight()

### Community 42 - "test_splat_pick.py"
Cohesion: 0.06
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "normalize"
Cohesion: 0.08
Nodes (18): _env_tune_runtime(), tune(), gui(), _export_quit(), snap(), attempt(), done(), default_layout() (+10 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.15
Nodes (18): load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+10 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.08
Nodes (32): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_failed_record_does_not_block_later_requests() (+24 more)

### Community 47 - "build_thoughtmap.py"
Cohesion: 0.12
Nodes (20): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+12 more)

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.07
Nodes (33): decode_ref(), open_chunk(), parse_lod_meta(), _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres() (+25 more)

### Community 51 - "separating_order"
Cohesion: 0.21
Nodes (7): separating_order(), _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.10
Nodes (26): entry_kind(), _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_bundle_paths_are_recognised() (+18 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.10
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 55 - "GpuSplatSorter"
Cohesion: 0.15
Nodes (13): _ph(), unpack_rows(), draw_command(), ctx(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact() (+5 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.13
Nodes (21): _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive(), test_label_width_heuristic_and_face_callback() (+13 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (22): _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe(), test_cli_export_split() (+14 more)

### Community 58 - "viewport_splat_bundle.py"
Cohesion: 0.08
Nodes (11): _Bundle, _cull_pad(), _median_splat_radius(), decode_slices(), _means_only(), sample_positions(), is_bundle_path(), test_sample_positions_defaults_to_the_whole_level0_set() (+3 more)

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
Cohesion: 0.13
Nodes (7): _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots(), bytes_per_splat(), test_bytes_per_splat_matches_the_three_textures()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.14
Nodes (9): test_adapter_roundtrip(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads() (+1 more)

### Community 65 - "encode_scene"
Cohesion: 0.06
Nodes (33): as_rgb01(), decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), rgb01_to_hex() (+25 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 67 - "test_subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 69 - "AtlasDraw"
Cohesion: 0.12
Nodes (7): AtlasDraw, live_diff(), live_words(), _depth_mask(), _set(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.12
Nodes (15): _dense_plan(), _mini_plan(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map(), test_label_anchor_is_box_face_centre(), test_map_windows_reports_zero_topic_windows_without_dropping_others() (+7 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "FakeCtx"
Cohesion: 0.16
Nodes (10): _clip(), FakeCtx, FakeTex, _oracle(), _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics(), test_config_validator_rejects_unknown_atlas() (+2 more)

### Community 74 - "mb"
Cohesion: 0.11
Nodes (3): OutlineMixin, PostFxMixin, mb()

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.09
Nodes (32): derive_uid(), _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid() (+24 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.09
Nodes (25): OutlinePanel, _key(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport() (+17 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "numpy"
Cohesion: 0.08
Nodes (31): bounds_from_parts(), billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_bounds_from_parts(), _pick(), test_a_missing_level_is_never_chosen() (+23 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.08
Nodes (15): _ASR, _Chat, _minimal_state(), _row_map(), walk(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_badges_knowledge_fields() (+7 more)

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
Cohesion: 0.13
Nodes (5): _fail(), _parse_ply_header(), SplatDecoder, ply_stats(), test_payload_not_ready_guard()

### Community 92 - "test_splat_cull.py"
Cohesion: 0.13
Nodes (11): block_cull_boxes(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box(), test_warm_pass_respects_the_upload_budget() (+3 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_color_popup.py"
Cohesion: 0.11
Nodes (18): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_asset_mode_hides_the_box_row(), test_color_panel_rows_are_independent() (+10 more)

### Community 98 - "lod_diag.py"
Cohesion: 0.11
Nodes (13): RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+5 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "test_splat_sh_degree.py"
Cohesion: 0.10
Nodes (19): pack_sh(), sh_stride(), test_payload_packs_with_the_gpu_packers(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read() (+11 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.16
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

### Community 107 - "sort_depths"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 108 - "SceneLibrary"
Cohesion: 0.16
Nodes (5): norm_key(), resolve_link(), SceneLibrary, _build_meta(), export_runtime_html()

### Community 110 - "sog_lod_select.py"
Cohesion: 0.12
Nodes (10): block_distances(), box_distance(), leaf_bounds(), level_counts(), select_levels(), Selection, _surface(), test_rest_pose_matches_world_aabb_distance() (+2 more)

### Community 111 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 113 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 114 - "._bundle_refine"
Cohesion: 0.14
Nodes (4): block_priority(), SplatRefineMixin, view_forward(), project_area()

### Community 115 - "test_splat_render.py"
Cohesion: 0.12
Nodes (15): mk(), w(), _draw_cube(), _draw_splats(), scene(), cov(), px(), test_composite_fades_ao_over_coverage() (+7 more)

### Community 116 - "HistoryMixin"
Cohesion: 0.10
Nodes (6): _dig(), _fp(), HistoryMixin, wrapper(), TransformAdapter, test_c_popup_on_asset_stays_a_colour_popup()

### Community 117 - "SplatPickMixin"
Cohesion: 0.09
Nodes (10): main(), _pick_band(), splat_ray_hits(), SplatPickMixin, block_boxes(), look_at(), perspective(), run() (+2 more)

### Community 119 - "ChunkTextures"
Cohesion: 0.18
Nodes (5): ChunkTextures, _expmap_unit(), _fail(), _inv_log(), _load_rgba()

### Community 120 - "test_relayout_tuning.py"
Cohesion: 0.19
Nodes (12): audit(), _edit_actions(), _open_dlg(), pos_of(), test_auto_off_release_does_not_move(), test_dialog_rearrange_leaves_camera_put(), test_menu_entry_opens_single_instance(), test_plan_spring_extremes_keep_the_no_overlap_contract() (+4 more)

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.08
Nodes (15): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+7 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 127 - "build"
Cohesion: 0.18
Nodes (11): env, name, runs-on, strategy, SKIP_ASSETS, os, target, build (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 130 - "topicbox.py"
Cohesion: 0.16
Nodes (8): box_scale(), message(), text_hexc(), text_size(), wrap(), add(), _topic(), _uid()

### Community 131 - "re"
Cohesion: 0.19
Nodes (8): _clean_line(), load(), parse_text(), _seconds(), test_parse_dedupes_consecutive_identical_cues(), test_parse_empty_on_garbage(), test_parse_srt_numbering_comma_millis_and_dashes(), test_parse_vtt_cues_times_and_junk_stripping()

### Community 132 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 133 - "._init_gl_inner"
Cohesion: 0.22
Nodes (4): style_dict(), clamp_cache_bytes(), blur_offsets(), blur_weights()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.06
Nodes (5): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 139 - "box_vertices"
Cohesion: 0.09
Nodes (6): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 140 - "GpuCache"
Cohesion: 0.11
Nodes (12): GpuCache, FakeGpu, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction() (+4 more)

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.10
Nodes (28): boundary_radii(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest(), _counts() (+20 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AddTopicDialog"
Cohesion: 0.18
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 146 - "matrix.py"
Cohesion: 0.09
Nodes (5): main(), synth_payload(), tile_width(), _barrier(), _probe_barrier()

### Community 149 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "spring_seed"
Cohesion: 0.20
Nodes (6): build_tree(), effective_times(), _forest(), _postorder(), spring_seed(), _xyz()

### Community 154 - "SplatAtlasGpu"
Cohesion: 0.06
Nodes (17): SplatAtlasGpu, _sub(), texel_runs(), pack_core(), pack_shape(), test_splat_payload_bakes_exact_gpu_bytes(), _covered(), FakeCtx (+9 more)

### Community 155 - "scenefile.py"
Cohesion: 0.18
Nodes (6): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), test_archive_creates_v001_then_v002(), test_numbering_isolated_per_stem_and_robust()

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_linux.sh script

### Community 157 - "FakeClient"
Cohesion: 0.17
Nodes (4): FakeClient, test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_pipeline_honours_cancel(), _WeakReduceClient

### Community 158 - "test_distill_structure.py"
Cohesion: 0.15
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 159 - "ship_assets"
Cohesion: 0.22
Nodes (9): ship_assets, on, push, workflow_dispatch, tags, default, description, type (+1 more)

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "camera.py"
Cohesion: 0.32
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 162 - "trs"
Cohesion: 0.27
Nodes (7): _splat_world_aabb(), trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 163 - "bake.py"
Cohesion: 0.10
Nodes (5): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), BinBuilder

### Community 164 - "test_scene_update.py"
Cohesion: 0.16
Nodes (7): _StubViewport, _StubWin, test_archive_never_saved_scene_returns_none(), test_menu_wires_ctrl_u(), test_update_archives_then_overwrites_and_shows_wheel(), test_update_never_saved_scene_prompts_save_first(), _wait_update()

### Community 165 - "time"
Cohesion: 0.11
Nodes (13): lod_converged(), main(), measure(), pct(), splats_settled(), finish(), log(), ms() (+5 more)

### Community 167 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 168 - "outliner.py"
Cohesion: 0.12
Nodes (11): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+3 more)

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 173 - "math"
Cohesion: 0.13
Nodes (7): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent(), test_fan_layout_matches_spec_arc()

### Community 175 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 176 - "test_tone_popup.py"
Cohesion: 0.23
Nodes (9): _fake_asset(), _select_asset(), test_each_tone_drag_is_its_own_undo_step_and_dismiss_never_leaks(), test_keyboard_only_tone_edits_apply_as_one_step(), test_missing_tone_keys_read_neutral(), test_tone_apply_previews_cancels_and_persists(), test_tone_opens_for_splat_assets_too(), test_tone_panel_loads_neutral_and_reports() (+1 more)

### Community 177 - "viewport_splats.py"
Cohesion: 0.07
Nodes (18): atlas_mode(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), frustum_planes(), atlas_probe(), atlas_rpx() (+10 more)

### Community 179 - "viewport.py"
Cohesion: 0.04
Nodes (30): boot_fillers(), boot_links(), boot_topics(), ExportHtmlMixin, check(), _data_root(), export_cli(), runtime_from_document() (+22 more)

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 182 - "PoseHistory"
Cohesion: 0.36
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 185 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 186 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 188 - "place_at_marker"
Cohesion: 0.29
Nodes (4): place_at_marker(), resolve_place(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk()

### Community 189 - "test_ai_core.py"
Cohesion: 0.08
Nodes (26): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+18 more)

### Community 192 - "test_pipeline_empty_transcript_raises"
Cohesion: 0.29
Nodes (4): test_pipeline_empty_transcript_raises(), test_pipeline_reuses_cached_transcript(), test_pipeline_run_end_to_end(), fake_extract()

### Community 194 - ".rearrange_map"
Cohesion: 0.33
Nodes (4): default_label_width(), face_label_width(), measure(), test_dense_import_has_no_overlapping_footprints()

### Community 197 - "TopicEntity"
Cohesion: 0.15
Nodes (6): TopicEntity, test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain(), vp(), win()

### Community 199 - "PanelSlider"
Cohesion: 0.10
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 200 - "test_video_import_qt.py"
Cohesion: 0.20
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 203 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (6): load(), main(), crop(), node(), naive_decode(), save_lossless()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1771 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `pytest`, `._init_gl_inner`, `ActionsMixin`, `Tween`, `SplatAtlasMixin`, `GizmoMixin`, `SplatBundleMixin`, `box_vertices`, `GpuCache`, `test_selection_outline.py`, `test_stub_quarantine.py`, `window.py`, `AssetJobMixin`, `test_undo_history.py`, `OrbitCamera`, `test_fog_toggle.py`, `Gizmo`, `PickMixin`, `WalkController`, `.__init__`, `test_asset_path_resolution.py`, `AssetMixin`, `MetaMixin`, `test_pure_select.py`, `SplatLodMixin`, `test_splat_refine.py`, `test_link_arrows.py`, `test_sog_lod.py`, `viewport.py`, `test_splat_bundle.py`, `build_text_mesh`, `PoseHistory`, `test_relayout.py`, `test_asset_interactivity.py`, `encode_scene`, `TopicEntity`, `RelayoutMixin`, `PaintMixin`, `mb`, `test_image_attach.py`, `SplatUploadMixin`, `test_video_seek.py`, `test_fillers.py`, `SplatMixin`, `.__init__`, `._bundle_refine`, `HistoryMixin`, `SplatPickMixin`, `test_splat_integration.py`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 51 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 51 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `sog_lod_tree.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1111111111111111 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `pytest`, `run`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `AddTopicDialog`, `test_fog_toggle.py`, `RelayoutTuningDialog`, `time`, `scenefile.py`, `fullscreen.py`, `camera.py`, `test_scene_update.py`, `time`, `.__init__`, `ColorPopupMixin`, `normalize`, `test_tone_popup.py`, `viewport.py`, `tone_vec`, `test_relayout.py`, `FakeViewport`, `test_walk_rise.py`, `._slide`, `test_subscene.py`, `ImageUIMixin`, `TopicEntity`, `PanelSlider`, `test_video_import_qt.py`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `test_scene_progress.py`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `ClippingDialog`, `HistoryMixin`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`, `TextPopupMixin`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Should `SplatGpu` be split into smaller, more focused modules?**
  _Cohesion score 0.12631578947368421 - nodes in this community are weakly interconnected._
- **Why does `GalleryWindow` connect `GalleryWindow` to `ImageUIMixin`, `ImageCanvas`, `test_image_attach.py`, `window.py`, `images.py`, `TagChipList`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
# Graph Report - mindMapPython  (2026-12-19)

## Corpus Check
- 242 files · ~815,330 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3859 nodes · 8169 edges · 185 communities (126 shown, 59 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 755 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b7de4b0c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_core.py
- numpy
- test_asset_annotations.py
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- ProgressOverlay
- build_thoughtmap.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatMixin
- sort_depths
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- test_sceneops_sao.py
- SplatAtlasGpu
- widget.py
- RefineStatus
- distill.py
- fullscreen.py
- blur_weights
- GalleryWindow
- relayout.py
- mindmapapp
- mb
- WalkController
- Viewport
- encode_scene
- TextPanel
- collect.py
- AssetMixin
- test_glb_corpus.py
- audio.py
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- videojump.py
- FakeTex
- PickMixin
- pytest
- _OutlineTree
- test_splat_bundle.py
- build_text_mesh
- images.py
- test_relayout.py
- test_html_export.py
- test_splat_cull.py
- build.py
- asr.py
- bake.py
- viewport.py
- SplatAtlasMixin
- test_asset_interactivity.py
- test_subscene.py
- test_image_store.py
- tree2scene.py
- ImageUIMixin
- test_link_arrows.py
- test_video_pipeline.py
- OrbitCamera
- live_words
- GpuDenseSorter
- test_splat_attr.py
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- test_splat_sh_degree.py
- GL
- make_icon.py
- test_gizmo.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- pipeline.py
- mm-pick.js
- test_pipeline.py
- SplatBundleMixin
- PanelSlider
- Viewport
- test_gl_context_discipline.py
- GpuDenseSorter
- math
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- AssetError
- .text_transform
- trs
- test_fullscreen.py
- SplatGpu
- TagChipList
- ClippingDialog
- test_video_import_qt.py
- test_splat_atlas_mode.py
- Tween
- ColorPopupMixin
- write_stub
- viewport_paint.py
- HistoryMixin
- bake.py
- bake.py
- GpuTimer
- viewport_splat_bundle.py
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- timecode.py
- text_popup.py
- make_sog_lod_fixture.py
- TransformActionsMixin
- mm-splat.js
- record_edit
- main.py
- test_asset_path_resolution.py
- pathlib
- .rearrange_map
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- .read_splats
- SplatUploadMixin
- test_color_popup.py
- test_glinfo.py
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- PostFxMixin
- htmlexport/__init__.py
- TransformAdapter
- ColorPanel
- AssetBaker
- lod_diag.py
- FakeCtx
- TopicEntity
- pack.py
- .reload
- test_free_zoom.py
- fade_table
- AssetImportDialog
- LinkHelperAdapter
- menubar.py
- test_corpus_schema.py
- splatatlas_gpu.py
- TextPopupMixin
- subscene.py
- os
- image_path
- pathlib
- outliner.py
- AddTopicDialog
- _FakeAtlas
- FakeViewport
- test_pure_select.py
- history.py
- _FakeSlotAtlas
- .part_tint
- FakeFbo
- resolve_mode
- _isolated_image_dir
- run
- test_text_offset_and_rotation_move_shared_label_for_both_kinds
- test_entities_share_the_abstract_base
- test_text_size_scales_shared_transform_for_both_kinds

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 96 edges
2. `Viewport` - 79 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 39 edges
6. `trs()` - 39 edges
7. `OutlinePanel` - 37 edges
8. `encode_scene()` - 36 edges
9. `TopicEntity` - 35 edges
10. `SceneEntity` - 35 edges

## Surprising Connections (you probably didn't know these)
- `test_topic_badge_text()` --calls--> `topic_badge()`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/outline_data.py
- `test_view_menu_toggle_tracks_the_dock()` --calls--> `MainWindow`  [INFERRED]
  tests/unit/test_outliner.py → src/mindmap/app/window.py
- `test_format_tc()` --calls--> `format_tc()`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/ai/timecode.py
- `test_hover_hint_reports_seekable_once()` --calls--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (185 total, 59 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.13
Nodes (15): plan_chunks(), _candidates(), salvage_json(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text() (+7 more)

### Community 1 - "numpy"
Cohesion: 0.05
Nodes (61): stats(), _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record() (+53 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.11
Nodes (14): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too() (+6 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.19
Nodes (15): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+7 more)

### Community 6 - "ActionsMixin"
Cohesion: 0.08
Nodes (5): ActionsMixin, PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 8 - "build_thoughtmap.py"
Cohesion: 0.10
Nodes (23): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+15 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.16
Nodes (10): _draw_cube(), _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them() (+2 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (20): OutlineMixin, _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.21
Nodes (4): AssetEntity, test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.11
Nodes (3): report(), step(), SceneOpenMixin

### Community 17 - "sort_depths"
Cohesion: 0.11
Nodes (14): resort_needed(), sort_depths(), sort_order(), scene(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.16
Nodes (10): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+2 more)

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

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.11
Nodes (13): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+5 more)

### Community 25 - "SplatAtlasGpu"
Cohesion: 0.10
Nodes (8): SplatAtlasGpu, _sub(), FakeCtx, _payload(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 26 - "widget.py"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 27 - "RefineStatus"
Cohesion: 0.20
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "blur_weights"
Cohesion: 0.23
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 33 - "relayout.py"
Cohesion: 0.12
Nodes (15): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _hue(), _mean_radius(), _num() (+7 more)

### Community 37 - "Viewport"
Cohesion: 0.14
Nodes (6): LodRingsMixin, Viewport, test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_readd_of_loaded_asset_becomes_ready()

### Community 38 - "encode_scene"
Cohesion: 0.08
Nodes (29): main(), repo_root(), decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none() (+21 more)

### Community 40 - "collect.py"
Cohesion: 0.19
Nodes (4): norm_key(), resolve_link(), SceneLibrary, _build_meta()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "audio.py"
Cohesion: 0.17
Nodes (11): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), transcribe(), _make_wav() (+3 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.17
Nodes (15): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+7 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (29): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_failed_record_does_not_block_later_requests() (+21 more)

### Community 47 - "videojump.py"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 50 - "pytest"
Cohesion: 0.07
Nodes (20): _encode_expmap(), full(), index(), _meta(), test_expmap_v3_quaternions_round_trip(), test_invalid_json_is_a_parse_error(), test_leaf_bounds_contain_their_splats_in_the_raw_frame(), test_malformed_documents_raise_parse_errors() (+12 more)

### Community 51 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.12
Nodes (16): add_tag(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens() (+8 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.15
Nodes (19): audit(), _load_video_scene(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive(), test_label_width_heuristic_and_face_callback(), test_plan_is_deterministic() (+11 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (24): runtime_from_document(), boot_document(), export_document_html(), export_scene_html(), _make_glb(), mini_root(), read_meta(), ref_off() (+16 more)

### Community 58 - "test_splat_cull.py"
Cohesion: 0.12
Nodes (12): block_boxes(), block_cull_boxes(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box() (+4 more)

### Community 59 - "build.py"
Cohesion: 0.14
Nodes (11): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+3 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "bake.py"
Cohesion: 0.14
Nodes (9): bytes_per_splat(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_splat_payload_bakes_exact_gpu_bytes(), test_payload_packs_with_the_gpu_packers() (+1 more)

### Community 62 - "viewport.py"
Cohesion: 0.11
Nodes (13): boot_fillers(), boot_links(), boot_topics(), config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget() (+5 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "test_subscene.py"
Cohesion: 0.12
Nodes (11): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+3 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "tree2scene.py"
Cohesion: 0.16
Nodes (10): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+2 more)

### Community 69 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link(), test_double_click_release_via_handler() (+8 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "live_words"
Cohesion: 0.24
Nodes (6): live_words(), test_live_words_set_exactly_the_ranges_bits(), _clip(), _oracle(), test_live_words_matches_the_bit_array_oracle(), test_live_words_random_ranges_match_oracle()

### Community 73 - "GpuDenseSorter"
Cohesion: 0.12
Nodes (10): main(), synth_payload(), GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics() (+2 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (14): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+6 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.05
Nodes (45): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+37 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.09
Nodes (25): OutlinePanel, _key(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport() (+17 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.14
Nodes (16): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+8 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.09
Nodes (11): _ASR, _Chat, _row_map(), walk(), test_format_tc(), test_hover_hint_reports_seekable_once(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__() (+3 more)

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "pipeline.py"
Cohesion: 0.13
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "test_pipeline.py"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.10
Nodes (12): test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback(), test_load_state_heals_empty_fillers() (+4 more)

### Community 96 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 97 - "GpuDenseSorter"
Cohesion: 0.08
Nodes (15): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _barrier(), _probe_barrier(), _ctx430(), _read_ic() (+7 more)

### Community 98 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "AssetError"
Cohesion: 0.17
Nodes (8): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_quarantine_paths(), test_stub_glb_is_quarantined_as_stub(), test_dragon_ply_real_capture()

### Community 105 - "trs"
Cohesion: 0.05
Nodes (26): main(), main(), box_vertices(), DiagMixin, sphere_vertices(), block_distances(), look_at(), mb() (+18 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 110 - "test_video_import_qt.py"
Cohesion: 0.12
Nodes (4): _VideoWorker, test_dialog_values(), test_worker_run_emits_done_and_error(), win()

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.29
Nodes (7): _make_vp(), _mirror_nodes(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_config_validator_rejects_unknown_atlas(), test_mirror_check_mode_never_throttles(), test_mirror_serves_primaries_and_refuses_secondaries_when_tight()

### Community 112 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 114 - "write_stub"
Cohesion: 0.22
Nodes (6): ensure_plan_assets(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 115 - "viewport_paint.py"
Cohesion: 0.14
Nodes (9): _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control() (+1 more)

### Community 117 - "bake.py"
Cohesion: 0.14
Nodes (3): AssetBaker, BinBuilder, export_runtime_html()

### Community 119 - "GpuTimer"
Cohesion: 0.06
Nodes (15): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots(), GpuTimer, _load() (+7 more)

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.08
Nodes (14): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+6 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 125 - "text_popup.py"
Cohesion: 0.14
Nodes (4): read_text_size(), write_text_offset(), write_text_rotation(), write_text_size()

### Community 126 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 129 - "record_edit"
Cohesion: 0.11
Nodes (3): record_edit(), RelayoutMixin, RelayoutUIMixin

### Community 130 - "main.py"
Cohesion: 0.10
Nodes (17): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+9 more)

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "pathlib"
Cohesion: 0.18
Nodes (8): lod_converged(), main(), measure(), pct(), splats_settled(), main(), _Rec, run()

### Community 133 - ".rearrange_map"
Cohesion: 0.40
Nodes (3): default_label_width(), face_label_width(), measure()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.11
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - ".read_splats"
Cohesion: 0.18
Nodes (5): texel_runs(), _covered(), _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 140 - "test_color_popup.py"
Cohesion: 0.11
Nodes (16): as_rgb01(), component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently() (+8 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - "htmlexport/__init__.py"
Cohesion: 0.16
Nodes (4): ExportHtmlMixin, runtime_from_viewport(), export_viewport_html(), _viewport_payload_provider()

### Community 149 - "AssetBaker"
Cohesion: 0.21
Nodes (4): _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb()

### Community 150 - "lod_diag.py"
Cohesion: 0.22
Nodes (10): node(), main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+2 more)

### Community 151 - "FakeCtx"
Cohesion: 0.22
Nodes (5): FakeCtx, FakeTex, _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics()

### Community 153 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 155 - "test_free_zoom.py"
Cohesion: 0.18
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 156 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 157 - "AssetImportDialog"
Cohesion: 0.20
Nodes (5): AssetImportDialog, is_video_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_is_video_and_analysis_dir()

### Community 159 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "splatatlas_gpu.py"
Cohesion: 0.13
Nodes (5): AtlasDraw, live_diff(), _depth_mask(), _set(), test_live_diff_spans_and_identity()

### Community 164 - "subscene.py"
Cohesion: 0.12
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 165 - "os"
Cohesion: 0.05
Nodes (23): atlas_mode(), block_priority(), view_forward(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts() (+15 more)

### Community 166 - "image_path"
Cohesion: 0.33
Nodes (4): delete_image(), image_path(), images_dir(), sidecar_path()

### Community 167 - "pathlib"
Cohesion: 0.04
Nodes (14): _gray(), main(), ssim(), prompt_text(), slugify(), CameraSpec, ControlsSpec, TopicSpec (+6 more)

### Community 168 - "outliner.py"
Cohesion: 0.12
Nodes (13): format_tc(), _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual() (+5 more)

### Community 171 - "FakeViewport"
Cohesion: 0.22
Nodes (4): _asset(), FakeViewport, _topic(), vp()

### Community 172 - "test_pure_select.py"
Cohesion: 0.18
Nodes (3): _qt(), win_open(), vp()

### Community 179 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1445 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **59 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `record_edit`, `test_asset_annotations.py`, `main.py`, `pathlib`, `MainWindow`, `ActionsMixin`, `test_asset_path_resolution.py`, `test_stub_quarantine.py`, `GizmoMixin`, `test_selection_outline.py`, `SplatUploadMixin`, `SplatRefineMixin`, `window.py`, `SplatMixin`, `PostFxMixin`, `OrbitCamera`, `test_fog_toggle.py`, `Gizmo`, `test_undo_history.py`, `test_free_zoom.py`, `mb`, `AssetMixin`, `test_pure_select.py`, `test_splat_refine.py`, `PickMixin`, `pytest`, `test_splat_bundle.py`, `test_relayout.py`, `viewport.py`, `SplatAtlasMixin`, `test_asset_interactivity.py`, `test_link_arrows.py`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `Viewport`, `trs`, `HistoryMixin`, `_ema`, `test_splat_integration.py`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12554112554112554 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `record_edit`, `main.py`, `test_asset_annotations.py`, `pathlib`, `VideoImportDialog`, `SceneNavHistory`, `test_color_popup.py`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `htmlexport/__init__.py`, `test_fog_toggle.py`, `lod_diag.py`, `time`, `test_free_zoom.py`, `AssetImportDialog`, `fullscreen.py`, `menubar.py`, `TextPopupMixin`, `subscene.py`, `Viewport`, `encode_scene`, `test_pure_select.py`, `run`, `._rebase_edit`, `._slide`, `test_relayout.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `PanelSlider`, `Viewport`, `test_fullscreen.py`, `ClippingDialog`, `test_video_import_qt.py`, `ColorPopupMixin`, `test_keymap_contract.py`, `test_splat_integration.py`, `TransformActionsMixin`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `run()`) actually correct?**
  _`Viewport` has 47 INFERRED edges - model-reasoned connections that need verification._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.05441400304414003 - nodes in this community are weakly interconnected._
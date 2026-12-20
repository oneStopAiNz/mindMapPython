# Graph Report - mindMapPython  (2026-12-20)

## Corpus Check
- 249 files · ~829,234 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4034 nodes · 8549 edges · 184 communities (123 shown, 61 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 765 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `27700b9b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_core.py
- numpy
- TopicEntity
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- mb
- SceneLibrary
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatMixin
- skipif
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- viewport_diag.py
- test_sceneops_sao.py
- SplatAtlasGpu
- build_thoughtmap.py
- live_words
- distill.py
- fullscreen.py
- viewport_relayout.py
- GalleryWindow
- relayout.py
- mindmapapp
- PickMixin
- WalkController
- test_ai_core.py
- encode_scene
- TextPanel
- record_edit
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- test_subscene.py
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- viewport_splat_atlas.py
- test_splat_bundle.py
- build_text_mesh
- images.py
- SplatAtlasMixin
- test_relayout.py
- test_html_export.py
- viewport_splats.py
- asr.py
- test_scene_update.py
- .__init__
- BinBuilder
- test_asset_interactivity.py
- _FakeAtlas
- test_image_store.py
- block_distances
- ImageUIMixin
- sort_depths
- test_video_pipeline.py
- OrbitCamera
- SplatGpu
- GpuSplatSorter
- test_splat_attr.py
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- test_splat_sh_degree.py
- GL
- make_icon.py
- math
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- pipeline.py
- mm-pick.js
- ProgressOverlay
- SplatBundleMixin
- PanelSlider
- Viewport
- pack.py
- test_splat_sort_dense.py
- RefineStatus
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- GpuDenseSorter
- splatattr.py
- SplatLodMixin
- test_fullscreen.py
- test_gpu_timer.py
- ._init_gl_inner
- ClippingDialog
- bake.py
- test_splat_atlas_mode.py
- videojump.py
- RelayoutTuningDialog
- fade_table
- SplatUploadMixin
- HistoryMixin
- viewport_splat_bundle.py
- GpuTimer
- ._apply_frame_hints
- image_path
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- GpuCache
- PoseHistory
- TagChipList
- TransformActionsMixin
- mm-splat.js
- timecode.py
- manifest.py
- test_asset_path_resolution.py
- run
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- glinfo.py
- htmlexport/__init__.py
- viewport.py
- history.py
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- tree2scene.py
- _Chat
- ColorPanel
- test_attach_survives_legacy_subscene_reload
- splatatlas_gpu.py
- test_splat_atlas_gpu.py
- test_outliner_seek_stamp_is_orange_in_the_time_column
- make_sog_lod_fixture.py
- test_free_zoom.py
- is_image_path
- test_video_import_qt.py
- TransformAdapter
- .draw
- test_corpus_schema.py
- LinkHelperAdapter
- TextPopupMixin
- format_tc
- entry_kind
- vp
- vp
- pathlib
- outliner.py
- AssetImportDialog
- _OutlineTree
- test_detail_switch_drops_sort_snapshots
- test_pure_select.py
- bench_splat_fps.py
- menubar.py
- splatsort_gpu.py
- test_monkeypaw_scene_outlines_by_assigned_text
- test_splat_detail_menu_contract
- test_splat_lod_cap_menu_contract
- test_color_popup.py
- test_architecture.py
- test_splat_lod_cap_state_and_cancel
- _StubAttachDialog

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 97 edges
2. `Viewport` - 81 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 39 edges
6. `AssetEntity` - 38 edges
7. `TopicEntity` - 37 edges
8. `OutlinePanel` - 37 edges
9. `encode_scene()` - 36 edges
10. `OrbitCamera` - 35 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py
- `test_dialog_reset_restores_defaults()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (184 total, 61 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.14
Nodes (13): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _de_overlap(), transcribe() (+5 more)

### Community 1 - "numpy"
Cohesion: 0.06
Nodes (63): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+55 more)

### Community 2 - "TopicEntity"
Cohesion: 0.08
Nodes (17): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+9 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 5 - "MainWindow"
Cohesion: 0.08
Nodes (3): MainWindow, test_color_apply_defers_gl_work_to_paint(), win()

### Community 7 - "mb"
Cohesion: 0.06
Nodes (13): PaintMixin, test_lighted_asset_feeds_the_shared_light_pool(), _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer() (+5 more)

### Community 8 - "SceneLibrary"
Cohesion: 0.16
Nodes (5): norm_key(), resolve_link(), SceneLibrary, _build_meta(), export_runtime_html()

### Community 9 - "test_splat_render.py"
Cohesion: 0.17
Nodes (9): _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them(), test_streamed_upload_matches_the_oneshot_upload() (+1 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (20): OutlineMixin, _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.06
Nodes (6): report(), step(), _POINT, _RECT, SceneOpenMixin, RelayoutUIMixin

### Community 17 - "skipif"
Cohesion: 0.29
Nodes (4): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_readd_of_loaded_asset_becomes_ready()

### Community 18 - "OrbitCamera"
Cohesion: 0.15
Nodes (12): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+4 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.12
Nodes (3): Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "viewport_diag.py"
Cohesion: 0.11
Nodes (6): box_vertices(), LodRingsMixin, sphere_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.16
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 25 - "SplatAtlasGpu"
Cohesion: 0.09
Nodes (8): SplatAtlasGpu, _sub(), FakeCtx, _payload(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 26 - "build_thoughtmap.py"
Cohesion: 0.06
Nodes (28): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+20 more)

### Community 27 - "live_words"
Cohesion: 0.29
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.07
Nodes (22): RelayoutMixin, _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure() (+14 more)

### Community 37 - "test_ai_core.py"
Cohesion: 0.13
Nodes (15): plan_chunks(), _candidates(), salvage_json(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text() (+7 more)

### Community 38 - "encode_scene"
Cohesion: 0.08
Nodes (25): main(), repo_root(), boot_fillers(), runtime_from_document(), decode_scene(), dump_scene(), encode_scene(), _euler() (+17 more)

### Community 40 - "record_edit"
Cohesion: 0.12
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 42 - "test_splat_pick.py"
Cohesion: 0.10
Nodes (21): splat_ray_hit(), _A, _model(), _payload(), _project(), test_centred_splat_wins_inside_the_front_shell(), test_chunked_scan_matches_unchunked(), test_faint_front_floater_does_not_steal_the_click() (+13 more)

### Community 43 - "normalize"
Cohesion: 0.15
Nodes (12): _env_tune_runtime(), tune(), derive_uid(), normalize(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms(), test_derive_uid_is_stable_and_distinct() (+4 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.15
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (30): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_failed_record_does_not_block_later_requests() (+22 more)

### Community 47 - "test_subscene.py"
Cohesion: 0.08
Nodes (18): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node() (+10 more)

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+8 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.05
Nodes (31): AssetError, test_quarantine_paths(), _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference() (+23 more)

### Community 51 - "viewport_splat_atlas.py"
Cohesion: 0.15
Nodes (4): atlas_mode(), resolve_mode(), AtlasDraw, test_resolve_mode_precedence()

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
Cohesion: 0.06
Nodes (38): TopicEntity, test_topic_light_position_matches_original_formula(), audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r() (+30 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.10
Nodes (18): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+10 more)

### Community 58 - "viewport_splats.py"
Cohesion: 0.05
Nodes (30): block_boxes(), block_cull_boxes(), block_priority(), view_forward(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes() (+22 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "test_scene_update.py"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 62 - ".__init__"
Cohesion: 0.16
Nodes (9): config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density() (+1 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "block_distances"
Cohesion: 0.18
Nodes (5): DiagMixin, block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box()

### Community 69 - "sort_depths"
Cohesion: 0.11
Nodes (14): resort_needed(), sort_depths(), sort_order(), scene(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 73 - "GpuSplatSorter"
Cohesion: 0.14
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 74 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (9): _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_ensure_attr_zero_fills_and_survives_failed_growth(), test_garbage_attr_rows_never_rasterize(), test_indirect_count_is_the_sort_survivor_count() (+1 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.07
Nodes (30): OutlinePanel, _asset(), _key(), _qt(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree() (+22 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+7 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "math"
Cohesion: 0.07
Nodes (15): rotmat(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values() (+7 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.15
Nodes (7): _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_reports_seekable_once(), test_scene_signature_detects_time_change(), test_topic_badge_text(), test_viewport_seek_source_video()

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_fillers.py"
Cohesion: 0.09
Nodes (13): fillers_from_json(), fillers_to_json(), _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop() (+5 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "pipeline.py"
Cohesion: 0.15
Nodes (11): _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk(), _dprog() (+3 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.09
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_splat_sort_dense.py"
Cohesion: 0.15
Nodes (12): unpack_rows(), draw_command(), ctx(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties() (+4 more)

### Community 98 - "RefineStatus"
Cohesion: 0.10
Nodes (14): node(), RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 103 - "splatattr.py"
Cohesion: 0.20
Nodes (5): attr_cpu(), _h16(), _ph(), test_attr_texture_matches_the_numpy_oracle(), test_kept_slots_and_sentinels_agree_with_the_pack()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "test_gpu_timer.py"
Cohesion: 0.36
Nodes (6): _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 108 - "._init_gl_inner"
Cohesion: 0.22
Nodes (4): style_dict(), clamp_cache_bytes(), blur_offsets(), blur_weights()

### Community 110 - "bake.py"
Cohesion: 0.07
Nodes (24): _as_list(), AssetBaker, box_model(), entity_text(), _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb() (+16 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.12
Nodes (16): _clip(), FakeCtx, FakeTex, _make_vp(), _mirror_nodes(), _oracle(), _payload(), test_age_out_frees_anything_unplaced_stalls_ago() (+8 more)

### Community 112 - "videojump.py"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 114 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 117 - "viewport_splat_bundle.py"
Cohesion: 0.09
Nodes (8): _cull_pad(), _median_splat_radius(), file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_stub_glb_is_quarantined_as_stub(), test_dragon_ply_real_capture()

### Community 118 - "GpuTimer"
Cohesion: 0.10
Nodes (4): _slim_key(), GpuTimer, _load(), stage

### Community 120 - "image_path"
Cohesion: 0.21
Nodes (6): embed_images(), _picture_bytes(), delete_image(), image_path(), images_dir(), sidecar_path()

### Community 121 - "_ema"
Cohesion: 0.14
Nodes (6): _ema(), atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint(), span()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (23): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+15 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.25
Nodes (10): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once(), test_splat_fit_persists_and_is_not_refit_on_reload() (+2 more)

### Community 124 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 125 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 129 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 130 - "manifest.py"
Cohesion: 0.21
Nodes (6): _annotation(), default_layout(), scan(), _xyz(), test_default_layout_deterministic_grid(), test_set_assets_and_pump_headless()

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
Cohesion: 0.07
Nodes (5): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - "glinfo.py"
Cohesion: 0.19
Nodes (5): _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 139 - "htmlexport/__init__.py"
Cohesion: 0.06
Nodes (25): boot_links(), boot_topics(), ExportHtmlMixin, check(), _data_root(), export_cli(), gui(), _export_quit() (+17 more)

### Community 140 - "viewport.py"
Cohesion: 0.04
Nodes (29): main(), synth_payload(), main(), main(), PostFxMixin, _pick_band(), splat_ray_hits(), SplatPickMixin (+21 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 146 - "tree2scene.py"
Cohesion: 0.14
Nodes (11): slugify(), build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic() (+3 more)

### Community 147 - "_Chat"
Cohesion: 0.29
Nodes (3): _ASR, _Chat, test_pipeline_stores_video_and_timestamps()

### Community 149 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 151 - "splatatlas_gpu.py"
Cohesion: 0.15
Nodes (9): bytes_per_splat(), _depth_mask(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_payload_packs_with_the_gpu_packers() (+1 more)

### Community 152 - "test_splat_atlas_gpu.py"
Cohesion: 0.12
Nodes (7): texel_runs(), _covered(), FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 153 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 154 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 155 - "test_free_zoom.py"
Cohesion: 0.22
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 156 - "is_image_path"
Cohesion: 0.33
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.25
Nodes (3): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 164 - "entry_kind"
Cohesion: 0.50
Nodes (3): entry_kind(), test_manifest_sniffs_a_bundle_as_a_splat(), test_entry_kind_explicit_and_extension()

### Community 167 - "pathlib"
Cohesion: 0.05
Nodes (15): _gray(), main(), ssim(), ensure_plan_assets(), prompt_text(), _stub_mesh(), StubError, write_stub() (+7 more)

### Community 168 - "outliner.py"
Cohesion: 0.10
Nodes (13): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+5 more)

### Community 173 - "bench_splat_fps.py"
Cohesion: 0.29
Nodes (5): lod_converged(), main(), measure(), pct(), splats_settled()

### Community 174 - "menubar.py"
Cohesion: 0.28
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 180 - "test_color_popup.py"
Cohesion: 0.09
Nodes (19): ColorPopupMixin, as_rgb01(), component_colors(), rgb01_to_hex(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync() (+11 more)

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1518 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **61 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `manifest.py`, `test_asset_path_resolution.py`, `.mouseMoveEvent`, `ActionsMixin`, `mb`, `test_stub_quarantine.py`, `GizmoMixin`, `test_selection_outline.py`, `viewport.py`, `SplatRefineMixin`, `window.py`, `SplatMixin`, `skipif`, `test_undo_history.py`, `test_fog_toggle.py`, `Gizmo`, `ColorPanel`, `test_attach_survives_legacy_subscene_reload`, `viewport_diag.py`, `relayout.py`, `PickMixin`, `format_tc`, `WalkController`, `vp`, `vp`, `AssetMixin`, `test_pure_select.py`, `test_splat_refine.py`, `test_sog_lod.py`, `test_splat_bundle.py`, `SplatAtlasMixin`, `test_relayout.py`, `viewport_splats.py`, `.__init__`, `test_asset_interactivity.py`, `block_distances`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `SplatLodMixin`, `._init_gl_inner`, `SplatUploadMixin`, `HistoryMixin`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 43 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 43 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `htmlexport/__init__.py`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `test_fog_toggle.py`, `ColorPanel`, `test_attach_survives_legacy_subscene_reload`, `._slide`, `build_thoughtmap.py`, `test_free_zoom.py`, `test_video_import_qt.py`, `fullscreen.py`, `TextPopupMixin`, `AssetImportDialog`, `bench_splat_fps.py`, `test_subscene.py`, `test_splat_detail_menu_contract`, `test_splat_lod_cap_menu_contract`, `test_color_popup.py`, `test_relayout.py`, `test_scene_update.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `OutlinePanel`, `PanelSlider`, `Viewport`, `RefineStatus`, `test_fullscreen.py`, `RelayoutTuningDialog`, `test_keymap_contract.py`, `TransformActionsMixin`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.056329113924050635 - nodes in this community are weakly interconnected._
- **Why does `SceneEntity` connect `SceneEntity` to `test_relayout.py`, `TopicEntity`, `entities.py`, `AssetEntity`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
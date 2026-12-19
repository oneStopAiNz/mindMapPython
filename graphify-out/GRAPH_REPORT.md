# Graph Report - mindMapPython  (2026-12-20)

## Corpus Check
- 247 files · ~822,574 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3947 nodes · 8346 edges · 164 communities (117 shown, 47 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 762 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `517fd85f`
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
- trs
- build_thoughtmap.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatMixin
- viewport_splats.py
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- test_sceneops_sao.py
- splatatlas_gpu.py
- test_ai_core.py
- boot_document
- distill.py
- fullscreen.py
- viewport_relayout.py
- GalleryWindow
- relayout.py
- mindmapapp
- mb
- WalkController
- viewport_splat_bundle.py
- encode_scene
- TextPanel
- SceneLibrary
- AssetMixin
- test_glb_corpus.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- test_subscene.py
- pytest
- PickMixin
- test_sog_lod.py
- sort_depths
- test_splat_bundle.py
- build_text_mesh
- images.py
- test_relayout.py
- test_html_export.py
- test_splat_cull.py
- TopicEntity
- asr.py
- test_scene_update.py
- .__init__
- BinBuilder
- test_asset_interactivity.py
- test_subscene.py
- test_image_store.py
- tree2scene.py
- ImageUIMixin
- test_gl_context_discipline.py
- test_video_pipeline.py
- OrbitCamera
- SplatGpu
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
- GpuDenseSorter
- SplatBundleMixin
- PanelSlider
- Viewport
- htmlexport/__init__.py
- test_splat_sort_dense.py
- RefineStatus
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- timecode.py
- viewport.py
- test_fullscreen.py
- TagChipList
- ClippingDialog
- bake.py
- test_splat_atlas_mode.py
- videojump.py
- RelayoutTuningDialog
- _VideoWorker
- SplatUploadMixin
- HistoryMixin
- glb.py
- SceneLoadFlow
- menubar.py
- sorted_attr
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- audit_scenes.py
- test_lighted_asset_feeds_the_shared_light_pool
- win
- TransformActionsMixin
- mm-splat.js
- main.py
- test_asset_path_resolution.py
- time
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- record_edit
- test_color_popup.py
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- ._init_gl_inner
- TransformAdapter
- ColorPanel
- lod_diag.py
- glinfo.py
- make_sog_lod_fixture.py
- test_free_zoom.py
- test_video_import_qt.py
- test_corpus_schema.py
- _OutlineTree
- TextPopupMixin
- PoseHistory
- pathlib
- ._rebuild
- AddTopicDialog
- FakeViewport
- test_pure_select.py
- test_gpu_timer.py
- run
- test_color_popup.py
- test_architecture.py
- _StubAttachDialog

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 97 edges
2. `Viewport` - 79 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 39 edges
6. `trs()` - 39 edges
7. `TopicEntity` - 38 edges
8. `OutlinePanel` - 37 edges
9. `encode_scene()` - 36 edges
10. `SceneEntity` - 35 edges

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

## Communities (164 total, 47 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.15
Nodes (11): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _picture_bytes(), _make_wav() (+3 more)

### Community 1 - "numpy"
Cohesion: 0.04
Nodes (62): _ph(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), _counts(), test_a_small_q_change_keeps_last_paints_q() (+54 more)

### Community 2 - "TopicEntity"
Cohesion: 0.08
Nodes (18): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations() (+10 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "trs"
Cohesion: 0.04
Nodes (28): main(), synth_payload(), main(), main(), box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices() (+20 more)

### Community 8 - "build_thoughtmap.py"
Cohesion: 0.12
Nodes (20): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+12 more)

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
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.08
Nodes (3): report(), step(), SceneOpenMixin

### Community 17 - "viewport_splats.py"
Cohesion: 0.05
Nodes (23): atlas_mode(), block_priority(), _ready(), view_forward(), _ema(), _slim_key(), splat_cull_params(), aabb_visible() (+15 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.13
Nodes (12): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+4 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (3): Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.21
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 25 - "splatatlas_gpu.py"
Cohesion: 0.03
Nodes (36): vram_slots(), AtlasDraw, bytes_per_splat(), live_diff(), live_words(), SplatAtlasGpu, _sub(), texel_runs() (+28 more)

### Community 26 - "test_ai_core.py"
Cohesion: 0.08
Nodes (22): plan_chunks(), _candidates(), salvage_json(), ensure_plan_assets(), _stub_mesh(), StubError, write_stub(), _client_with() (+14 more)

### Community 27 - "boot_document"
Cohesion: 0.21
Nodes (9): _env_tune_runtime(), runtime_from_document(), boot_document(), export_document_html(), test_boot_export_is_self_sustaining(), test_boot_payload_roundtrip_fields(), test_env_tune_runtime_hooks(), test_images_dedup_identical_bytes() (+1 more)

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "viewport_relayout.py"
Cohesion: 0.12
Nodes (3): RelayoutUIMixin, test_clamp_cache_bytes(), test_dead_probe_degrades_to_none()

### Community 33 - "relayout.py"
Cohesion: 0.07
Nodes (22): RelayoutMixin, _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure() (+14 more)

### Community 38 - "encode_scene"
Cohesion: 0.10
Nodes (23): decode_scene(), dump_scene(), encode_scene(), _euler(), link_helper(), _num_or_none(), _ueuler(), _uv3() (+15 more)

### Community 40 - "SceneLibrary"
Cohesion: 0.18
Nodes (4): norm_key(), resolve_link(), SceneLibrary, _build_meta()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "normalize"
Cohesion: 0.14
Nodes (12): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_scale_forms(), test_derive_uid_is_stable_and_distinct(), test_legacy_two_same_name_assets_get_distinct_uids() (+4 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.18
Nodes (13): _ply(), _std_row(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent(), test_ply_opacity_linear_variant() (+5 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.08
Nodes (30): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_failed_record_does_not_block_later_requests() (+22 more)

### Community 47 - "test_subscene.py"
Cohesion: 0.13
Nodes (10): _FakeViewport, _FakeWindow, test_asset_manifest_carries_subscene(), test_asset_selection_stores_link_on_node(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow(), test_missing_linked_file_is_reseeded() (+2 more)

### Community 48 - "pytest"
Cohesion: 0.20
Nodes (11): AssetError, test_invalid_json_is_a_parse_error(), test_missing_bundle_is_not_found(), test_missing_texture_is_not_found(), test_slice_outside_the_chunk_is_rejected(), test_undersized_texture_is_rejected(), test_wrong_chunk_version_is_rejected(), test_missing_file_kind() (+3 more)

### Community 49 - "PickMixin"
Cohesion: 0.06
Nodes (20): PickMixin, LinkHelperAdapter, _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics() (+12 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (21): _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_leaf_bounds_contain_their_splats_in_the_raw_frame() (+13 more)

### Community 51 - "sort_depths"
Cohesion: 0.11
Nodes (14): resort_needed(), sort_depths(), sort_order(), scene(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.10
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.10
Nodes (18): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+10 more)

### Community 58 - "test_splat_cull.py"
Cohesion: 0.08
Nodes (16): block_boxes(), block_cull_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), _drive(), _open() (+8 more)

### Community 59 - "TopicEntity"
Cohesion: 0.18
Nodes (3): TopicEntity, test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_topic_text_transform_reproduces_chain()

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "test_scene_update.py"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 62 - ".__init__"
Cohesion: 0.06
Nodes (15): SplatAtlasMixin, GpuCache, config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles() (+7 more)

### Community 63 - "BinBuilder"
Cohesion: 0.12
Nodes (3): AssetBaker, _resolve_asset_file(), BinBuilder

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "test_subscene.py"
Cohesion: 0.11
Nodes (10): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_basic_subscene_state_is_minimal_and_loadable(), test_resolve_subscene_link() (+2 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "tree2scene.py"
Cohesion: 0.17
Nodes (9): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+1 more)

### Community 69 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 73 - "GpuDenseSorter"
Cohesion: 0.25
Nodes (9): GpuSplatSorter, _ctx430(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo() (+1 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.08
Nodes (12): attr_cpu(), _h16(), _payload(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle(), test_ensure_attr_zero_fills_and_survives_failed_growth(), test_garbage_attr_rows_never_rasterize(), test_indirect_count_is_the_sort_survivor_count() (+4 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.09
Nodes (24): OutlinePanel, _key(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport() (+16 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.21
Nodes (8): ctx(), test_env_var_selects_the_file(), test_file_value_is_read(), test_invalid_degree_is_rejected(), test_partial_file_keeps_other_defaults(), test_stride_per_degree(), test_top_level_must_be_an_object(), _write()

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
Cohesion: 0.08
Nodes (15): _ASR, _Chat, _minimal_state(), _row_map(), walk(), test_build_cmd_per_player(), test_codec_frozen_key_order_holds_without_time(), test_format_tc() (+7 more)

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
Cohesion: 0.12
Nodes (14): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+6 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.08
Nodes (15): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+7 more)

### Community 96 - "htmlexport/__init__.py"
Cohesion: 0.09
Nodes (12): ExportHtmlMixin, embed_images(), runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider(), _b64_stream_write(), _gzip_bytes() (+4 more)

### Community 97 - "test_splat_sort_dense.py"
Cohesion: 0.17
Nodes (11): unpack_rows(), draw_command(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties(), test_dense_legacy_api_still_works() (+3 more)

### Community 98 - "RefineStatus"
Cohesion: 0.20
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 105 - "viewport.py"
Cohesion: 0.04
Nodes (26): boot_fillers(), boot_links(), boot_topics(), _link_payloads(), rotmat(), anchor_to_control(), arrow(), box_edges() (+18 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 110 - "bake.py"
Cohesion: 0.10
Nodes (14): _as_list(), box_model(), entity_text(), _heal_and_seat(), resolve_asset_nodes(), _splat_world_aabb(), TextBaker, _asset_payloads() (+6 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 112 - "videojump.py"
Cohesion: 0.29
Nodes (7): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile()

### Community 116 - "HistoryMixin"
Cohesion: 0.15
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 117 - "glb.py"
Cohesion: 0.13
Nodes (10): file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload(), test_quarantine_paths() (+2 more)

### Community 119 - "menubar.py"
Cohesion: 0.28
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (23): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+15 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 130 - "main.py"
Cohesion: 0.12
Nodes (16): check(), _data_root(), export_cli(), tune(), gui(), _export_quit(), snap(), attempt() (+8 more)

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "time"
Cohesion: 0.08
Nodes (13): lod_converged(), main(), measure(), pct(), splats_settled(), prompt_text(), slugify(), lod_level_stats() (+5 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.21
Nodes (6): split_supported(), test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_non_boolean_is_rejected(), _write()

### Community 139 - "record_edit"
Cohesion: 0.12
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - "._init_gl_inner"
Cohesion: 0.24
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 150 - "lod_diag.py"
Cohesion: 0.22
Nodes (10): node(), main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+2 more)

### Community 151 - "glinfo.py"
Cohesion: 0.21
Nodes (5): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib()

### Community 154 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 155 - "test_free_zoom.py"
Cohesion: 0.18
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.25
Nodes (3): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 163 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 167 - "pathlib"
Cohesion: 0.11
Nodes (5): _gray(), main(), ssim(), main(), settle()

### Community 168 - "._rebuild"
Cohesion: 0.13
Nodes (11): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+3 more)

### Community 169 - "AddTopicDialog"
Cohesion: 0.14
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 171 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 177 - "test_gpu_timer.py"
Cohesion: 0.10
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 179 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 180 - "test_color_popup.py"
Cohesion: 0.10
Nodes (20): as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync() (+12 more)

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1478 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `main.py`, `time`, `MainWindow`, `ActionsMixin`, `trs`, `test_asset_path_resolution.py`, `GizmoMixin`, `test_stub_quarantine.py`, `test_selection_outline.py`, `SplatRefineMixin`, `window.py`, `SplatMixin`, `test_undo_history.py`, `OrbitCamera`, `test_fog_toggle.py`, `Gizmo`, `test_free_zoom.py`, `relayout.py`, `mb`, `AssetMixin`, `test_pure_select.py`, `test_splat_refine.py`, `PickMixin`, `test_splat_bundle.py`, `test_relayout.py`, `.__init__`, `test_asset_interactivity.py`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `viewport.py`, `SplatUploadMixin`, `HistoryMixin`, `glb.py`, `_ema`, `test_splat_integration.py`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 43 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 43 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.044409613375130615 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `main.py`, `TopicEntity`, `time`, `VideoImportDialog`, `SceneNavHistory`, `test_color_popup.py`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `test_fog_toggle.py`, `lod_diag.py`, `time`, `test_free_zoom.py`, `test_video_import_qt.py`, `fullscreen.py`, `viewport_relayout.py`, `TextPopupMixin`, `AddTopicDialog`, `FakeViewport`, `run`, `test_color_popup.py`, `._slide`, `test_relayout.py`, `test_scene_update.py`, `test_subscene.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `PanelSlider`, `Viewport`, `htmlexport/__init__.py`, `test_fullscreen.py`, `ClippingDialog`, `RelayoutTuningDialog`, `test_keymap_contract.py`, `test_splat_integration.py`, `win`, `TransformActionsMixin`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `Viewport` (e.g. with `run()` and `test_asset_annotations_survive_save_load()`) actually correct?**
  _`Viewport` has 47 INFERRED edges - model-reasoned connections that need verification._
- **Should `TopicEntity` be split into smaller, more focused modules?**
  _Cohesion score 0.0812807881773399 - nodes in this community are weakly interconnected._
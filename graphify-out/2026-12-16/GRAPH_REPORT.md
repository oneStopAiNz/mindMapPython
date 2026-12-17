# Graph Report - mindMapPython  (2026-12-16)

## Corpus Check
- 198 files · ~637,829 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3313 nodes · 6971 edges · 156 communities (110 shown, 46 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 683 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `31c5f22a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- normalize
- textgeom.py
- AssetEntity
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- test_link_arrows.py
- test_fillers.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- PaintMixin
- numpy
- test_undo_history.py
- window.py
- viewport_splat_bundle.py
- app_state_at_capture
- test_splat_bundle.py
- test_fog_toggle.py
- AssetEntity
- Client
- SceneEntity
- test_color_popup.py
- PickMixin
- sort_depths
- test_splat_attr.py
- viewport_actions.py
- distill.py
- fullscreen.py
- GalleryWindow
- relayout.py
- mindmapapp
- Gizmo
- PanelSlider
- SplatAtlasGpu
- OrbitCamera
- TextPanel
- stubglb.py
- AssetMixin
- test_glb_corpus.py
- test_splat_cull.py
- Viewer
- pipeline.py
- test_splat_refine.py
- test_ai_core.py
- test_splat_decode.py
- HistoryMixin
- test_sog_lod.py
- TextPopupMixin
- test_splat_refine.py
- main.py
- json
- test_scene_progress.py
- test_html_export.py
- test_corpus_schema.py
- asr.py
- tree2scene.py
- viewport.py
- ProgressOverlay
- test_asset_interactivity.py
- test_gl_context_discipline.py
- test_image_store.py
- os
- ImageUIMixin
- GpuCache
- test_video_pipeline.py
- OrbitCamera
- viewport.py
- GpuSplatSorter
- os
- OutlinerDock
- test_clipping.py
- test_image_attach.py
- SplatGpu
- test_splat_sh_degree.py
- GL
- test_outliner.py
- collect.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_subscene.py
- mm-math.js
- mm-pick.js
- test_gizmo.py
- SplatBundleMixin
- test_asset_path_resolution.py
- make_icon.py
- TransformAdapter
- encode_scene
- bake.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- blur_weights
- splatgpu.py
- PoseHistory
- test_fullscreen.py
- TopicEntity
- subscene.py
- ClippingDialog
- test_attach_survives_legacy_subscene_reload
- record_edit
- math
- test_monkeypaw_scene_outlines_by_assigned_text
- resolve_asset_nodes
- test_splat_atlas_gpu.py
- AssetImportDialog
- outliner.py
- ColorPanel
- OutlineMixin
- BinBuilder
- viewport_splat_refine.py
- test_keymap_contract.py
- test_splat_integration.py
- build_plan
- test_splat_lod_bundles_config.py
- htmlexport/__init__.py
- ImageCanvas
- mm-splat.js
- _OutlineTree
- test_sceneops_sao.py
- _StubAttachDialog
- ExportHtmlMixin
- salvage_json
- test_stub_quarantine.py
- VideoImportMixin
- test_architecture.py
- make_sog_lod_fixture.py
- test_video_import_qt.py
- spec_constants.py
- SplatLodMixin
- TagChipList
- test_pipeline.py
- is_image_path
- component_colors
- OllamaBackend
- validate_plan
- Cancelled
- _Bundle
- _VideoWorker

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 93 edges
2. `Viewport` - 71 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 37 edges
6. `trs()` - 36 edges
7. `SceneEntity` - 35 edges
8. `ActionsMixin` - 35 edges
9. `encode_scene()` - 35 edges
10. `TopicEntity` - 34 edges

## Surprising Connections (you probably didn't know these)
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_canvas_double_click_forwards_fullscreen()` --uses--> `ImageCanvas`  [INFERRED]
  tests/unit/test_image_attach.py → src/mindmap/app/image_canvas.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (156 total, 46 thin omitted)

### Community 0 - "normalize"
Cohesion: 0.12
Nodes (15): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+7 more)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "AssetEntity"
Cohesion: 0.09
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+7 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "test_link_arrows.py"
Cohesion: 0.07
Nodes (35): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+27 more)

### Community 8 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 13 - "numpy"
Cohesion: 0.10
Nodes (31): _splat_world_aabb(), attr_cpu(), _pick(), test_a_missing_level_is_never_chosen(), test_a_slow_sweep_changes_level_at_most_once_per_threshold(), test_area_shrinks_with_distance_and_behind_eye_has_negative_depth(), test_band_holds_the_coarser_level_when_refining_is_not_yet_allowed(), test_band_holds_the_finer_level_when_within_25_percent_over_target() (+23 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.08
Nodes (7): report(), step(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 16 - "viewport_splat_bundle.py"
Cohesion: 0.10
Nodes (8): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_quarantine_paths(), test_stub_glb_is_quarantined_as_stub(), test_dragon_ply_real_capture()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "test_splat_bundle.py"
Cohesion: 0.15
Nodes (19): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+11 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 21 - "Client"
Cohesion: 0.11
Nodes (15): Client, ModelMissing, OllamaError, ServerDown, transcribe(), _client_with(), transport(), test_cancel_between_units() (+7 more)

### Community 23 - "test_color_popup.py"
Cohesion: 0.13
Nodes (16): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+8 more)

### Community 25 - "sort_depths"
Cohesion: 0.07
Nodes (20): _ema(), _slim_key(), splat_cull_params(), kept_count(), resort_needed(), sort_depths(), sort_order(), view_resort_needed() (+12 more)

### Community 26 - "test_splat_attr.py"
Cohesion: 0.12
Nodes (8): _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_indirect_count_is_the_sort_survivor_count(), test_kept_slots_and_sentinels_agree_with_the_pack(), test_min_px_gate_changes_the_survivor_count()

### Community 27 - "viewport_actions.py"
Cohesion: 0.16
Nodes (10): boot_fillers(), boot_links(), boot_topics(), runtime_from_document(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_images_dedup_identical_bytes() (+2 more)

### Community 28 - "distill.py"
Cohesion: 0.29
Nodes (10): clamp_words(), _clean(), _is_placeholder(), map_topics(), normalize_relation_kind(), _real_title(), _resolve(), _topic_note() (+2 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.08
Nodes (19): RelayoutMixin, _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure() (+11 more)

### Community 35 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 36 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 37 - "SplatAtlasGpu"
Cohesion: 0.15
Nodes (10): SplatAtlasGpu, _sub(), pack_core(), pack_shape(), test_splat_payload_bakes_exact_gpu_bytes(), FakeCtx, _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full() (+2 more)

### Community 38 - "OrbitCamera"
Cohesion: 0.10
Nodes (19): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+11 more)

### Community 40 - "stubglb.py"
Cohesion: 0.17
Nodes (9): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_slugify(), test_stub_never_clobbers_existing_glb() (+1 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "test_splat_cull.py"
Cohesion: 0.19
Nodes (10): visible_mask(), _ctx430(), _mask(), _payload(), test_alpha_cut_and_near_plane_match_the_vertex_shader(), test_behind_camera_and_off_axis_are_dropped(), test_big_splat_just_outside_the_frame_is_kept(), test_gpu_cull_is_repeatable_without_a_cpu_sync() (+2 more)

### Community 45 - "pipeline.py"
Cohesion: 0.12
Nodes (14): describe(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+6 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.16
Nodes (16): block_boxes(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_steady_selection_switches_nothing_once_the_records_are_ready(), test_block_bounds_contain_every_member_leaf() (+8 more)

### Community 47 - "test_ai_core.py"
Cohesion: 0.09
Nodes (21): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), _picture_bytes() (+13 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.15
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (21): full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_invalid_json_is_a_parse_error(), test_leaf_bounds_contain_their_splats_in_the_raw_frame() (+13 more)

### Community 52 - "test_splat_refine.py"
Cohesion: 0.09
Nodes (12): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run() (+4 more)

### Community 53 - "main.py"
Cohesion: 0.09
Nodes (20): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+12 more)

### Community 54 - "json"
Cohesion: 0.10
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 56 - "test_scene_progress.py"
Cohesion: 0.08
Nodes (15): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+7 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (16): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+8 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 60 - "asr.py"
Cohesion: 0.11
Nodes (9): ASRCancel, ASRError, _cuda_ok(), FasterWhisperBackend, make_backend(), _fw(), _openai(), OpenAICompatBackend (+1 more)

### Community 61 - "tree2scene.py"
Cohesion: 0.20
Nodes (8): build_state(), take(), _hue(), _rgb(), scene_document(), _topic(), _uid(), link_helper()

### Community 62 - "viewport.py"
Cohesion: 0.13
Nodes (10): atlas_mode(), SplatAtlasMixin, config_path(), load_config(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes() (+2 more)

### Community 63 - "ProgressOverlay"
Cohesion: 0.06
Nodes (6): ProgressOverlay, SceneLoadFlow, RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "os"
Cohesion: 0.13
Nodes (8): base_url(), _http_hint(), is_asr_model(), pick_chat(), _rank_asr(), _size_of(), test_pick_chat_skips_asr_and_embeddings(), test_rank_asr_prefers_large()

### Community 69 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (16): _de_overlap(), FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_de_overlap_dedupes_shared_tail() (+8 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "viewport.py"
Cohesion: 0.07
Nodes (26): main(), main(), main(), PostFxMixin, _link_payloads(), look_at(), perspective(), trs() (+18 more)

### Community 73 - "GpuSplatSorter"
Cohesion: 0.13
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 74 - "os"
Cohesion: 0.29
Nodes (7): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile()

### Community 75 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "SplatGpu"
Cohesion: 0.11
Nodes (3): _depth_mask(), _set(), SplatGpu

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.14
Nodes (15): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+7 more)

### Community 81 - "test_outliner.py"
Cohesion: 0.09
Nodes (21): OutlinePanel, _asset(), _key(), _qt(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree() (+13 more)

### Community 82 - "collect.py"
Cohesion: 0.18
Nodes (4): norm_key(), resolve_link(), SceneLibrary, _build_meta()

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.06
Nodes (23): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), _ASR (+15 more)

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_subscene.py"
Cohesion: 0.12
Nodes (12): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+4 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 93 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 94 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 97 - "encode_scene"
Cohesion: 0.11
Nodes (21): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+13 more)

### Community 98 - "bake.py"
Cohesion: 0.14
Nodes (11): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+3 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 103 - "splatgpu.py"
Cohesion: 0.12
Nodes (8): bytes_per_splat(), pack_sh(), sh_stride(), tile_width(), draw_command(), test_payload_packs_with_the_gpu_packers(), test_bytes_per_splat_matches_the_three_textures(), test_lower_degree_keeps_leading_coefficients()

### Community 105 - "PoseHistory"
Cohesion: 0.27
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "TopicEntity"
Cohesion: 0.16
Nodes (5): TopicEntity, test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula()

### Community 108 - "subscene.py"
Cohesion: 0.13
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 110 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 111 - "record_edit"
Cohesion: 0.10
Nodes (4): _dig(), _fp(), record_edit(), RelayoutUIMixin

### Community 112 - "math"
Cohesion: 0.08
Nodes (14): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+6 more)

### Community 114 - "resolve_asset_nodes"
Cohesion: 0.19
Nodes (4): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes()

### Community 115 - "test_splat_atlas_gpu.py"
Cohesion: 0.16
Nodes (6): texel_runs(), _covered(), FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 116 - "AssetImportDialog"
Cohesion: 0.22
Nodes (3): AssetImportDialog, is_video_path(), test_is_video_and_analysis_dir()

### Community 117 - "outliner.py"
Cohesion: 0.17
Nodes (9): count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic(), test_scene_signature_detects_time_change() (+1 more)

### Community 118 - "ColorPanel"
Cohesion: 0.18
Nodes (3): AddTopicDialog, ColorPanel, QHBoxLayout_row()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (20): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+12 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.06
Nodes (14): splat_fit_scale(), SplatMixin, _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+6 more)

### Community 124 - "build_plan"
Cohesion: 0.17
Nodes (7): build_plan(), distill(), _plan_from_candidates(), _plan_is_weak(), DistillError, test_plan_from_candidates_groups_topics_into_sections(), test_plan_is_weak_flags_single_section_maps()

### Community 125 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 126 - "htmlexport/__init__.py"
Cohesion: 0.11
Nodes (12): embed_images(), runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider(), _b64_stream_write(), _gzip_bytes(), _html_head() (+4 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 130 - "test_sceneops_sao.py"
Cohesion: 0.10
Nodes (15): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional() (+7 more)

### Community 133 - "salvage_json"
Cohesion: 0.25
Nodes (7): _candidates(), salvage_json(), test_salvage_json_fenced_and_prose(), test_salvage_json_plain(), test_salvage_json_prefers_balanced_object(), test_salvage_json_raises_on_garbage(), test_salvage_json_repairs_trailing_comma()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportMixin"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 139 - "spec_constants.py"
Cohesion: 0.06
Nodes (11): synth_payload(), _gray(), main(), ssim(), _barrier(), _probe_barrier(), CameraSpec, ControlsSpec (+3 more)

### Community 142 - "test_pipeline.py"
Cohesion: 0.14
Nodes (12): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_bounds_from_parts() (+4 more)

### Community 143 - "is_image_path"
Cohesion: 0.33
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 144 - "component_colors"
Cohesion: 0.19
Nodes (4): ColorPopupMixin, as_rgb01(), rgb01_to_hex(), test_saved_scene_keeps_the_applied_overrides()

### Community 146 - "validate_plan"
Cohesion: 0.33
Nodes (5): validate_plan(), add_index(), test_validate_plan_clamps_and_drops_bogus(), test_validate_plan_requires_sections(), test_validate_plan_string_sections_and_default_prop()

### Community 147 - "Cancelled"
Cohesion: 0.40
Nodes (3): map_windows(), Cancelled, render_window()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1206 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **46 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `AssetEntity`, `ExportHtmlMixin`, `VideoImportMixin`, `test_link_arrows.py`, `SceneNavHistory`, `test_video_import_qt.py`, `test_undo_history.py`, `window.py`, `component_colors`, `test_fog_toggle.py`, `test_color_popup.py`, `._open_edit`, `._rebase_edit`, `fullscreen.py`, `PanelSlider`, `OrbitCamera`, `TextPopupMixin`, `test_splat_refine.py`, `main.py`, `._slide`, `test_scene_progress.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `.act_add_topic`, `test_fullscreen.py`, `subscene.py`, `ClippingDialog`, `test_attach_survives_legacy_subscene_reload`, `record_edit`, `AssetImportDialog`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `normalize` be split into smaller, more focused modules?**
  _Cohesion score 0.12121212121212122 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `test_scene_progress.py` to `AssetEntity`, `MainWindow`, `ActionsMixin`, `test_link_arrows.py`, `test_fillers.py`, `test_stub_quarantine.py`, `test_selection_outline.py`, `PaintMixin`, `SplatLodMixin`, `test_pipeline.py`, `window.py`, `test_undo_history.py`, `test_splat_bundle.py`, `test_fog_toggle.py`, `PickMixin`, `relayout.py`, `Gizmo`, `OrbitCamera`, `AssetMixin`, `HistoryMixin`, `main.py`, `viewport.py`, `test_asset_interactivity.py`, `viewport.py`, `test_image_attach.py`, `test_video_seek.py`, `SplatBundleMixin`, `test_asset_path_resolution.py`, `blur_weights`, `test_attach_survives_legacy_subscene_reload`, `OutlineMixin`, `viewport_splat_refine.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 43 inferred relationships involving `Viewport` (e.g. with `test_asset_annotations_survive_save_load()` and `test_text_entities_include_ready_labelled_asset()`) actually correct?**
  _`Viewport` has 43 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
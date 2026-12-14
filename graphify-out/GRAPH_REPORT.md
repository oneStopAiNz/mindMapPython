# Graph Report - mindMapPython  (2026-12-15)

## Corpus Check
- 158 files · ~468,753 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .exe 1)

## Summary
- 2742 nodes · 5711 edges · 128 communities (91 shown, 37 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 554 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7c51b53f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_gl_context_discipline.py
- textgeom.py
- test_subscene.py
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- PickMixin
- test_fillers.py
- numpy
- SceneNavHistory
- test_selection_outline.py
- mb
- SceneLoadFlow
- test_undo_history.py
- pathlib
- HistoryMixin
- app_state_at_capture
- run
- test_fog_toggle.py
- OrbitCamera
- Client
- SceneEntity
- subscene.py
- pytest
- OutlinePanel
- spec_constants.py
- test_link_arrows.py
- distill.py
- GalleryWindow
- relayout.py
- mindmapapp
- viewport_paint.py
- main.py
- test_outliner.py
- bake.py
- TextPanel
- ImageCanvas
- normalize
- test_glb_corpus.py
- Viewport
- Viewer
- pipeline.py
- tree2scene.py
- GpuCache
- test_splat_decode.py
- viewport_assets.py
- VideoImportDialog
- TextPopupMixin
- AssetImportDialog
- normalize
- json
- test_scene_progress.py
- test_html_export.py
- test_corpus_schema.py
- audio.py
- asr.py
- widget.py
- json
- record_edit
- test_asset_interactivity.py
- _OutlineTree
- test_image_store.py
- main
- ImageUIMixin
- test_relayout.py
- test_video_pipeline.py
- OrbitCamera
- numpy
- ProgressOverlay
- OutlinerDock
- TopicEntity
- _PaintStub
- test_image_attach.py
- make_icon.py
- outliner.py
- GL
- menubar.py
- htmlexport/__init__.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- write_stub
- mm-math.js
- build.py
- mm-pick.js
- TagChipList
- viewport.py
- ColorPopupMixin
- test_video_import_qt.py
- load_payload
- trs
- PanelSlider
- pack.py
- test_asr_backends.py
- fullscreen.py
- os
- test_splat_render.py
- .rearrange_map
- test_fullscreen.py
- history.py
- OutlineMixin
- timecode.py
- viewport_relayout.py
- aabb_visible
- viewport.py
- resolve_asset_nodes
- BinBuilder
- AddTopicDialog
- LinkHelperAdapter
- ColorPanel
- test_outliner_badge_is_orange_in_column_one
- test_asset_uid_survives_manifest_roundtrip
- test_attach_survives_legacy_subscene_reload
- test_keymap_contract.py
- TransformAdapter
- _StubAttachDialog
- test_sceneops_sao.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 82 edges
2. `Viewport` - 63 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 37 edges
6. `SceneEntity` - 35 edges
7. `encode_scene()` - 34 edges
8. `ActionsMixin` - 33 edges
9. `TopicEntity` - 33 edges
10. `trs()` - 32 edges

## Surprising Connections (you probably didn't know these)
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_view_menu_toggle_tracks_the_dock()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_outliner.py → src/mindmap/app/window.py
- `test_edit_menu_has_rearrange_with_ctrl_r()` --calls--> `MainWindow`  [INFERRED]
  tests/unit/test_relayout.py → src/mindmap/app/window.py
- `test_menu_actions_track_stack_state()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py
- `test_text_popup_commit_is_one_undo_step_esc_records_nothing()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (128 total, 37 thin omitted)

### Community 0 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "test_subscene.py"
Cohesion: 0.12
Nodes (11): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+3 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 6 - "ActionsMixin"
Cohesion: 0.08
Nodes (5): ActionsMixin, PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 8 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 9 - "numpy"
Cohesion: 0.15
Nodes (12): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+4 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "mb"
Cohesion: 0.09
Nodes (3): PaintMixin, mb(), test_lighted_asset_feeds_the_shared_light_pool()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "pathlib"
Cohesion: 0.09
Nodes (4): report(), step(), ExportHtmlMixin, SceneOpenMixin

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.15
Nodes (7): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions()

### Community 20 - "OrbitCamera"
Cohesion: 0.06
Nodes (14): OrbitCamera, Gizmo, ray_segment_dist(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position() (+6 more)

### Community 21 - "Client"
Cohesion: 0.07
Nodes (22): base_url(), Cancelled, Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat() (+14 more)

### Community 23 - "subscene.py"
Cohesion: 0.12
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 24 - "pytest"
Cohesion: 0.07
Nodes (21): AssetEntity, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible() (+13 more)

### Community 25 - "OutlinePanel"
Cohesion: 0.18
Nodes (7): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_tree_breaks_down_groups_and_names_every_row(), test_viewport_selection_highlights_the_row()

### Community 26 - "spec_constants.py"
Cohesion: 0.09
Nodes (9): main(), synth_payload(), main(), _depth_mask(), pack_core(), pack_sh(), pack_shape(), SplatGpu (+1 more)

### Community 27 - "test_link_arrows.py"
Cohesion: 0.12
Nodes (18): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+10 more)

### Community 28 - "distill.py"
Cohesion: 0.13
Nodes (19): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), clamp_words(), _clean(), DistillError (+11 more)

### Community 33 - "relayout.py"
Cohesion: 0.12
Nodes (15): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _hue(), _mean_radius(), _num() (+7 more)

### Community 35 - "viewport_paint.py"
Cohesion: 0.22
Nodes (6): arrow(), box_edges(), catmull(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 36 - "main.py"
Cohesion: 0.13
Nodes (14): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+6 more)

### Community 37 - "test_outliner.py"
Cohesion: 0.11
Nodes (15): _asset(), FakeViewport, _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree() (+7 more)

### Community 38 - "bake.py"
Cohesion: 0.23
Nodes (3): _as_list(), entity_text(), TextBaker

### Community 40 - "ImageCanvas"
Cohesion: 0.16
Nodes (3): ImageCanvas, test_canvas_double_click_forwards_fullscreen(), test_canvas_zoom_fit_and_clamps()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "Viewport"
Cohesion: 0.17
Nodes (7): Viewport, vp(), vp(), vp(), vp(), vp(), vp()

### Community 45 - "pipeline.py"
Cohesion: 0.10
Nodes (15): describe(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+7 more)

### Community 46 - "tree2scene.py"
Cohesion: 0.16
Nodes (10): slugify(), build_state(), take(), _hue(), _rgb(), scene_document(), _topic(), _uid() (+2 more)

### Community 47 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 48 - "test_splat_decode.py"
Cohesion: 0.11
Nodes (22): test_text_offset_and_rotation_move_shared_label_for_both_kinds(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored() (+14 more)

### Community 50 - "VideoImportDialog"
Cohesion: 0.08
Nodes (6): analysis_dir(), is_video_path(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_is_video_and_analysis_dir()

### Community 53 - "normalize"
Cohesion: 0.08
Nodes (22): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+14 more)

### Community 54 - "json"
Cohesion: 0.11
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 56 - "test_scene_progress.py"
Cohesion: 0.10
Nodes (12): test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback(), test_load_state_heals_empty_fillers() (+4 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.11
Nodes (9): export_document_html(), _isolated_image_dir(), _make_glb(), read_meta(), ref_off(), test_assets_bake_textures_and_dedupe(), test_images_dedup_identical_bytes(), test_images_embedded_per_owner() (+1 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "audio.py"
Cohesion: 0.09
Nodes (23): plan_chunks(), slice_wav(), wav_duration(), _de_overlap(), transcribe(), _candidates(), salvage_json(), _client_with() (+15 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (11): ASRCancel, ASRError, _cuda_ok(), FasterWhisperBackend, make_backend(), _fw(), _ollama(), _openai() (+3 more)

### Community 61 - "widget.py"
Cohesion: 0.08
Nodes (14): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+6 more)

### Community 62 - "json"
Cohesion: 0.11
Nodes (23): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+15 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 66 - "test_image_store.py"
Cohesion: 0.12
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "main"
Cohesion: 0.18
Nodes (7): look_at(), GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 68 - "ImageUIMixin"
Cohesion: 0.11
Nodes (3): AttachImagesDialog, ImageUIMixin, is_image_path()

### Community 69 - "test_relayout.py"
Cohesion: 0.16
Nodes (18): audit(), _load_video_scene(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive(), test_label_width_heuristic_and_face_callback(), test_plan_is_deterministic() (+10 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.07
Nodes (15): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+7 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "numpy"
Cohesion: 0.21
Nodes (15): rotmat(), make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+7 more)

### Community 74 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 76 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 77 - "test_image_attach.py"
Cohesion: 0.19
Nodes (20): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_gallery_checked_tags_filter() (+12 more)

### Community 78 - "make_icon.py"
Cohesion: 0.19
Nodes (8): _gray(), main(), ssim(), build(), _glow(), main(), _node(), _rounded_tile()

### Community 79 - "outliner.py"
Cohesion: 0.13
Nodes (11): format_tc(), count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic() (+3 more)

### Community 81 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 82 - "htmlexport/__init__.py"
Cohesion: 0.10
Nodes (11): boot_fillers(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_runtime_html() (+3 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.21
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.12
Nodes (8): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps(), test_viewport_seek_source_video()

### Community 86 - "BinView"
Cohesion: 0.27
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "write_stub"
Cohesion: 0.16
Nodes (11): prompt_text(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar(), _entry(), test_pump_quarantines_stub_as_failed() (+3 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "build.py"
Cohesion: 0.21
Nodes (9): box_model(), _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload(), _link_payloads(), _mat() (+1 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 92 - "viewport.py"
Cohesion: 0.06
Nodes (10): PostFxMixin, blur_offsets(), blur_weights(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec (+2 more)

### Community 93 - "ColorPopupMixin"
Cohesion: 0.21
Nodes (4): ColorPopupMixin, as_rgb01(), rgb01_to_hex(), set_component_color()

### Community 94 - "test_video_import_qt.py"
Cohesion: 0.22
Nodes (3): test_dialog_values(), test_worker_run_emits_done_and_error(), win()

### Community 96 - "load_payload"
Cohesion: 0.13
Nodes (9): AssetError, file_sha1(), _has_draco(), load_payload(), embed_images(), _picture_bytes(), test_load_payload(), test_quarantine_paths() (+1 more)

### Community 97 - "trs"
Cohesion: 0.13
Nodes (9): main(), perspective(), trs(), anchor_to_control(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3() (+1 more)

### Community 98 - "PanelSlider"
Cohesion: 0.08
Nodes (19): PanelSlider, component_colors(), _FakePanel, _run(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+11 more)

### Community 99 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 102 - "os"
Cohesion: 0.10
Nodes (16): AudioError, extract_wav(), find_ffmpeg(), _wav_is_target(), build_cmd(), _default_popen(), find_player(), _kind() (+8 more)

### Community 103 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): cube_geometry(), _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats() (+3 more)

### Community 105 - ".rearrange_map"
Cohesion: 0.22
Nodes (4): RelayoutMixin, default_label_width(), face_label_width(), measure()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 109 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 112 - "aabb_visible"
Cohesion: 0.14
Nodes (12): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_bounds_from_parts() (+4 more)

### Community 113 - "viewport.py"
Cohesion: 0.22
Nodes (5): boot_links(), boot_topics(), boot_document(), test_boot_payload_roundtrip_fields(), scene()

### Community 114 - "resolve_asset_nodes"
Cohesion: 0.23
Nodes (4): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes()

### Community 119 - "test_outliner_badge_is_orange_in_column_one"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_badge_is_orange_in_column_one(), __init__()

### Community 121 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.40
Nodes (4): _legacy_scene(), test_attach_survives_legacy_subscene_reload(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (20): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+12 more)

### Community 126 - "TransformAdapter"
Cohesion: 0.24
Nodes (3): TransformAdapter, test_adapter_roundtrip(), test_duplicate_asset_gets_fresh_uid()

### Community 130 - "test_sceneops_sao.py"
Cohesion: 0.11
Nodes (13): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+5 more)

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 995 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `ActionsMixin`, `PickMixin`, `test_fillers.py`, `test_selection_outline.py`, `mb`, `test_undo_history.py`, `pathlib`, `HistoryMixin`, `OrbitCamera`, `pytest`, `test_link_arrows.py`, `normalize`, `viewport_assets.py`, `normalize`, `test_scene_progress.py`, `test_asset_interactivity.py`, `test_video_seek.py`, `viewport.py`, `.rearrange_map`, `OutlineMixin`, `aabb_visible`, `viewport.py`, `ColorPanel`, `test_asset_uid_survives_manifest_roundtrip`, `test_attach_survives_legacy_subscene_reload`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 27 inferred relationships involving `MainWindow` (e.g. with `run()` and `test_c_shortcut_edits_asset_colours()`) actually correct?**
  _`MainWindow` has 27 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_gl_context_discipline.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13852813852813853 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `SceneNavHistory`, `test_undo_history.py`, `pathlib`, `run`, `test_fog_toggle.py`, `subscene.py`, `pytest`, `test_outliner.py`, `VideoImportDialog`, `TextPopupMixin`, `AssetImportDialog`, `normalize`, `._slide`, `test_scene_progress.py`, `ImageUIMixin`, `test_relayout.py`, `test_image_attach.py`, `menubar.py`, `ColorPopupMixin`, `test_video_import_qt.py`, `PanelSlider`, `fullscreen.py`, `test_fullscreen.py`, `viewport_relayout.py`, `AddTopicDialog`, `ColorPanel`, `test_attach_survives_legacy_subscene_reload`, `test_keymap_contract.py`, `._open_edit`, `._rebase_edit`?**
  _High betweenness centrality (0.045) - this node is a cross-community bridge._
- **Are the 39 inferred relationships involving `Viewport` (e.g. with `test_asset_annotations_survive_save_load()` and `test_text_entities_include_ready_labelled_asset()`) actually correct?**
  _`Viewport` has 39 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
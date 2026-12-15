# Graph Report - mindMapPython  (2026-12-15)

## Corpus Check
- 166 files · ~507,521 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 2846 nodes · 5952 edges · 148 communities (101 shown, 47 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 595 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7990bafc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- math
- textgeom.py
- _FakeViewport
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- PickMixin
- test_fillers.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- mb
- OutlineMixin
- test_undo_history.py
- pathlib
- trs
- app_state_at_capture
- run
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- pytest
- AssetEntity
- OutlinePanel
- GpuCache
- test_link_arrows.py
- distill.py
- HistoryMixin
- GalleryWindow
- relayout.py
- mindmapapp
- viewport.py
- normalize
- test_outliner.py
- test_color_popup.py
- TextPanel
- ImageCanvas
- AssetMixin
- test_glb_corpus.py
- PanelSlider
- Viewer
- pipeline.py
- tree2scene.py
- test_pipeline.py
- test_splat_decode.py
- make_icon.py
- sort_depths
- TextPopupMixin
- normalize
- json
- test_scene_progress.py
- test_html_export.py
- test_corpus_schema.py
- salvage_json
- asr.py
- math
- json
- record_edit
- test_asset_interactivity.py
- os
- test_image_store.py
- main
- ImageUIMixin
- OutlinerDock
- test_video_pipeline.py
- OrbitCamera
- numpy
- ProgressOverlay
- test_asset_path_resolution.py
- TopicEntity
- build.py
- test_image_attach.py
- SplatMixin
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
- subscene.py
- mm-pick.js
- TagChipList
- pick_chat
- os
- test_video_import_qt.py
- timecode.py
- blur_weights
- SceneLoadFlow
- pack.py
- test_asr_backends.py
- fullscreen.py
- OrbitCamera
- bake.py
- PoseHistory
- test_fullscreen.py
- VideoImportMixin
- test_stub_quarantine.py
- ClippingDialog
- TransformAdapter
- htmlexport/__init__.py
- test_free_zoom.py
- scan_library
- AddTopicDialog
- ._rebuild
- ColorPanel
- test_clipping.py
- build_plan
- _VideoWorker
- test_keymap_contract.py
- test_splat_integration.py
- test_lighted_asset_feeds_the_shared_light_pool
- history.py
- mm-splat.js
- validate_plan
- test_sceneops_sao.py
- ExportHtmlMixin
- sys
- test_attach_survives_legacy_subscene_reload
- _PaintStub
- .reload
- test_architecture.py
- viewport_relayout.py
- test_free_zoom.py
- test_outliner_badge_is_orange_in_column_one
- OllamaBackend
- .open_scene
- _client_with
- _StubAttachDialog
- diag_filler_load.py
- test_map_windows_reports_zero_topic_windows_without_dropping_others

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 92 edges
2. `Viewport` - 71 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 38 edges
6. `ActionsMixin` - 35 edges
7. `OrbitCamera` - 35 edges
8. `SceneEntity` - 35 edges
9. `TopicEntity` - 35 edges
10. `encode_scene()` - 35 edges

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

## Communities (148 total, 47 thin omitted)

### Community 0 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.14
Nodes (10): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+2 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.07
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "mb"
Cohesion: 0.06
Nodes (13): PaintMixin, test_point_light_uniform_uses_the_light_row(), _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer() (+5 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 16 - "trs"
Cohesion: 0.07
Nodes (21): main(), synth_payload(), main(), main(), look_at(), mb(), perspective(), trs() (+13 more)

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.09
Nodes (19): base_url(), Cancelled, Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, _rank_asr() (+11 more)

### Community 23 - "pytest"
Cohesion: 0.12
Nodes (13): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too() (+5 more)

### Community 24 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 25 - "OutlinePanel"
Cohesion: 0.16
Nodes (6): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 26 - "GpuCache"
Cohesion: 0.28
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 27 - "test_link_arrows.py"
Cohesion: 0.07
Nodes (37): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+29 more)

### Community 28 - "distill.py"
Cohesion: 0.27
Nodes (11): clamp_words(), _clean(), _is_placeholder(), map_topics(), normalize_relation_kind(), _real_title(), _resolve(), _topic_note() (+3 more)

### Community 33 - "relayout.py"
Cohesion: 0.12
Nodes (15): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _hue(), _mean_radius(), _num() (+7 more)

### Community 35 - "viewport.py"
Cohesion: 0.10
Nodes (10): PostFxMixin, _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor() (+2 more)

### Community 36 - "normalize"
Cohesion: 0.13
Nodes (14): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+6 more)

### Community 37 - "test_outliner.py"
Cohesion: 0.11
Nodes (16): _asset(), FakeViewport, _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree() (+8 more)

### Community 38 - "test_color_popup.py"
Cohesion: 0.11
Nodes (17): ColorPopupMixin, as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint() (+9 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 45 - "pipeline.py"
Cohesion: 0.13
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 46 - "tree2scene.py"
Cohesion: 0.16
Nodes (10): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+2 more)

### Community 47 - "test_pipeline.py"
Cohesion: 0.10
Nodes (13): AssetError, file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload() (+5 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.15
Nodes (16): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_opacity_linear_variant() (+8 more)

### Community 49 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 50 - "sort_depths"
Cohesion: 0.12
Nodes (18): aabb_visible(), frustum_planes(), resort_needed(), sort_depths(), sort_order(), home_mvp(), test_culler_basic_visibility(), test_culler_perf_20k_boxes() (+10 more)

### Community 53 - "normalize"
Cohesion: 0.10
Nodes (18): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+10 more)

### Community 54 - "json"
Cohesion: 0.15
Nodes (14): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+6 more)

### Community 56 - "test_scene_progress.py"
Cohesion: 0.09
Nodes (14): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+6 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.10
Nodes (17): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+9 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "salvage_json"
Cohesion: 0.17
Nodes (9): map_windows(), _candidates(), render_window(), salvage_json(), test_salvage_json_fenced_and_prose(), test_salvage_json_plain(), test_salvage_json_prefers_balanced_object(), test_salvage_json_raises_on_garbage() (+1 more)

### Community 60 - "asr.py"
Cohesion: 0.10
Nodes (10): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _openai() (+2 more)

### Community 61 - "math"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 62 - "json"
Cohesion: 0.11
Nodes (20): decode_scene(), dump_scene(), encode_scene(), _euler(), _num_or_none(), _ueuler(), _uv3(), _v() (+12 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "os"
Cohesion: 0.11
Nodes (15): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+7 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "main"
Cohesion: 0.16
Nodes (6): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 69 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.10
Nodes (13): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_pipeline_empty_transcript_raises(), test_pipeline_honours_cancel() (+5 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "numpy"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 74 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 75 - "TopicEntity"
Cohesion: 0.14
Nodes (6): TopicEntity, test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 76 - "build.py"
Cohesion: 0.15
Nodes (11): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+3 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "SplatMixin"
Cohesion: 0.10
Nodes (3): _ema(), SplatMixin, SplatGpu

### Community 81 - "menubar.py"
Cohesion: 0.28
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 82 - "htmlexport/__init__.py"
Cohesion: 0.09
Nodes (9): embed_images(), norm_key(), resolve_link(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_runtime_html(), export_viewport_html() (+1 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.12
Nodes (8): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps(), test_viewport_seek_source_video()

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "write_stub"
Cohesion: 0.17
Nodes (9): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_slugify(), test_stub_never_clobbers_existing_glb() (+1 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "subscene.py"
Cohesion: 0.08
Nodes (18): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node() (+10 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 92 - "pick_chat"
Cohesion: 0.40
Nodes (3): pick_chat(), _size_of(), test_pick_chat_skips_asr_and_embeddings()

### Community 93 - "os"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 94 - "test_video_import_qt.py"
Cohesion: 0.22
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 96 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 97 - "blur_weights"
Cohesion: 0.20
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 99 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 102 - "OrbitCamera"
Cohesion: 0.16
Nodes (9): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis() (+1 more)

### Community 103 - "bake.py"
Cohesion: 0.06
Nodes (12): bounds_from_parts(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb(), BinBuilder, pack_core() (+4 more)

### Community 105 - "PoseHistory"
Cohesion: 0.24
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "VideoImportMixin"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 108 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 113 - "htmlexport/__init__.py"
Cohesion: 0.15
Nodes (11): boot_fillers(), boot_links(), boot_topics(), runtime_from_document(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_env_tune_runtime_hooks() (+3 more)

### Community 114 - "test_free_zoom.py"
Cohesion: 0.21
Nodes (6): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 115 - "scan_library"
Cohesion: 0.20
Nodes (6): matches_tags(), owner_records(), _query_tokens(), scan_library(), search(), tag_counts()

### Community 116 - "AddTopicDialog"
Cohesion: 0.18
Nodes (4): AddTopicDialog, AssetImportDialog, AttachImagesDialog, QHBoxLayout_row()

### Community 117 - "._rebuild"
Cohesion: 0.15
Nodes (11): format_tc(), count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic() (+3 more)

### Community 119 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 120 - "build_plan"
Cohesion: 0.22
Nodes (5): build_plan(), distill(), _plan_is_weak(), DistillError, test_plan_is_weak_flags_single_section_maps()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (20): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+12 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.47
Nodes (6): _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_undo_restore_requeues_pending_splat(), _write_ply()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 129 - "validate_plan"
Cohesion: 0.22
Nodes (7): _plan_from_candidates(), validate_plan(), add_index(), test_plan_from_candidates_groups_topics_into_sections(), test_validate_plan_clamps_and_drops_bogus(), test_validate_plan_requires_sections(), test_validate_plan_string_sections_and_default_prop()

### Community 130 - "test_sceneops_sao.py"
Cohesion: 0.11
Nodes (13): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+5 more)

### Community 132 - "sys"
Cohesion: 0.21
Nodes (3): _gray(), main(), ssim()

### Community 133 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 134 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "viewport_relayout.py"
Cohesion: 0.12
Nodes (5): RelayoutMixin, RelayoutUIMixin, default_label_width(), face_label_width(), measure()

### Community 139 - "test_free_zoom.py"
Cohesion: 0.38
Nodes (4): test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 140 - "test_outliner_badge_is_orange_in_column_one"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_badge_is_orange_in_column_one(), __init__()

### Community 143 - "_client_with"
Cohesion: 0.50
Nodes (4): _client_with(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1040 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **47 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `textgeom.py`, `test_attach_survives_legacy_subscene_reload`, `ActionsMixin`, `PickMixin`, `test_fillers.py`, `viewport_relayout.py`, `.__init__`, `test_selection_outline.py`, `mb`, `OutlineMixin`, `test_undo_history.py`, `pathlib`, `test_fog_toggle.py`, `Gizmo`, `pytest`, `GpuCache`, `test_link_arrows.py`, `HistoryMixin`, `viewport.py`, `AssetMixin`, `test_pipeline.py`, `test_asset_interactivity.py`, `test_asset_path_resolution.py`, `TopicEntity`, `test_image_attach.py`, `SplatMixin`, `test_video_seek.py`, `blur_weights`, `OrbitCamera`, `PoseHistory`, `test_stub_quarantine.py`, `htmlexport/__init__.py`, `test_free_zoom.py`, `test_keymap_contract.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `MainWindow` (e.g. with `run()` and `ClippingDialog`) actually correct?**
  _`MainWindow` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `math` be split into smaller, more focused modules?**
  _Cohesion score 0.14705882352941177 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `ExportHtmlMixin`, `test_attach_survives_legacy_subscene_reload`, `.reload`, `viewport_relayout.py`, `SceneNavHistory`, `.__init__`, `test_free_zoom.py`, `test_undo_history.py`, `pathlib`, `run`, `.act_add_topic`, `test_fog_toggle.py`, `pytest`, `test_link_arrows.py`, `test_outliner.py`, `test_color_popup.py`, `PanelSlider`, `TextPopupMixin`, `._prompt_asset_import`, `normalize`, `._slide`, `test_scene_progress.py`, `ImageUIMixin`, `test_image_attach.py`, `subscene.py`, `test_video_import_qt.py`, `fullscreen.py`, `test_fullscreen.py`, `VideoImportMixin`, `ClippingDialog`, `test_clipping.py`, `test_keymap_contract.py`, `._open_edit`, `._rebase_edit`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `Viewport` (e.g. with `GpuCache` and `TopicEntity`) actually correct?**
  _`Viewport` has 47 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
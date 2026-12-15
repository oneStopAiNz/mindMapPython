# Graph Report - mindMapPython  (2026-12-16)

## Corpus Check
- 173 files · ~521,440 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 2973 nodes · 6211 edges · 141 communities (96 shown, 45 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 635 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d8e12cfa`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- normalize
- textgeom.py
- HistoryMixin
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
- load_payload
- test_undo_history.py
- window.py
- viewport.py
- app_state_at_capture
- run
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- pytest
- AssetEntity
- OutlinerDock
- GpuCache
- test_link_arrows.py
- distill.py
- fullscreen.py
- GalleryWindow
- relayout.py
- mindmapapp
- test_pipeline.py
- .reload
- test_outliner.py
- PanelSlider
- TextPanel
- ImageCanvas
- AssetMixin
- test_glb_corpus.py
- bake.py
- Viewer
- pipeline.py
- tree2scene.py
- test_clipping.py
- test_splat_decode.py
- menubar.py
- sort_depths
- TextPopupMixin
- ._prompt_asset_import
- normalize
- json
- test_scene_progress.py
- test_html_export.py
- test_corpus_schema.py
- test_ai_core.py
- asr.py
- math
- json
- TransformAdapter
- test_asset_interactivity.py
- os
- test_image_store.py
- test_color_popup.py
- ImageUIMixin
- viewport_splats.py
- test_video_pipeline.py
- OrbitCamera
- numpy
- ProgressOverlay
- test_asset_path_resolution.py
- procedural.py
- test_image_attach.py
- viewport_splats.py
- skipif
- GL
- test_outliner.py
- htmlexport/__init__.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- write_stub
- mm-math.js
- test_subscene.py
- mm-pick.js
- TagChipList
- SplatLodMixin
- os
- scan_library
- component_colors
- timecode.py
- blur_weights
- pack.py
- test_asr_backends.py
- FakeViewport
- OrbitCamera
- SplatGpu
- PoseHistory
- test_fullscreen.py
- VideoImportMixin
- history.py
- ClippingDialog
- OrbitCamera
- _Prog
- TopicEntity
- GpuSplatSorter
- attach.py
- AddTopicDialog
- ._rebuild
- ColorPanel
- test_lighted_asset_feeds_the_shared_light_pool
- ExportHtmlMixin
- record_edit
- test_keymap_contract.py
- test_splat_integration.py
- .open_scene
- viewport_relayout.py
- mm-splat.js
- _OutlineTree
- test_sceneops_sao.py
- test_free_zoom.py
- test_fillers_codec_roundtrip
- test_video_import_qt.py
- test_stub_quarantine.py
- _isolated_image_dir
- test_architecture.py
- test_outliner_badge_is_orange_in_column_one
- ray_segment_dist
- SceneLoadFlow
- pathlib

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 94 edges
2. `Viewport` - 65 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 37 edges
6. `SceneEntity` - 35 edges
7. `ActionsMixin` - 35 edges
8. `encode_scene()` - 35 edges
9. `OrbitCamera` - 34 edges
10. `TopicEntity` - 34 edges

## Surprising Connections (you probably didn't know these)
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py
- `test_delete_topic_undo_restores_links_and_selection()` --uses--> `TopicEntity`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/entities.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (141 total, 45 thin omitted)

### Community 0 - "normalize"
Cohesion: 0.13
Nodes (14): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+6 more)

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
Cohesion: 0.16
Nodes (10): _draw_cube(), _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them() (+2 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (21): OutlineMixin, _v(), _click(), _Ctx, _Fbo, _node(), _Obj, _picks() (+13 more)

### Community 12 - "mb"
Cohesion: 0.06
Nodes (12): PaintMixin, _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array() (+4 more)

### Community 13 - "load_payload"
Cohesion: 0.15
Nodes (7): AssetError, file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_stub_glb_is_quarantined_as_stub(), test_dragon_ply_real_capture()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.12
Nodes (4): report(), step(), SceneOpenMixin, is_video_path()

### Community 16 - "viewport.py"
Cohesion: 0.05
Nodes (23): main(), main(), boot_links(), boot_topics(), PostFxMixin, look_at(), mb(), perspective() (+15 more)

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "run"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 21 - "Client"
Cohesion: 0.07
Nodes (22): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+14 more)

### Community 23 - "pytest"
Cohesion: 0.10
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+7 more)

### Community 24 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 25 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 26 - "GpuCache"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 27 - "test_link_arrows.py"
Cohesion: 0.06
Nodes (37): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+29 more)

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.08
Nodes (19): RelayoutMixin, _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure() (+11 more)

### Community 35 - "test_pipeline.py"
Cohesion: 0.20
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 37 - "test_outliner.py"
Cohesion: 0.22
Nodes (10): _asset(), _key(), _qt(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_view_menu_toggle_tracks_the_dock(), _topic() (+2 more)

### Community 38 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "bake.py"
Cohesion: 0.07
Nodes (15): AssetBaker, box_model(), entity_text(), _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), TextBaker, BinBuilder (+7 more)

### Community 45 - "pipeline.py"
Cohesion: 0.13
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 46 - "tree2scene.py"
Cohesion: 0.16
Nodes (10): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+2 more)

### Community 47 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 48 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 49 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 50 - "sort_depths"
Cohesion: 0.11
Nodes (14): resort_needed(), sort_depths(), sort_order(), scene(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 53 - "normalize"
Cohesion: 0.10
Nodes (17): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+9 more)

### Community 54 - "json"
Cohesion: 0.14
Nodes (16): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+8 more)

### Community 56 - "test_scene_progress.py"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.08
Nodes (23): boot_document(), export_document_html(), export_scene_html(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene() (+15 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "test_ai_core.py"
Cohesion: 0.13
Nodes (15): plan_chunks(), _candidates(), salvage_json(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text() (+7 more)

### Community 60 - "asr.py"
Cohesion: 0.06
Nodes (13): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+5 more)

### Community 61 - "math"
Cohesion: 0.07
Nodes (15): rotmat(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values() (+7 more)

### Community 62 - "json"
Cohesion: 0.12
Nodes (20): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+12 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "os"
Cohesion: 0.19
Nodes (10): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _make_wav(), test_find_ffmpeg_env_points_at_nothing() (+2 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "test_color_popup.py"
Cohesion: 0.21
Nodes (11): set_component_color(), _PaintStub, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently(), test_point_light_uniform_uses_the_light_row(), test_rgb_forms_all_land_on_the_same_component(), test_roundtrip_preserves_three_distinct_colours() (+3 more)

### Community 69 - "viewport_splats.py"
Cohesion: 0.07
Nodes (12): main(), synth_payload(), _ema(), splat_cull_params(), _depth_mask(), _set(), draw_command(), _barrier() (+4 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "numpy"
Cohesion: 0.07
Nodes (31): attr_cpu(), make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+23 more)

### Community 74 - "test_asset_path_resolution.py"
Cohesion: 0.24
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 76 - "procedural.py"
Cohesion: 0.19
Nodes (8): _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 77 - "test_image_attach.py"
Cohesion: 0.06
Nodes (38): _gray(), main(), ssim(), build(), _glow(), main(), _node(), _rounded_tile() (+30 more)

### Community 79 - "skipif"
Cohesion: 0.25
Nodes (5): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_quarantine_paths(), test_readd_of_loaded_asset_becomes_ready()

### Community 81 - "test_outliner.py"
Cohesion: 0.18
Nodes (7): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_tree_breaks_down_groups_and_names_every_row(), test_viewport_selection_highlights_the_row()

### Community 82 - "htmlexport/__init__.py"
Cohesion: 0.09
Nodes (12): boot_fillers(), embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta() (+4 more)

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

### Community 89 - "test_subscene.py"
Cohesion: 0.08
Nodes (18): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node() (+10 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "TagChipList"
Cohesion: 0.17
Nodes (3): TagChipList, TagFilterPanel, tag_counts()

### Community 93 - "os"
Cohesion: 0.22
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 94 - "scan_library"
Cohesion: 0.40
Nodes (3): matches_tags(), _query_tokens(), search()

### Community 96 - "component_colors"
Cohesion: 0.16
Nodes (6): ColorPopupMixin, as_rgb01(), component_colors(), rgb01_to_hex(), test_main_window_apply_closes_popup_and_maps_colours(), test_saved_scene_keeps_the_applied_overrides()

### Community 97 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 99 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "FakeViewport"
Cohesion: 0.18
Nodes (5): FakeViewport, _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles()

### Community 102 - "OrbitCamera"
Cohesion: 0.16
Nodes (9): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis() (+1 more)

### Community 103 - "SplatGpu"
Cohesion: 0.08
Nodes (8): _as_list(), _splat_world_aabb(), SplatGpu, pack_core(), pack_sh(), pack_shape(), tile_width(), test_splat_payload_bakes_exact_gpu_bytes()

### Community 105 - "PoseHistory"
Cohesion: 0.24
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "VideoImportMixin"
Cohesion: 0.10
Nodes (3): VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 111 - "OrbitCamera"
Cohesion: 0.20
Nodes (6): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once()

### Community 113 - "TopicEntity"
Cohesion: 0.12
Nodes (5): TopicEntity, test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula(), _FakeViewport

### Community 114 - "GpuSplatSorter"
Cohesion: 0.10
Nodes (12): GpuSplatSorter, _ctx430(), _payload(), test_gpu_cull_is_repeatable_without_a_cpu_sync(), test_gpu_cull_matches_the_numpy_oracle(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket() (+4 more)

### Community 117 - "._rebuild"
Cohesion: 0.15
Nodes (9): count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic(), test_scene_signature_detects_time_change() (+1 more)

### Community 121 - "record_edit"
Cohesion: 0.14
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (20): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+12 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.15
Nodes (13): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once() (+5 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 130 - "test_sceneops_sao.py"
Cohesion: 0.17
Nodes (10): ground_plane_hit(), tour_step(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement() (+2 more)

### Community 131 - "test_free_zoom.py"
Cohesion: 0.38
Nodes (4): test_act_free_zoom_keeps_checkable_in_sync(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 132 - "test_fillers_codec_roundtrip"
Cohesion: 0.40
Nodes (3): fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip()

### Community 133 - "test_video_import_qt.py"
Cohesion: 0.17
Nodes (4): analysis_dir(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "test_outliner_badge_is_orange_in_column_one"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_badge_is_orange_in_column_one(), __init__()

### Community 140 - "pathlib"
Cohesion: 0.15
Nodes (4): main(), measure(), pct(), splats_settled()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1100 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **45 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `test_free_zoom.py`, `test_video_import_qt.py`, `SceneNavHistory`, `pathlib`, `test_undo_history.py`, `window.py`, `run`, `test_fog_toggle.py`, `pytest`, `test_link_arrows.py`, `fullscreen.py`, `.reload`, `test_outliner.py`, `PanelSlider`, `test_clipping.py`, `menubar.py`, `TextPopupMixin`, `._prompt_asset_import`, `normalize`, `._slide`, `test_scene_progress.py`, `test_color_popup.py`, `ImageUIMixin`, `test_image_attach.py`, `test_subscene.py`, `component_colors`, `FakeViewport`, `test_fullscreen.py`, `VideoImportMixin`, `ClippingDialog`, `AddTopicDialog`, `ExportHtmlMixin`, `test_keymap_contract.py`, `test_splat_integration.py`, `._open_edit`, `._rebase_edit`, `viewport_relayout.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 37 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `normalize` be split into smaller, more focused modules?**
  _Cohesion score 0.12857142857142856 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `test_scene_progress.py` to `HistoryMixin`, `MainWindow`, `ActionsMixin`, `PickMixin`, `test_fillers.py`, `test_stub_quarantine.py`, `test_selection_outline.py`, `mb`, `test_undo_history.py`, `window.py`, `viewport.py`, `test_fog_toggle.py`, `Gizmo`, `pytest`, `GpuCache`, `test_link_arrows.py`, `relayout.py`, `AssetMixin`, `normalize`, `test_asset_interactivity.py`, `test_asset_path_resolution.py`, `test_image_attach.py`, `viewport_splats.py`, `skipif`, `test_video_seek.py`, `SplatLodMixin`, `blur_weights`, `OrbitCamera`, `OrbitCamera`, `test_splat_integration.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 40 inferred relationships involving `Viewport` (e.g. with `test_asset_annotations_survive_save_load()` and `test_text_entities_include_ready_labelled_asset()`) actually correct?**
  _`Viewport` has 40 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
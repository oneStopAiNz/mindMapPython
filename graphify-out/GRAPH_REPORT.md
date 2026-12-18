# Graph Report - mindMapPython  (2026-12-18)

## Corpus Check
- 233 files · ~801,321 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3734 nodes · 7874 edges · 194 communities (124 shown, 70 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 754 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8888c63f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.py
- textgeom.py
- test_asset_annotations.py
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- SplatMixin
- viewport_splats.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- numpy
- test_undo_history.py
- pyside6_qtcore
- test_subscene.py
- GpuTimer
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- test_sceneops_sao.py
- SplatAtlasGpu
- widget.py
- ._rebuild
- distill.py
- fullscreen.py
- GalleryWindow
- relayout.py
- mindmapapp
- mb
- WalkController
- viewport_paint.py
- json
- TextPanel
- collect.py
- AssetMixin
- test_glb_corpus.py
- splatatlas_gpu.py
- Viewer
- pipeline.py
- test_splat_refine.py
- ProgressOverlay
- test_splat_decode.py
- test_outliner.py
- test_sog_lod.py
- AssetImportDialog
- test_splat_bundle.py
- test_splat_atlas_gpu.py
- normalize_tags
- test_link_arrows.py
- test_html_export.py
- test_corpus_schema.py
- test_ai_core.py
- asr.py
- ProgressOverlay
- .__init__
- resolve_mode
- test_asset_interactivity.py
- TopicEntity
- test_image_store.py
- resolve_asset_nodes
- ImageUIMixin
- PickMixin
- test_video_pipeline.py
- OrbitCamera
- audio.py
- draw_command
- test_splat_attr.py
- normalize
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- test_splat_sh_degree.py
- GL
- make_icon.py
- test_gl_context_discipline.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- stubglb.py
- mm-pick.js
- history.py
- SplatBundleMixin
- PanelSlider
- Viewport
- image_path
- tree2scene.py
- test_gizmo.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- SplatRefineMixin
- history.py
- TransformAdapter
- test_fullscreen.py
- block_boxes
- TagChipList
- ClippingDialog
- test_attach_survives_legacy_subscene_reload
- test_splat_atlas_mode.py
- SplatGpu
- test_video_import_qt.py
- htmlexport/__init__.py
- Tween
- HistoryMixin
- test_splat_lod_bundles_config.py
- .__init__
- lod_diag.py
- PoseHistory
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- test_color_popup.py
- bake.py
- GpuSplatSorter
- ImageCanvas
- mm-splat.js
- record_edit
- math
- test_asset_path_resolution.py
- OutlineMixin
- build.py
- test_stub_quarantine.py
- VideoImportDialog
- test_architecture.py
- OrbitCamera
- FakeViewport
- AtlasDraw
- test_link_arrows.py
- viewport_postfx.py
- test_splat_cull.py
- test_walk_mode.py
- OutlinerDock
- test_splat_lod_cap_state_and_cancel
- build_text_mesh
- .part_tint
- AddTopicDialog
- json
- spec_constants.py
- BinBuilder
- SplatUploadMixin
- GpuCache
- pathlib
- SplatAtlasMixin
- TypeFace
- _FakeAtlas
- TextPopupMixin
- bench_splat_fps.py
- os
- blur_weights
- images.py
- FakeCtx
- _VideoWorker
- _OutlineTree
- _StubAttachDialog
- test_lighted_asset_feeds_the_shared_light_pool
- fade_table
- .read_splats
- camera.py
- trs
- live_words
- run
- _FakeViewport
- LinkHelperAdapter
- keymap.py
- export_html.py
- entry_kind
- test_dragon_ply_real_capture
- scene_signature
- test_text_size_scales_shared_transform_for_both_kinds
- test_gizmo_size_shortcuts_exist
- test_detail_switch_drops_sort_snapshots
- test_splat_detail_menu_contract
- test_splat_lod_cap_menu_contract
- win

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 99 edges
2. `Viewport` - 77 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 39 edges
6. `AssetEntity` - 37 edges
7. `SceneEntity` - 35 edges
8. `ActionsMixin` - 35 edges
9. `encode_scene()` - 35 edges
10. `OrbitCamera` - 34 edges

## Surprising Connections (you probably didn't know these)
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_canvas_double_click_forwards_fullscreen()` --uses--> `ImageCanvas`  [INFERRED]
  tests/unit/test_image_attach.py → src/mindmap/app/image_canvas.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (194 total, 70 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.07
Nodes (28): boot_links(), boot_topics(), check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui() (+20 more)

### Community 1 - "textgeom.py"
Cohesion: 0.09
Nodes (14): _band(), _bevel_levels(), _bevel_vec(), _ensure_winding(), _offset_ring(), _ring_movements(), classify_rings(), _clean_ring() (+6 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.13
Nodes (12): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too(), test_t_popup_apply_bakes_absolute_and_adds_up() (+4 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "viewport_splats.py"
Cohesion: 0.05
Nodes (26): atlas_mode(), block_cull_boxes(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes() (+18 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.16
Nodes (10): _draw_cube(), _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them() (+2 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.21
Nodes (4): AssetEntity, test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 13 - "numpy"
Cohesion: 0.07
Nodes (49): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+41 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "pyside6_qtcore"
Cohesion: 0.08
Nodes (10): report(), step(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog(), count_label() (+2 more)

### Community 16 - "test_subscene.py"
Cohesion: 0.08
Nodes (18): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node() (+10 more)

### Community 17 - "GpuTimer"
Cohesion: 0.09
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.16
Nodes (9): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis() (+1 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.09
Nodes (18): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+10 more)

### Community 23 - "time"
Cohesion: 0.07
Nodes (12): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run() (+4 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.11
Nodes (13): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+5 more)

### Community 25 - "SplatAtlasGpu"
Cohesion: 0.11
Nodes (6): SplatAtlasGpu, _sub(), _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 26 - "widget.py"
Cohesion: 0.15
Nodes (7): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_pick_button_nearest(), test_splash_mesh_half_disc()

### Community 27 - "._rebuild"
Cohesion: 0.29
Nodes (3): display_name(), one_line(), add_topic()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.09
Nodes (18): _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure(), footprint() (+10 more)

### Community 37 - "viewport_paint.py"
Cohesion: 0.14
Nodes (7): anchor_to_control(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 38 - "json"
Cohesion: 0.10
Nodes (20): decode_scene(), dump_scene(), encode_scene(), _euler(), _num_or_none(), _ueuler(), _uv3(), _v() (+12 more)

### Community 40 - "collect.py"
Cohesion: 0.12
Nodes (6): boot_fillers(), norm_key(), resolve_link(), runtime_from_document(), SceneLibrary, _build_meta()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "splatatlas_gpu.py"
Cohesion: 0.10
Nodes (10): bytes_per_splat(), _depth_mask(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_splat_payload_bakes_exact_gpu_bytes() (+2 more)

### Community 45 - "pipeline.py"
Cohesion: 0.10
Nodes (16): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+8 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (31): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_failed_record_does_not_block_later_requests() (+23 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.16
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 49 - "test_outliner.py"
Cohesion: 0.17
Nodes (14): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree() (+6 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.05
Nodes (30): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+22 more)

### Community 51 - "AssetImportDialog"
Cohesion: 0.22
Nodes (3): AssetImportDialog, split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "test_splat_atlas_gpu.py"
Cohesion: 0.13
Nodes (6): _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels()

### Community 54 - "normalize_tags"
Cohesion: 0.21
Nodes (8): add_tag(), _norm_owner(), normalize_tags(), read_record(), rebind_owner(), remove_tag(), set_tags(), write_record()

### Community 56 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (16): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+8 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "test_ai_core.py"
Cohesion: 0.11
Nodes (18): plan_chunks(), _candidates(), salvage_json(), _client_with(), transport(), test_cancel_between_units(), test_clamp_words(), test_client_tags_and_chat_json() (+10 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 62 - ".__init__"
Cohesion: 0.15
Nodes (9): config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density() (+1 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "TopicEntity"
Cohesion: 0.14
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "resolve_asset_nodes"
Cohesion: 0.20
Nodes (5): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "audio.py"
Cohesion: 0.14
Nodes (12): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _default_popen(), _picture_bytes() (+4 more)

### Community 73 - "draw_command"
Cohesion: 0.12
Nodes (9): GpuDenseSorter, draw_command(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties(), test_dense_legacy_api_still_works() (+1 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (10): attr_cpu(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle(), test_indirect_count_is_the_sort_survivor_count() (+2 more)

### Community 75 - "normalize"
Cohesion: 0.15
Nodes (12): _annotation(), derive_uid(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms(), test_derive_uid_is_stable_and_distinct() (+4 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.20
Nodes (8): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), unproject(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.19
Nodes (6): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.14
Nodes (16): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+8 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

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

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "stubglb.py"
Cohesion: 0.17
Nodes (8): ensure_plan_assets(), slugify(), _stub_mesh(), StubError, write_stub(), test_slugify(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 92 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "image_path"
Cohesion: 0.24
Nodes (6): delete_image(), image_path(), images_dir(), import_image(), import_images(), sidecar_path()

### Community 97 - "tree2scene.py"
Cohesion: 0.20
Nodes (8): build_state(), take(), _hue(), _rgb(), scene_document(), _topic(), _uid(), link_helper()

### Community 98 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "SplatRefineMixin"
Cohesion: 0.13
Nodes (4): block_priority(), SplatRefineMixin, view_forward(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "block_boxes"
Cohesion: 0.09
Nodes (8): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_boxes(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 110 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.21
Nodes (11): _clip(), _make_vp(), _mirror_nodes(), _oracle(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_config_validator_rejects_unknown_atlas(), test_live_words_matches_the_bit_array_oracle() (+3 more)

### Community 112 - "SplatGpu"
Cohesion: 0.08
Nodes (17): main(), synth_payload(), main(), SplatGpu, resort_needed(), sort_depths(), sort_order(), scene() (+9 more)

### Community 114 - "htmlexport/__init__.py"
Cohesion: 0.09
Nodes (12): embed_images(), runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider(), _b64_stream_write(), _gzip_bytes(), _html_head() (+4 more)

### Community 115 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 117 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 119 - "lod_diag.py"
Cohesion: 0.10
Nodes (14): node(), RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done() (+6 more)

### Community 120 - "PoseHistory"
Cohesion: 0.22
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.11
Nodes (11): Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_global_keys_suppressed_while_popup_open(), test_jump_video_key_bound() (+3 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.20
Nodes (11): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once(), test_splat_fit_persists_and_is_not_refit_on_reload() (+3 more)

### Community 124 - "test_color_popup.py"
Cohesion: 0.08
Nodes (22): ColorPopupMixin, as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), test_hex_roundtrip(), _PaintStub (+14 more)

### Community 125 - "bake.py"
Cohesion: 0.09
Nodes (11): AssetError, file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload() (+3 more)

### Community 126 - "GpuSplatSorter"
Cohesion: 0.08
Nodes (13): main(), look_at(), _barrier(), GpuSplatSorter, _probe_barrier(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket() (+5 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 130 - "math"
Cohesion: 0.13
Nodes (7): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent(), test_fan_layout_matches_spec_arc()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 133 - "build.py"
Cohesion: 0.14
Nodes (13): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+5 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.10
Nodes (4): analysis_dir(), VideoImportDialog, VideoImportMixin, test_is_video_and_analysis_dir()

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "OrbitCamera"
Cohesion: 0.18
Nodes (7): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 140 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (19): audit(), _load_video_scene(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive(), test_label_width_heuristic_and_face_callback(), test_plan_is_deterministic() (+11 more)

### Community 142 - "test_splat_cull.py"
Cohesion: 0.14
Nodes (8): _drive(), _open(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_warm_pass_respects_the_upload_budget(), test_warm_pass_uploads_drawn_records_without_visibility(), _WarmCache, _WarmRec

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - "build_text_mesh"
Cohesion: 0.16
Nodes (12): build_text_mesh(), face(), test_bevel_direction(), test_dimensions_sane(), test_empty_message_yields_none(), test_glyph_upright(), test_mesh_generation_caps_oriented(), test_mesh_orientation_outward() (+4 more)

### Community 149 - "json"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 150 - "spec_constants.py"
Cohesion: 0.14
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 154 - "GpuCache"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 155 - "pathlib"
Cohesion: 0.07
Nodes (6): _gray(), main(), ssim(), main(), settle(), main()

### Community 160 - "TypeFace"
Cohesion: 0.21
Nodes (4): _Glyph, _glyph_regions(), TypeFace, test_advance_and_space()

### Community 164 - "bench_splat_fps.py"
Cohesion: 0.29
Nodes (5): lod_converged(), main(), measure(), pct(), splats_settled()

### Community 165 - "os"
Cohesion: 0.24
Nodes (8): format_tc(), build_cmd(), find_player(), _kind(), launch(), _os_startfile(), topic_badge(), test_build_cmd_per_player()

### Community 166 - "blur_weights"
Cohesion: 0.22
Nodes (4): blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 167 - "images.py"
Cohesion: 0.19
Nodes (6): matches_tags(), owner_records(), _query_tokens(), scan_library(), search(), tag_counts()

### Community 168 - "FakeCtx"
Cohesion: 0.22
Nodes (5): FakeCtx, FakeTex, _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics()

### Community 173 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 176 - "camera.py"
Cohesion: 0.32
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 177 - "trs"
Cohesion: 0.14
Nodes (10): block_distances(), trs(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range() (+2 more)

### Community 178 - "live_words"
Cohesion: 0.29
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 179 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 184 - "entry_kind"
Cohesion: 0.50
Nodes (3): entry_kind(), test_manifest_sniffs_a_bundle_as_a_splat(), test_entry_kind_explicit_and_extension()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1385 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **70 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `main.py`, `test_asset_annotations.py`, `test_asset_path_resolution.py`, `OutlineMixin`, `MainWindow`, `ActionsMixin`, `SplatMixin`, `viewport_splats.py`, `OrbitCamera`, `test_stub_quarantine.py`, `test_selection_outline.py`, `test_link_arrows.py`, `viewport_postfx.py`, `test_undo_history.py`, `pyside6_qtcore`, `OrbitCamera`, `test_fog_toggle.py`, `Gizmo`, `SplatUploadMixin`, `SplatAtlasMixin`, `mb`, `blur_weights`, `AssetMixin`, `test_splat_refine.py`, `test_sog_lod.py`, `test_splat_bundle.py`, `test_link_arrows.py`, `.__init__`, `test_asset_interactivity.py`, `PickMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `history.py`, `SplatBundleMixin`, `SplatRefineMixin`, `block_boxes`, `test_attach_survives_legacy_subscene_reload`, `HistoryMixin`, `.__init__`, `_ema`, `test_splat_integration.py`, `bake.py`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06956521739130435 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `main.py`, `test_asset_annotations.py`, `VideoImportDialog`, `SceneNavHistory`, `test_link_arrows.py`, `test_undo_history.py`, `pyside6_qtcore`, `test_subscene.py`, `test_walk_mode.py`, `test_fog_toggle.py`, `AddTopicDialog`, `time`, `fullscreen.py`, `._open_edit`, `TextPopupMixin`, `bench_splat_fps.py`, `camera.py`, `test_outliner.py`, `AssetImportDialog`, `run`, `._slide`, `export_html.py`, `._rebase_edit`, `test_splat_detail_menu_contract`, `test_splat_lod_cap_menu_contract`, `win`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `history.py`, `PanelSlider`, `Viewport`, `test_fullscreen.py`, `ClippingDialog`, `test_attach_survives_legacy_subscene_reload`, `.__init__`, `lod_diag.py`, `test_keymap_contract.py`, `test_color_popup.py`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `run()`) actually correct?**
  _`Viewport` has 46 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09032258064516129 - nodes in this community are weakly interconnected._
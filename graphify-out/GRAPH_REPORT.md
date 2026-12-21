# Graph Report - mindMapPython  (2026-12-22)

## Corpus Check
- 272 files · ~917,696 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4419 nodes · 9366 edges · 205 communities (146 shown, 59 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 793 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d1189bc`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- audio.py
- numpy
- TopicEntity
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- splatattr.py
- splatsort.py
- test_pipeline.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- test_undo_history.py
- window.py
- SplatMixin
- test_subtitles.py
- test_camera.py
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- test_gizmo.py
- test_sceneops_sao.py
- re
- time
- viewport_diag.py
- distill.py
- fullscreen.py
- build.py
- GalleryWindow
- EntityMetaDialog
- relayout.py
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- tree2scene.py
- TextPanel
- typeface.py
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- outline_view.py
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- test_sog_lod_select.py
- test_splat_bundle.py
- build_text_mesh
- images.py
- draw_command
- test_relayout.py
- test_html_export.py
- GpuSplatSorter
- test_walk_rise.py
- asr.py
- timecode.py
- .__init__
- PanelSlider
- test_asset_interactivity.py
- json
- test_image_store.py
- subscene.py
- ImageUIMixin
- test_gl_context_discipline.py
- test_video_pipeline.py
- OrbitCamera
- look_at
- PaintMixin
- test_splat_attr.py
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- splatatlas_gpu.py
- GL
- make_icon.py
- math
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- test_ai_core.py
- test_splat_cull.py
- ColorPopupMixin
- test_scene_progress.py
- pack.py
- test_color_popup.py
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SplatAtlasMixin
- SplatGpu
- test_fullscreen.py
- build_thoughtmap.py
- archive_scene_copy
- ClippingDialog
- build.py
- test_splat_atlas_mode.py
- WalkController
- Tween
- entity_meta.py
- TopicEntity
- HistoryMixin
- _spread_no_overlap
- GpuCache
- diag_scene_stall.py
- test_entity_meta.py
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- spec_constants.py
- stage
- TagChipList
- widget.py
- mm-splat.js
- SceneLoadFlow
- topicbox.py
- test_asset_path_resolution.py
- run
- TransformAdapter
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- SplatBundleMixin
- ollama.py
- test_splat_render.py
- SplatLodMixin
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- AssetImportDialog
- AtlasDraw
- htmlexport/__init__.py
- ColorPanel
- time
- test_glinfo.py
- test_distill_truncation.py
- .reload
- RelayoutTuningDialog
- AddTopicDialog
- OutlineMixin
- viewport_actions.py
- test_video_import_qt.py
- test_distill_structure.py
- test_corpus_schema.py
- image_path
- TextPopupMixin
- stage
- AssetError
- _PaintStub
- glinfo.py
- pathlib
- outliner.py
- FakeViewport
- scene_json.py
- test_pure_select.py
- test_relayout_tuning.py
- pipeline.py
- test_splat_atlas_gpu.py
- OllamaBackend
- viewport_splats.py
- FakeClient
- AssetJobMixin
- PostFxMixin
- test_architecture.py
- _FakePanel
- videojump.py
- parse_text
- SplatAtlasGpu
- _real_title
- leaves
- make_sog_lod_fixture.py
- SpyDict
- OrbitCamera
- SplatUploadMixin
- .rearrange_map
- skipif
- test_splat_lod_cap_state_and_cancel
- entry_kind
- bundle
- test_video_import_qt.py
- _WeakReduceClient
- _StubAttachDialog
- RelayoutUIMixin
- test_map_windows_reports_zero_topic_windows_without_dropping_others

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 101 edges
2. `Viewport` - 86 edges
3. `Viewer` - 54 edges
4. `SceneEntity` - 45 edges
5. `encode_scene()` - 44 edges
6. `GalleryWindow` - 40 edges
7. `trs()` - 40 edges
8. `AssetEntity` - 39 edges
9. `TopicEntity` - 39 edges
10. `OutlinePanel` - 37 edges

## Surprising Connections (you probably didn't know these)
- `test_set_entity_meta_any_kind_and_undo()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_entity_meta.py → src/mindmap/app/viewport.py
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (205 total, 59 thin omitted)

### Community 0 - "audio.py"
Cohesion: 0.12
Nodes (14): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _de_overlap(), transcribe() (+6 more)

### Community 1 - "numpy"
Cohesion: 0.12
Nodes (27): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+19 more)

### Community 2 - "TopicEntity"
Cohesion: 0.09
Nodes (15): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+7 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "splatattr.py"
Cohesion: 0.12
Nodes (5): main(), synth_payload(), _ph(), _barrier(), _probe_barrier()

### Community 8 - "splatsort.py"
Cohesion: 0.12
Nodes (14): kept_count(), resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 9 - "test_pipeline.py"
Cohesion: 0.12
Nodes (14): block_cull_boxes(), aabb_visible(), bounds_from_parts(), frustum_planes(), main(), _Rec, run(), home_mvp() (+6 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.07
Nodes (20): _v(), _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.07
Nodes (8): report(), step(), EntityPanelMixin, SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 17 - "test_subtitles.py"
Cohesion: 0.20
Nodes (12): find(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated(), test_find_single_foreign_name_is_taken(), test_pipeline_auto_detects_subtitles(), test_pipeline_explicit_bad_subtitles_raise() (+4 more)

### Community 18 - "test_camera.py"
Cohesion: 0.15
Nodes (9): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis() (+1 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.12
Nodes (13): Client, ModelMissing, OllamaError, ServerDown, transport(), test_cancel_between_units(), test_chat_json_retries_when_server_rejects_think(), transport() (+5 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.07
Nodes (18): done(), ground_plane_hit(), LinkHelperAdapter, place_at_marker(), PoseHistory, resolve_place(), tour_step(), test_ground_hit_basic() (+10 more)

### Community 25 - "re"
Cohesion: 0.14
Nodes (14): clamp_words(), _clean(), map_topics(), normalize_relation_kind(), _resolve(), _topic_note(), _topic_title(), validate_links() (+6 more)

### Community 26 - "time"
Cohesion: 0.08
Nodes (11): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run() (+3 more)

### Community 27 - "viewport_diag.py"
Cohesion: 0.06
Nodes (12): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance() (+4 more)

### Community 28 - "distill.py"
Cohesion: 0.11
Nodes (14): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_outline(), _plan_is_weak() (+6 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "build.py"
Cohesion: 0.10
Nodes (18): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+10 more)

### Community 33 - "relayout.py"
Cohesion: 0.13
Nodes (11): build_tree(), effective_times(), _forest(), _hue(), link_graph(), order_children(), plan(), _postorder() (+3 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (15): PickMixin, anchor_to_control(), _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals() (+7 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.17
Nodes (14): export_scene_html(), _viewport_payload_provider(), _bundle_scene(), _entry(), _export(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level() (+6 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.13
Nodes (10): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _topic(), _uid() (+2 more)

### Community 40 - "typeface.py"
Cohesion: 0.13
Nodes (12): _ensure_winding(), _glyph_regions(), classify_rings(), _clean_ring(), _flatten_cubic(), _flatten_quad(), point_in_poly(), signed_area() (+4 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.05
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "normalize"
Cohesion: 0.07
Nodes (26): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), snap(), attempt() (+18 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.13
Nodes (17): _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+9 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.09
Nodes (27): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_level_switch_cross_fades_the_old_record_out(), test_a_not_yet_resident_blend_partner_only_prefetches() (+19 more)

### Community 47 - "outline_view.py"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.12
Nodes (18): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+10 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.05
Nodes (29): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+21 more)

### Community 51 - "test_sog_lod_select.py"
Cohesion: 0.10
Nodes (22): _pick(), test_a_missing_level_is_never_chosen(), test_a_slow_sweep_changes_level_at_most_once_per_threshold(), test_area_shrinks_with_distance_and_behind_eye_has_negative_depth(), test_band_holds_the_coarser_level_when_refining_is_not_yet_allowed(), test_band_holds_the_finer_level_when_within_25_percent_over_target(), test_budget_coarsens_the_farthest_leaves_first(), test_budget_is_not_touched_when_it_fits() (+14 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.16
Nodes (19): _add(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds(), test_deleting_the_parent_drops_its_chunk_nodes() (+11 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.08
Nodes (18): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _Glyph, _offset_ring(), _ring_movements(), face() (+10 more)

### Community 54 - "images.py"
Cohesion: 0.13
Nodes (16): add_tag(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens() (+8 more)

### Community 55 - "draw_command"
Cohesion: 0.19
Nodes (11): unpack_rows(), draw_command(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties(), test_dense_legacy_api_still_works() (+3 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.12
Nodes (24): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+16 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.06
Nodes (27): _export_quit(), boot_document(), export_document_html(), stats_report(), _isolated_image_dir(), _make_glb(), read_meta(), ref_off() (+19 more)

### Community 58 - "GpuSplatSorter"
Cohesion: 0.10
Nodes (9): GpuDenseSorter, GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo() (+1 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.10
Nodes (10): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _openai() (+2 more)

### Community 61 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 62 - ".__init__"
Cohesion: 0.11
Nodes (13): boot_fillers(), boot_links(), boot_topics(), config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget() (+5 more)

### Community 63 - "PanelSlider"
Cohesion: 0.20
Nodes (3): PanelSlider, test_every_queued_panel_gets_its_own_target(), test_slide_never_overshoots()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "json"
Cohesion: 0.12
Nodes (21): main(), repo_root(), decode_scene(), dump_scene(), encode_scene(), _ueuler(), _uv3(), corpus_files() (+13 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 69 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.13
Nodes (16): test_html_export_payload_carries_meta(), _dense_plan(), _mini_plan(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map(), test_dense_import_has_no_overlapping_footprints() (+8 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "look_at"
Cohesion: 0.13
Nodes (3): _pick_band(), splat_ray_hits(), SplatPickMixin

### Community 73 - "PaintMixin"
Cohesion: 0.10
Nodes (3): PaintMixin, mb(), cube_geometry()

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (15): attr_cpu(), _h16(), visible_mask(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program() (+7 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.09
Nodes (32): derive_uid(), _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid() (+24 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.09
Nodes (25): OutlinePanel, _key(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport() (+17 more)

### Community 79 - "splatatlas_gpu.py"
Cohesion: 0.10
Nodes (19): bytes_per_splat(), _sub(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_payload_packs_with_the_gpu_packers() (+11 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "math"
Cohesion: 0.13
Nodes (7): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent(), test_fan_layout_matches_spec_arc()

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
Cohesion: 0.09
Nodes (13): fillers_from_json(), fillers_to_json(), _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop() (+5 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "run"
Cohesion: 0.13
Nodes (13): _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk(), _dprog() (+5 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "test_ai_core.py"
Cohesion: 0.13
Nodes (8): plan_chunks(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text(), test_plan_chunks_coverage_and_overlap(), test_plan_chunks_short_input_is_single_window()

### Community 92 - "test_splat_cull.py"
Cohesion: 0.13
Nodes (10): bundle(), _drive(), _open(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_warm_pass_respects_the_upload_budget(), test_warm_pass_uploads_drawn_records_without_visibility(), vp() (+2 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.09
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_color_popup.py"
Cohesion: 0.18
Nodes (15): component_colors(), set_component_color(), _run(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours() (+7 more)

### Community 98 - "lod_diag.py"
Cohesion: 0.10
Nodes (14): node(), RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (11): ctx(), _render(), test_env_var_selects_the_file(), test_file_value_is_read(), test_invalid_degree_is_rejected(), test_lower_degree_changes_the_picture(), test_oracle_degree_equals_zeroed_higher_bands(), test_partial_file_keeps_other_defaults() (+3 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "build_thoughtmap.py"
Cohesion: 0.15
Nodes (17): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+9 more)

### Community 108 - "archive_scene_copy"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 110 - "build.py"
Cohesion: 0.09
Nodes (6): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb(), BinBuilder

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 113 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 114 - "entity_meta.py"
Cohesion: 0.08
Nodes (13): MetaMixin, _annotation(), _xyz(), _line(), norm_doc(), norm_lines(), read_documents(), read_notes() (+5 more)

### Community 115 - "TopicEntity"
Cohesion: 0.13
Nodes (7): TopicEntity, test_entities_are_dict_compatible(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain(), vp(), win()

### Community 116 - "HistoryMixin"
Cohesion: 0.15
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 117 - "_spread_no_overlap"
Cohesion: 0.18
Nodes (8): _spread_no_overlap(), _asset_extent(), _compact(), footprint(), _mean_radius(), _num(), _overlap_hits(), _pack()

### Community 118 - "GpuCache"
Cohesion: 0.18
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 119 - "diag_scene_stall.py"
Cohesion: 0.15
Nodes (8): finish(), log(), mk(), w(), ms(), _probe(), run(), traced_watch()

### Community 120 - "test_entity_meta.py"
Cohesion: 0.11
Nodes (10): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_plan_survives_full_codec_and_decodes_meta(), test_set_entity_meta_any_kind_and_undo() (+2 more)

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.08
Nodes (15): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+7 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.14
Nodes (14): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once() (+6 more)

### Community 124 - "spec_constants.py"
Cohesion: 0.07
Nodes (18): main(), look_at(), perspective(), trs(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec (+10 more)

### Community 125 - "stage"
Cohesion: 0.17
Nodes (8): GpuTimer, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples(), test_quarantine_parse_kind()

### Community 127 - "widget.py"
Cohesion: 0.15
Nodes (7): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_pick_button_nearest(), test_splash_mesh_half_disc()

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 130 - "topicbox.py"
Cohesion: 0.17
Nodes (6): box_scale(), message(), text_hexc(), text_size(), wrap(), add()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "run"
Cohesion: 0.36
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.09
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 139 - "ollama.py"
Cohesion: 0.15
Nodes (8): base_url(), _http_hint(), is_asr_model(), pick_chat(), _rank_asr(), _size_of(), test_pick_chat_skips_asr_and_embeddings(), test_rank_asr_prefers_large()

### Community 140 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 142 - "SplatRefineMixin"
Cohesion: 0.13
Nodes (4): block_priority(), SplatRefineMixin, view_forward(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AssetImportDialog"
Cohesion: 0.16
Nodes (6): AssetImportDialog, QHBoxLayout_row(), is_video_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_is_video_and_analysis_dir()

### Community 146 - "AtlasDraw"
Cohesion: 0.12
Nodes (7): AtlasDraw, live_diff(), live_words(), _depth_mask(), _set(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 147 - "htmlexport/__init__.py"
Cohesion: 0.06
Nodes (15): ExportHtmlMixin, embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta() (+7 more)

### Community 149 - "time"
Cohesion: 0.27
Nodes (5): lod_converged(), main(), measure(), pct(), splats_settled()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "image_path"
Cohesion: 0.33
Nodes (4): delete_image(), image_path(), images_dir(), sidecar_path()

### Community 164 - "AssetError"
Cohesion: 0.11
Nodes (9): _load_payload_sync(), AssetError, file_sha1(), _has_draco(), load_payload(), bake_bundle_payload(), test_load_payload(), test_quarantine_paths() (+1 more)

### Community 165 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 166 - "glinfo.py"
Cohesion: 0.20
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 167 - "pathlib"
Cohesion: 0.08
Nodes (5): _gray(), main(), ssim(), main(), settle()

### Community 168 - "outliner.py"
Cohesion: 0.13
Nodes (11): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+3 more)

### Community 169 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 170 - "scene_json.py"
Cohesion: 0.21
Nodes (7): as_rgb01(), _euler(), hex_to_rgb01(), _num_or_none(), rgb01_to_hex(), test_hex_roundtrip(), test_saved_scene_keeps_the_applied_overrides()

### Community 173 - "test_relayout_tuning.py"
Cohesion: 0.26
Nodes (9): _edit_actions(), _open_dlg(), pos_of(), test_auto_off_release_does_not_move(), test_dialog_rearrange_leaves_camera_put(), test_menu_entry_opens_single_instance(), test_rearrange_consumes_tuning(), test_reset_and_shuffle() (+1 more)

### Community 174 - "pipeline.py"
Cohesion: 0.12
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 175 - "test_splat_atlas_gpu.py"
Cohesion: 0.12
Nodes (7): texel_runs(), _covered(), FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 177 - "viewport_splats.py"
Cohesion: 0.10
Nodes (10): atlas_mode(), _ema(), _slim_key(), splat_cull_params(), atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint() (+2 more)

### Community 178 - "FakeClient"
Cohesion: 0.17
Nodes (6): FakeClient, test_pipeline_empty_transcript_raises(), test_pipeline_honours_cancel(), test_pipeline_reuses_cached_transcript(), test_pipeline_run_end_to_end(), fake_extract()

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 185 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 186 - "parse_text"
Cohesion: 0.17
Nodes (9): _clean_line(), load(), parse_text(), _seconds(), test_load_handles_bom_and_crlf(), test_parse_dedupes_consecutive_identical_cues(), test_parse_empty_on_garbage(), test_parse_srt_numbering_comma_millis_and_dashes() (+1 more)

### Community 188 - "_real_title"
Cohesion: 0.28
Nodes (7): _plan_from_candidates(), format_candidates(), _is_placeholder(), _real_title(), _render_digest(), test_placeholder_filter_drops_echoed_schema_text(), test_plan_from_candidates_groups_topics_into_sections()

### Community 189 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 190 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 192 - "OrbitCamera"
Cohesion: 0.17
Nodes (8): OrbitCamera, test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 194 - ".rearrange_map"
Cohesion: 0.29
Nodes (3): default_label_width(), face_label_width(), measure()

### Community 195 - "skipif"
Cohesion: 0.29
Nodes (4): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_readd_of_loaded_asset_becomes_ready()

### Community 197 - "entry_kind"
Cohesion: 0.50
Nodes (3): entry_kind(), test_manifest_sniffs_a_bundle_as_a_splat(), test_entry_kind_explicit_and_extension()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1663 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **59 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `TopicEntity`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_pipeline.py`, `test_selection_outline.py`, `SplatLodMixin`, `SplatRefineMixin`, `window.py`, `SplatMixin`, `test_undo_history.py`, `test_camera.py`, `test_fog_toggle.py`, `Gizmo`, `OutlineMixin`, `viewport_diag.py`, `viewport_actions.py`, `PickMixin`, `WalkController`, `AssetMixin`, `normalize`, `test_pure_select.py`, `test_splat_refine.py`, `test_link_arrows.py`, `AssetJobMixin`, `PostFxMixin`, `test_splat_bundle.py`, `test_relayout.py`, `.__init__`, `test_asset_interactivity.py`, `SplatUploadMixin`, `skipif`, `bundle`, `look_at`, `PaintMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `test_splat_cull.py`, `SplatAtlasMixin`, `entity_meta.py`, `TopicEntity`, `HistoryMixin`, `GpuCache`, `test_entity_meta.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `audio.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `AssetImportDialog`, `htmlexport/__init__.py`, `test_fog_toggle.py`, `time`, `RelayoutTuningDialog`, `AddTopicDialog`, `time`, `fullscreen.py`, `TextPopupMixin`, `FakeViewport`, `scene_json.py`, `normalize`, `._slide`, `test_relayout.py`, `test_walk_rise.py`, `PanelSlider`, `OrbitCamera`, `subscene.py`, `ImageUIMixin`, `._open_edit`, `test_video_import_qt.py`, `RelayoutUIMixin`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `ColorPopupMixin`, `test_scene_progress.py`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `ClippingDialog`, `TopicEntity`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.12162162162162163 - nodes in this community are weakly interconnected._
- **Why does `PickMixin` connect `PickMixin` to `test_scene_progress.py`, `test_splat_pick.py`, `spec_constants.py`, `.__init__`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
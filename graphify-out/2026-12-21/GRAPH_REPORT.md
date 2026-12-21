# Graph Report - mindMapPython  (2026-12-21)

## Corpus Check
- 259 files · ~904,362 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4222 nodes · 8959 edges · 182 communities (129 shown, 53 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 778 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2c04207f`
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
- draw_command
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatGpu
- test_subtitles.py
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- test_gizmo.py
- test_sceneops_sao.py
- test_splat_cull.py
- time
- viewport_diag.py
- distill.py
- fullscreen.py
- viewport_paint.py
- GalleryWindow
- relayout.py
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- tree2scene.py
- TextPanel
- splatatlas_gpu.py
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- Tween
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- TopicEntity
- test_splat_bundle.py
- build_text_mesh
- images.py
- BinBuilder
- TopicEntity
- test_html_export.py
- subscene.py
- test_walk_rise.py
- asr.py
- bake.py
- viewport_splat_atlas.py
- record_edit
- test_asset_interactivity.py
- encode_scene
- test_image_store.py
- .set_clipping
- ImageUIMixin
- image_path
- test_video_pipeline.py
- OrbitCamera
- spec_constants.py
- test_gl_context_discipline.py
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
- LinkHelperAdapter
- ref
- Viewport
- pack.py
- test_color_popup.py
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- FakeFbo
- test_priority_uploads_go_centre_first
- timecode.py
- test_fullscreen.py
- build_thoughtmap.py
- archive_scene_copy
- ClippingDialog
- build.py
- test_splat_atlas_mode.py
- WalkController
- RelayoutTuningDialog
- SplatPickMixin
- test_pipeline.py
- HistoryMixin
- RelayoutMixin
- test_dragon_ply_real_capture
- _isolated_image_dir
- RefineStatus
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- splatprof.py
- _AddHost
- TagChipList
- PoseHistory
- mm-splat.js
- .open_scene
- vp
- test_asset_path_resolution.py
- run
- TransformAdapter
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- SplatBundleMixin
- splatsort.py
- GpuSplatSorter
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- htmlexport/__init__.py
- ColorPanel
- time
- test_glinfo.py
- .reload
- SplatUploadMixin
- pytest
- test_video_import_qt.py
- AtlasDraw
- test_corpus_schema.py
- TextPopupMixin
- OutlineMixin
- glinfo.py
- pathlib
- outliner.py
- _OutlineTree
- bootscene.py
- SplatLodMixin
- test_pure_select.py
- _StubAttachDialog
- stubglb.py
- make_sog_lod_fixture.py
- FakeViewport
- test_architecture.py
- videojump.py
- RelayoutMixin
- FakeTex
- test_splat_order.py
- camera.py
- test_fillers_codec_roundtrip
- _A

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 98 edges
2. `Viewport` - 81 edges
3. `Viewer` - 53 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 40 edges
6. `AssetEntity` - 38 edges
7. `encode_scene()` - 38 edges
8. `TopicEntity` - 37 edges
9. `OutlinePanel` - 37 edges
10. `SceneEntity` - 35 edges

## Surprising Connections (you probably didn't know these)
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_dialog_reset_restores_defaults()` --uses--> `MainWindow`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/app/window.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (182 total, 53 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.09
Nodes (19): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), _picture_bytes() (+11 more)

### Community 1 - "numpy"
Cohesion: 0.08
Nodes (43): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+35 more)

### Community 2 - "TopicEntity"
Cohesion: 0.10
Nodes (14): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+6 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.16
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "draw_command"
Cohesion: 0.08
Nodes (15): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _barrier(), _probe_barrier(), _ctx430(), _read_ic() (+7 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.07
Nodes (8): report(), step(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog(), RelayoutUIMixin

### Community 17 - "test_subtitles.py"
Cohesion: 0.08
Nodes (23): _clean_line(), find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match() (+15 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.14
Nodes (14): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+6 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.12
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (22): base_url(), Cancelled, Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat() (+14 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.12
Nodes (12): ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk() (+4 more)

### Community 25 - "test_splat_cull.py"
Cohesion: 0.10
Nodes (14): block_boxes(), block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box() (+6 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "viewport_diag.py"
Cohesion: 0.08
Nodes (8): Binding, box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 28 - "distill.py"
Cohesion: 0.09
Nodes (31): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), _candidates(), clamp_words(), _clean() (+23 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "viewport_paint.py"
Cohesion: 0.12
Nodes (8): PostFxMixin, anchor_to_control(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 33 - "relayout.py"
Cohesion: 0.10
Nodes (18): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _forest(), _hue(), link_graph() (+10 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (14): PickMixin, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored() (+6 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.13
Nodes (17): main(), _viewport_payload_provider(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta() (+9 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.16
Nodes (10): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+2 more)

### Community 40 - "splatatlas_gpu.py"
Cohesion: 0.05
Nodes (23): vram_slots(), bytes_per_splat(), SplatAtlasGpu, _sub(), texel_runs(), _depth_mask(), pack_core(), pack_sh() (+15 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.08
Nodes (29): splat_face_normal(), splat_ray_hit(), _disc(), _model(), _payload(), _project(), _StubWalk, test_centred_splat_wins_inside_the_front_shell() (+21 more)

### Community 43 - "normalize"
Cohesion: 0.07
Nodes (30): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+22 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.15
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.11
Nodes (25): _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_level_switch_cross_fades_the_old_record_out(), test_a_not_yet_resident_blend_partner_only_prefetches() (+17 more)

### Community 47 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link(), test_double_click_release_via_handler() (+8 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (22): _encode_expmap(), _meta(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_invalid_json_is_a_parse_error(), test_leaf_bounds_contain_their_splats_in_the_raw_frame(), test_malformed_documents_raise_parse_errors() (+14 more)

### Community 51 - "TopicEntity"
Cohesion: 0.14
Nodes (6): TopicEntity, test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.12
Nodes (16): add_tag(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens() (+8 more)

### Community 55 - "BinBuilder"
Cohesion: 0.10
Nodes (5): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), BinBuilder

### Community 56 - "TopicEntity"
Cohesion: 0.09
Nodes (34): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+26 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (31): boot_document(), export_document_html(), export_scene_html(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene() (+23 more)

### Community 58 - "subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.11
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "bake.py"
Cohesion: 0.10
Nodes (8): AssetError, file_sha1(), _has_draco(), load_payload(), _as_list(), bake_bundle_payload(), test_load_payload(), test_stub_glb_is_quarantined_as_stub()

### Community 62 - "viewport_splat_atlas.py"
Cohesion: 0.05
Nodes (16): atlas_mode(), SplatAtlasMixin, _slim_key(), splat_cull_params(), config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes() (+8 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "encode_scene"
Cohesion: 0.11
Nodes (20): decode_scene(), dump_scene(), encode_scene(), _euler(), _num_or_none(), _ueuler(), _uv3(), _v() (+12 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 69 - "image_path"
Cohesion: 0.39
Nodes (4): delete_image(), image_path(), images_dir(), sidecar_path()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.11
Nodes (12): _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises(), test_pipeline_reuses_cached_transcript() (+4 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "spec_constants.py"
Cohesion: 0.07
Nodes (20): main(), main(), _splat_world_aabb(), look_at(), perspective(), trs(), CameraSpec, ControlsSpec (+12 more)

### Community 73 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (15): attr_cpu(), _h16(), visible_mask(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program() (+7 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.09
Nodes (25): OutlinePanel, _key(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport() (+17 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.13
Nodes (16): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+8 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "math"
Cohesion: 0.08
Nodes (14): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+6 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.08
Nodes (14): _ASR, _Chat, _minimal_state(), _row_map(), walk(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_reports_seekable_once() (+6 more)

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
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 93 - "ref"
Cohesion: 0.33
Nodes (4): full(), index(), ref(), test_a_failed_record_does_not_block_later_requests()

### Community 94 - "Viewport"
Cohesion: 0.08
Nodes (14): Viewport, vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence() (+6 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_color_popup.py"
Cohesion: 0.05
Nodes (28): ColorPopupMixin, PanelSlider, as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), test_hex_roundtrip() (+20 more)

### Community 98 - "lod_diag.py"
Cohesion: 0.22
Nodes (10): node(), main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+2 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 105 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "build_thoughtmap.py"
Cohesion: 0.12
Nodes (20): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+12 more)

### Community 108 - "archive_scene_copy"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 110 - "build.py"
Cohesion: 0.14
Nodes (12): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+4 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 114 - "SplatPickMixin"
Cohesion: 0.13
Nodes (3): _pick_band(), splat_ray_hits(), SplatPickMixin

### Community 115 - "test_pipeline.py"
Cohesion: 0.08
Nodes (18): aabb_visible(), bounds_from_parts(), frustum_planes(), GpuCache, FakeGpu, home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest() (+10 more)

### Community 116 - "HistoryMixin"
Cohesion: 0.14
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 120 - "RefineStatus"
Cohesion: 0.20
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.09
Nodes (13): Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open() (+5 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "splatprof.py"
Cohesion: 0.22
Nodes (4): atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint()

### Community 125 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 127 - "PoseHistory"
Cohesion: 0.42
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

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
Cohesion: 0.07
Nodes (5): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 140 - "splatsort.py"
Cohesion: 0.11
Nodes (15): kept_count(), resort_needed(), sort_depths(), sort_order(), view_resort_needed(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera() (+7 more)

### Community 141 - "GpuSplatSorter"
Cohesion: 0.11
Nodes (10): main(), synth_payload(), GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics() (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.08
Nodes (8): block_distances(), block_priority(), SplatRefineMixin, view_forward(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 147 - "htmlexport/__init__.py"
Cohesion: 0.06
Nodes (16): boot_fillers(), ExportHtmlMixin, embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary (+8 more)

### Community 149 - "time"
Cohesion: 0.10
Nodes (11): lod_converged(), main(), measure(), pct(), splats_settled(), lod_level_stats(), ply_stats(), stats() (+3 more)

### Community 152 - ".reload"
Cohesion: 0.13
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 155 - "pytest"
Cohesion: 0.36
Nodes (6): _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.20
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 159 - "AtlasDraw"
Cohesion: 0.13
Nodes (6): AtlasDraw, live_diff(), live_words(), _set(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 166 - "glinfo.py"
Cohesion: 0.23
Nodes (5): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib()

### Community 167 - "pathlib"
Cohesion: 0.07
Nodes (7): main(), repo_root(), _gray(), main(), ssim(), main(), settle()

### Community 168 - "outliner.py"
Cohesion: 0.13
Nodes (11): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+3 more)

### Community 169 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 170 - "bootscene.py"
Cohesion: 0.32
Nodes (3): boot_links(), boot_topics(), scene()

### Community 171 - "SplatLodMixin"
Cohesion: 0.14
Nodes (3): SplatLodMixin, _ema(), span()

### Community 174 - "stubglb.py"
Cohesion: 0.18
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 176 - "make_sog_lod_fixture.py"
Cohesion: 0.24
Nodes (8): load(), main(), crop(), naive_decode(), save_lossless(), test_missing_texture_is_not_found(), test_undersized_texture_is_rejected(), test_wrong_chunk_version_is_rejected()

### Community 178 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 185 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 186 - "RelayoutMixin"
Cohesion: 0.29
Nodes (3): default_label_width(), face_label_width(), measure()

### Community 190 - "test_splat_order.py"
Cohesion: 0.25
Nodes (6): _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 192 - "camera.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 195 - "test_fillers_codec_roundtrip"
Cohesion: 0.40
Nodes (3): fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1581 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **53 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `._close_edit`, `htmlexport/__init__.py`, `test_fog_toggle.py`, `time`, `._open_edit`, `time`, `._rebase_edit`, `test_video_import_qt.py`, `fullscreen.py`, `TextPopupMixin`, `normalize`, `FakeViewport`, `._slide`, `TopicEntity`, `subscene.py`, `test_walk_rise.py`, `camera.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `OutlinePanel`, `Viewport`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `ClippingDialog`, `RelayoutTuningDialog`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08906882591093117 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `test_asset_path_resolution.py`, `vp`, `MainWindow`, `ActionsMixin`, `mb`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `viewport_splat_refine.py`, `window.py`, `SplatGpu`, `test_undo_history.py`, `htmlexport/__init__.py`, `Gizmo`, `time`, `test_fog_toggle.py`, `SplatUploadMixin`, `test_splat_cull.py`, `viewport_diag.py`, `viewport_paint.py`, `PickMixin`, `OutlineMixin`, `WalkController`, `AssetMixin`, `SplatLodMixin`, `normalize`, `test_pure_select.py`, `test_link_arrows.py`, `test_splat_bundle.py`, `TopicEntity`, `viewport_splat_atlas.py`, `test_asset_interactivity.py`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `.mouseMoveEvent`, `SplatPickMixin`, `test_pipeline.py`, `HistoryMixin`, `RelayoutMixin`, `test_splat_integration.py`, `PoseHistory`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.08245981830887492 - nodes in this community are weakly interconnected._
- **Why does `ProgressOverlay` connect `ProgressOverlay` to `archive_scene_copy`, `MainWindow`, `Viewport`, `window.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
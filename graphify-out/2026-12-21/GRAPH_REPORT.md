# Graph Report - mindMapPython  (2026-12-21)

## Corpus Check
- 260 files · ~906,433 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4252 nodes · 9025 edges · 182 communities (129 shown, 53 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 781 edges (avg confidence: 0.89)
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
- viewport.py
- PanelSlider
- test_asset_interactivity.py
- encode_scene
- test_image_store.py
- subscene.py
- ImageUIMixin
- test_outliner.py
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
- SplatGpu
- LinkHelperAdapter
- ColorPopupMixin
- Viewport
- pack.py
- test_color_popup.py
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- FakeFbo
- SplatAtlasMixin
- timecode.py
- test_fullscreen.py
- build_thoughtmap.py
- archive_scene_copy
- ClippingDialog
- build.py
- test_splat_atlas_mode.py
- WalkController
- RelayoutTuningDialog
- block_distances
- GpuCache
- HistoryMixin
- RelayoutMixin
- .write_scene
- RefineStatus
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- viewport_splats.py
- stage
- TagChipList
- PoseHistory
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
- resolve_asset_nodes
- splatsort.py
- menubar.py
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- live_words
- htmlexport/__init__.py
- ColorPanel
- time
- test_glinfo.py
- split_supported
- SplatUploadMixin
- AssetImportDialog
- pytest
- history.py
- test_video_import_qt.py
- PostFxMixin
- splatatlas_gpu.py
- test_corpus_schema.py
- _compact
- TextPopupMixin
- leaves
- glinfo.py
- pathlib
- outliner.py
- _OutlineTree
- SplatLodMixin
- test_pure_select.py
- stubglb.py
- make_sog_lod_fixture.py
- FakeViewport
- test_architecture.py
- videojump.py
- _spread_no_overlap
- FakeTex
- OrbitCamera
- test_fillers_codec_roundtrip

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
10. `OrbitCamera` - 35 edges

## Surprising Connections (you probably didn't know these)
- `test_validate_plan_clamps_and_drops_bogus()` --calls--> `validate_plan()`  [INFERRED]
  tests/unit/test_video_pipeline.py → src/mindmap/ai/plan_schema.py
- `test_validate_plan_requires_sections()` --calls--> `validate_plan()`  [INFERRED]
  tests/unit/test_video_pipeline.py → src/mindmap/ai/plan_schema.py
- `test_validate_plan_string_sections_and_default_prop()` --calls--> `validate_plan()`  [INFERRED]
  tests/unit/test_video_pipeline.py → src/mindmap/ai/plan_schema.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (182 total, 53 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.11
Nodes (18): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+10 more)

### Community 1 - "numpy"
Cohesion: 0.07
Nodes (49): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+41 more)

### Community 2 - "TopicEntity"
Cohesion: 0.08
Nodes (17): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+9 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "draw_command"
Cohesion: 0.06
Nodes (16): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _barrier(), GpuSplatSorter, _probe_barrier(), _ctx430() (+8 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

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
Cohesion: 0.09
Nodes (3): report(), step(), SceneOpenMixin

### Community 17 - "test_subtitles.py"
Cohesion: 0.09
Nodes (22): find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated() (+14 more)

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
Cohesion: 0.08
Nodes (22): base_url(), Cancelled, Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat() (+14 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.12
Nodes (12): ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk() (+4 more)

### Community 25 - "test_splat_cull.py"
Cohesion: 0.09
Nodes (16): block_boxes(), block_cull_boxes(), lod_level_stats(), ply_stats(), stats(), run(), _drive(), _open() (+8 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "viewport_diag.py"
Cohesion: 0.11
Nodes (6): box_vertices(), LodRingsMixin, sphere_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 28 - "distill.py"
Cohesion: 0.08
Nodes (30): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), _candidates(), clamp_words(), _clean() (+22 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "viewport_paint.py"
Cohesion: 0.14
Nodes (9): _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control() (+1 more)

### Community 33 - "relayout.py"
Cohesion: 0.13
Nodes (11): build_tree(), effective_times(), _forest(), _hue(), link_graph(), order_children(), plan(), _postorder() (+3 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (14): PickMixin, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored() (+6 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.20
Nodes (12): _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level(), test_bundle_broken_index_is_quarantined() (+4 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.13
Nodes (10): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _topic(), _uid() (+2 more)

### Community 40 - "splatatlas_gpu.py"
Cohesion: 0.07
Nodes (14): SplatAtlasGpu, _sub(), texel_runs(), pack_shape(), _covered(), FakeCtx, _naive(), _payload() (+6 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.05
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "normalize"
Cohesion: 0.06
Nodes (33): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+25 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (18): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+10 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (31): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_level_switch_cross_fades_the_old_record_out() (+23 more)

### Community 47 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+8 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.05
Nodes (31): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+23 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.11
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 56 - "TopicEntity"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.06
Nodes (31): boot_document(), export_document_html(), export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off() (+23 more)

### Community 58 - "subscene.py"
Cohesion: 0.12
Nodes (11): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+3 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "bake.py"
Cohesion: 0.05
Nodes (19): AssetError, file_sha1(), _has_draco(), load_payload(), embed_images(), _picture_bytes(), _as_list(), _heal_and_seat() (+11 more)

### Community 62 - "viewport.py"
Cohesion: 0.10
Nodes (14): boot_fillers(), boot_links(), boot_topics(), config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget() (+6 more)

### Community 63 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "encode_scene"
Cohesion: 0.11
Nodes (23): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+15 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "subscene.py"
Cohesion: 0.13
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 69 - "test_outliner.py"
Cohesion: 0.15
Nodes (16): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree() (+8 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.07
Nodes (23): _de_overlap(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+15 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "spec_constants.py"
Cohesion: 0.04
Nodes (23): main(), synth_payload(), main(), main(), _pick_band(), splat_ray_hits(), SplatPickMixin, look_at() (+15 more)

### Community 73 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (14): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+6 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.09
Nodes (30): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), _StubAttachDialog, test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid() (+22 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.12
Nodes (13): OutlinePanel, test_activating_a_row_flies_the_camera(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_glyph_delegate_paints_the_icon_column(), test_glyph_icons_keep_transparent_margins(), test_icon_column_glyph_differentiates_families(), test_renames_propagate_on_the_next_poll() (+5 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.12
Nodes (19): pack_sh(), sh_stride(), test_payload_packs_with_the_gpu_packers(), ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file() (+11 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "math"
Cohesion: 0.08
Nodes (13): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values() (+5 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.09
Nodes (13): _ASR, _Chat, _minimal_state(), _row_map(), walk(), test_codec_frozen_key_order_holds_without_time(), test_hover_hint_reports_seekable_once(), test_outliner_seek_stamp_is_orange_in_the_time_column() (+5 more)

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
Cohesion: 0.11
Nodes (13): _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk(), _dprog() (+5 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 93 - "ColorPopupMixin"
Cohesion: 0.19
Nodes (4): ColorPopupMixin, as_rgb01(), rgb01_to_hex(), test_saved_scene_keeps_the_applied_overrides()

### Community 94 - "Viewport"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_color_popup.py"
Cohesion: 0.14
Nodes (15): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours() (+7 more)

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
Cohesion: 0.25
Nodes (10): die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec(), main(), topic_message() (+2 more)

### Community 108 - "archive_scene_copy"
Cohesion: 0.09
Nodes (13): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), _StubViewport, _StubWin, test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none() (+5 more)

### Community 110 - "build.py"
Cohesion: 0.15
Nodes (10): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+2 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 114 - "block_distances"
Cohesion: 0.16
Nodes (5): DiagMixin, block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box()

### Community 115 - "GpuCache"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 117 - "RelayoutMixin"
Cohesion: 0.22
Nodes (3): RelayoutMixin, face_label_width(), measure()

### Community 118 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 120 - "RefineStatus"
Cohesion: 0.23
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.08
Nodes (14): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+6 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "viewport_splats.py"
Cohesion: 0.05
Nodes (22): atlas_mode(), block_priority(), view_forward(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts() (+14 more)

### Community 127 - "PoseHistory"
Cohesion: 0.22
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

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
Cohesion: 0.07
Nodes (5): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 139 - "resolve_asset_nodes"
Cohesion: 0.27
Nodes (3): AssetBaker, _resolve_asset_file(), resolve_asset_nodes()

### Community 140 - "splatsort.py"
Cohesion: 0.09
Nodes (20): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order() (+12 more)

### Community 141 - "menubar.py"
Cohesion: 0.28
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - "live_words"
Cohesion: 0.25
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 147 - "htmlexport/__init__.py"
Cohesion: 0.07
Nodes (13): norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_viewport_html(), _viewport_payload_provider() (+5 more)

### Community 149 - "time"
Cohesion: 0.17
Nodes (7): lod_converged(), main(), measure(), pct(), splats_settled(), main(), _Rec

### Community 150 - "test_glinfo.py"
Cohesion: 0.12
Nodes (3): RelayoutUIMixin, test_clamp_cache_bytes(), test_dead_probe_degrades_to_none()

### Community 155 - "pytest"
Cohesion: 0.19
Nodes (7): GpuTimer, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.20
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 159 - "splatatlas_gpu.py"
Cohesion: 0.09
Nodes (8): AtlasDraw, bytes_per_splat(), _depth_mask(), _set(), pack_core(), tile_width(), test_splat_payload_bakes_exact_gpu_bytes(), test_bytes_per_splat_matches_the_three_textures()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "_compact"
Cohesion: 0.33
Nodes (4): _compact(), _mean_radius(), _overlap_hits(), _pack()

### Community 163 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 166 - "glinfo.py"
Cohesion: 0.20
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 167 - "pathlib"
Cohesion: 0.09
Nodes (7): main(), repo_root(), _gray(), main(), ssim(), main(), settle()

### Community 168 - "outliner.py"
Cohesion: 0.13
Nodes (11): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+3 more)

### Community 169 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 174 - "stubglb.py"
Cohesion: 0.10
Nodes (9): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), ExportHtmlMixin, test_stub_never_clobbers_existing_glb() (+1 more)

### Community 176 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 185 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 186 - "_spread_no_overlap"
Cohesion: 0.24
Nodes (6): _spread_no_overlap(), _asset_extent(), default_label_width(), footprint(), _num(), test_dense_import_has_no_overlapping_footprints()

### Community 192 - "OrbitCamera"
Cohesion: 0.15
Nodes (10): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band() (+2 more)

### Community 195 - "test_fillers_codec_roundtrip"
Cohesion: 0.40
Nodes (3): fillers_from_json(), fillers_to_json(), test_fillers_codec_roundtrip()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1594 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **53 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `mb`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `SplatRefineMixin`, `window.py`, `SplatGpu`, `test_undo_history.py`, `OrbitCamera`, `htmlexport/__init__.py`, `Gizmo`, `test_fog_toggle.py`, `SplatUploadMixin`, `test_splat_cull.py`, `viewport_diag.py`, `PostFxMixin`, `PickMixin`, `WalkController`, `AssetMixin`, `SplatLodMixin`, `test_pure_select.py`, `test_splat_refine.py`, `test_sog_lod.py`, `test_splat_bundle.py`, `TopicEntity`, `bake.py`, `viewport.py`, `test_asset_interactivity.py`, `spec_constants.py`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatAtlasMixin`, `block_distances`, `HistoryMixin`, `RelayoutMixin`, `test_splat_integration.py`, `PoseHistory`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10588235294117647 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `AddTopicDialog`, `test_fog_toggle.py`, `time`, `test_glinfo.py`, `AssetImportDialog`, `time`, `fullscreen.py`, `test_video_import_qt.py`, `TextPopupMixin`, `normalize`, `stubglb.py`, `._slide`, `TopicEntity`, `test_walk_rise.py`, `PanelSlider`, `OrbitCamera`, `subscene.py`, `ImageUIMixin`, `test_outliner.py`, `test_clipping.py`, `test_image_attach.py`, `ColorPopupMixin`, `Viewport`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `ClippingDialog`, `RelayoutTuningDialog`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.0715846994535519 - nodes in this community are weakly interconnected._
- **Why does `SplatAtlasMixin` connect `SplatAtlasMixin` to `splatatlas_gpu.py`, `test_splat_atlas_mode.py`, `Viewport`, `pytest`, `viewport_splats.py`, `stage`, `viewport.py`, `splatatlas_gpu.py`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
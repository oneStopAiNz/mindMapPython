# Graph Report - mindMapPython  (2026-12-20)

## Corpus Check
- 255 files · ~897,014 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4145 nodes · 8799 edges · 185 communities (130 shown, 55 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 767 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `64adca58`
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
- SplatMixin
- test_gl_context_discipline.py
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
- test_pick_splat_overlap.py
- tree2scene.py
- TextPanel
- SplatAtlasGpu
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
- splatatlas_gpu.py
- test_splat_bundle.py
- build_text_mesh
- images.py
- BinBuilder
- TopicEntity
- test_html_export.py
- viewport_splat_refine.py
- test_walk_rise.py
- asr.py
- SplatGpu
- viewport.py
- trs
- test_asset_interactivity.py
- json
- test_image_store.py
- OrbitCamera
- ImageUIMixin
- test_scene_update.py
- test_video_pipeline.py
- OrbitCamera
- spec_constants.py
- look_at
- test_splat_attr.py
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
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
- widget.py
- SplatBundleMixin
- test_color_popup.py
- Viewport
- htmlexport/__init__.py
- PanelSlider
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- _OutlineTree
- bake.py
- timecode.py
- test_fullscreen.py
- build_thoughtmap.py
- archive_scene_copy
- ClippingDialog
- build.py
- test_splat_atlas_mode.py
- videojump.py
- RelayoutTuningDialog
- SplatPickMixin
- GpuCache
- HistoryMixin
- SplatAtlasMixin
- viewport_splat_atlas.py
- resolve_asset_nodes
- RefineStatus
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- viewport_splats.py
- _AddHost
- TagChipList
- OutlineMixin
- mm-splat.js
- SceneLoadFlow
- _VideoWorker
- test_asset_path_resolution.py
- run
- TransformAdapter
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- splatprof.py
- splatsort.py
- menubar.py
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- .read_splats
- SceneLibrary
- ColorPanel
- time
- test_glinfo.py
- OllamaBackend
- ._prompt_asset_import
- SplatUploadMixin
- camera.py
- bytes_per_splat
- ._init_gl_inner
- test_video_import_qt.py
- record_edit
- AtlasDraw
- test_corpus_schema.py
- TextPopupMixin
- history.py
- ColorPopupMixin
- DiagMixin
- glinfo.py
- pathlib
- outliner.py
- search
- _viewport_payload_provider
- SplatLodMixin
- test_pure_select.py
- _StubAttachDialog
- test_priority_uploads_go_centre_first
- live_words
- make_sog_lod_fixture.py
- viewport_postfx.py
- FakeViewport
- vp
- test_gpu_prune_drops_only_stale_stranded_unready_records
- test_architecture.py
- test_splat_atlas_gpu.py
- RelayoutMixin

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 98 edges
2. `Viewport` - 81 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 40 edges
6. `AssetEntity` - 38 edges
7. `TopicEntity` - 37 edges
8. `OutlinePanel` - 37 edges
9. `encode_scene()` - 37 edges
10. `OrbitCamera` - 35 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_delete_topic_undo_restores_links_and_selection()` --uses--> `TopicEntity`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/entities.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (185 total, 55 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.08
Nodes (26): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), _candidates() (+18 more)

### Community 1 - "numpy"
Cohesion: 0.07
Nodes (49): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+41 more)

### Community 2 - "TopicEntity"
Cohesion: 0.07
Nodes (25): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities() (+17 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "draw_command"
Cohesion: 0.10
Nodes (13): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact() (+5 more)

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
Cohesion: 0.07
Nodes (13): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step(), test_menu_actions_track_stack_state() (+5 more)

### Community 15 - "window.py"
Cohesion: 0.07
Nodes (4): report(), step(), SceneOpenMixin, RelayoutUIMixin

### Community 16 - "SplatMixin"
Cohesion: 0.08
Nodes (3): SplatMixin, kept_count(), visible_mask()

### Community 17 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.16
Nodes (9): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis() (+1 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.07
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.08
Nodes (19): fillers_from_json(), fillers_to_json(), ground_plane_hit(), place_at_marker(), PoseHistory, resolve_place(), tour_step(), test_fillers_codec_roundtrip() (+11 more)

### Community 25 - "test_splat_cull.py"
Cohesion: 0.11
Nodes (13): block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box() (+5 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "viewport_diag.py"
Cohesion: 0.11
Nodes (6): box_vertices(), LodRingsMixin, sphere_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 30 - "viewport_paint.py"
Cohesion: 0.11
Nodes (8): anchor_to_control(), arrow(), box_edges(), cube_geometry(), link_anchor(), link_control(), LinkHelperAdapter, test_helper_is_control_and_anchor_snaps_to_curve()

### Community 33 - "relayout.py"
Cohesion: 0.10
Nodes (18): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _forest(), _hue(), link_graph() (+10 more)

### Community 37 - "test_pick_splat_overlap.py"
Cohesion: 0.20
Nodes (12): _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored(), test_splat_fully_in_front_still_wins() (+4 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.10
Nodes (16): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), build_state(), take() (+8 more)

### Community 40 - "SplatAtlasGpu"
Cohesion: 0.10
Nodes (8): SplatAtlasGpu, _sub(), FakeCtx, _payload(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 42 - "test_splat_pick.py"
Cohesion: 0.06
Nodes (33): _pick_band(), splat_face_normal(), splat_ray_hit(), splat_ray_hits(), _A, _disc(), _model(), _payload() (+25 more)

### Community 43 - "normalize"
Cohesion: 0.06
Nodes (36): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+28 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.11
Nodes (18): _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+10 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.11
Nodes (27): perspective(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_failed_record_does_not_block_later_requests() (+19 more)

### Community 47 - "test_subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.12
Nodes (19): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_codec_missing_helper_is_auto() (+11 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (29): AssetError, _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference() (+21 more)

### Community 51 - "splatatlas_gpu.py"
Cohesion: 0.13
Nodes (7): _depth_mask(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_payload_packs_with_the_gpu_packers()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.13
Nodes (17): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+9 more)

### Community 56 - "TopicEntity"
Cohesion: 0.06
Nodes (37): TopicEntity, test_topic_light_position_matches_original_formula(), audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r() (+29 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.08
Nodes (23): boot_document(), export_document_html(), export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off() (+15 more)

### Community 58 - "viewport_splat_refine.py"
Cohesion: 0.15
Nodes (6): block_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), test_block_boxes_are_the_coarse_robust_boxes()

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.11
Nodes (9): ASRCancel, ASRError, _cuda_ok(), FasterWhisperBackend, make_backend(), _fw(), _openai(), OpenAICompatBackend (+1 more)

### Community 62 - "viewport.py"
Cohesion: 0.11
Nodes (13): boot_links(), boot_topics(), config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles() (+5 more)

### Community 63 - "trs"
Cohesion: 0.20
Nodes (7): _splat_world_aabb(), trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "json"
Cohesion: 0.09
Nodes (25): main(), repo_root(), dump_scene(), encode_scene(), _euler(), corpus_files(), deep_close(), test_assets_key_additive_only() (+17 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "OrbitCamera"
Cohesion: 0.21
Nodes (7): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 69 - "test_scene_update.py"
Cohesion: 0.17
Nodes (6): _StubViewport, _StubWin, test_menu_wires_ctrl_u(), test_update_archives_then_overwrites_and_shows_wheel(), test_update_never_saved_scene_prompts_save_first(), _wait_update()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.07
Nodes (19): scene_filename(), FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others() (+11 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "spec_constants.py"
Cohesion: 0.08
Nodes (12): boot_fillers(), runtime_from_document(), decode_scene(), _num_or_none(), _ueuler(), _uv3(), _v(), CameraSpec (+4 more)

### Community 73 - "look_at"
Cohesion: 0.07
Nodes (14): main(), synth_payload(), main(), look_at(), _barrier(), GpuSplatSorter, _probe_barrier(), _ctx430() (+6 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (14): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+6 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.20
Nodes (8): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), unproject(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.09
Nodes (25): OutlinePanel, _key(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport() (+17 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+7 more)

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
Nodes (15): _ASR, _Chat, _minimal_state(), _row_map(), walk(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_format_tc() (+7 more)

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
Nodes (15): describe(), _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run() (+7 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "widget.py"
Cohesion: 0.15
Nodes (7): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_pick_button_nearest(), test_splash_mesh_half_disc()

### Community 92 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 93 - "test_color_popup.py"
Cohesion: 0.10
Nodes (22): as_rgb01(), component_colors(), hex_to_rgb01(), rgb01_to_hex(), set_component_color(), test_hex_roundtrip(), _PaintStub, _Prog (+14 more)

### Community 94 - "Viewport"
Cohesion: 0.10
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "htmlexport/__init__.py"
Cohesion: 0.10
Nodes (11): ExportHtmlMixin, embed_images(), runtime_from_viewport(), export_runtime_html(), export_viewport_html(), _b64_stream_write(), _gzip_bytes(), _html_head() (+3 more)

### Community 97 - "PanelSlider"
Cohesion: 0.10
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 98 - "lod_diag.py"
Cohesion: 0.24
Nodes (9): main(), _qapp(), run(), fail(), tick(), on_done(), _settled(), _snap() (+1 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 103 - "bake.py"
Cohesion: 0.11
Nodes (6): file_sha1(), _has_draco(), load_payload(), bake_bundle_payload(), test_load_payload(), test_stub_glb_is_quarantined_as_stub()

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
Cohesion: 0.17
Nodes (7): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), test_archive_creates_v001_then_v002(), test_archive_never_saved_scene_returns_none(), test_numbering_isolated_per_stem_and_robust()

### Community 110 - "build.py"
Cohesion: 0.14
Nodes (13): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+5 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.06
Nodes (22): fade_table(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex, _make_vp() (+14 more)

### Community 112 - "videojump.py"
Cohesion: 0.26
Nodes (8): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 115 - "GpuCache"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 118 - "viewport_splat_atlas.py"
Cohesion: 0.08
Nodes (8): atlas_mode(), resolve_mode(), _slim_key(), splat_cull_params(), GpuTimer, _load(), stage, test_resolve_mode_precedence()

### Community 119 - "resolve_asset_nodes"
Cohesion: 0.22
Nodes (4): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes()

### Community 120 - "RefineStatus"
Cohesion: 0.20
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (23): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+15 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "viewport_splats.py"
Cohesion: 0.13
Nodes (12): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_bounds_from_parts() (+4 more)

### Community 125 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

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
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - "splatprof.py"
Cohesion: 0.22
Nodes (4): atlas_probe(), atlas_rpx(), perrec_rpx(), record_paint()

### Community 140 - "splatsort.py"
Cohesion: 0.12
Nodes (14): resort_needed(), sort_depths(), sort_order(), view_resort_needed(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 141 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.13
Nodes (4): block_priority(), SplatRefineMixin, view_forward(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AddTopicDialog"
Cohesion: 0.18
Nodes (4): AddTopicDialog, AssetImportDialog, AttachImagesDialog, QHBoxLayout_row()

### Community 147 - "SceneLibrary"
Cohesion: 0.19
Nodes (4): norm_key(), resolve_link(), SceneLibrary, _build_meta()

### Community 149 - "time"
Cohesion: 0.10
Nodes (11): lod_converged(), main(), measure(), pct(), splats_settled(), lod_level_stats(), ply_stats(), stats() (+3 more)

### Community 152 - "._prompt_asset_import"
Cohesion: 0.25
Nodes (4): is_video_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_is_video_and_analysis_dir()

### Community 154 - "camera.py"
Cohesion: 0.32
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 155 - "bytes_per_splat"
Cohesion: 0.25
Nodes (3): vram_slots(), bytes_per_splat(), test_bytes_per_splat_matches_the_three_textures()

### Community 156 - "._init_gl_inner"
Cohesion: 0.20
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 166 - "glinfo.py"
Cohesion: 0.21
Nodes (5): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib()

### Community 167 - "pathlib"
Cohesion: 0.07
Nodes (7): _gray(), main(), ssim(), _POINT, _RECT, main(), settle()

### Community 168 - "outliner.py"
Cohesion: 0.12
Nodes (11): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+3 more)

### Community 169 - "search"
Cohesion: 0.40
Nodes (3): matches_tags(), _query_tokens(), search()

### Community 171 - "SplatLodMixin"
Cohesion: 0.14
Nodes (3): SplatLodMixin, _ema(), span()

### Community 175 - "live_words"
Cohesion: 0.29
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 176 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (6): load(), main(), crop(), node(), naive_decode(), save_lossless()

### Community 178 - "FakeViewport"
Cohesion: 0.17
Nodes (6): _asset(), FakeViewport, _qt(), _topic(), vp(), win_open()

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 187 - "test_splat_atlas_gpu.py"
Cohesion: 0.13
Nodes (5): _covered(), FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels()

### Community 193 - "RelayoutMixin"
Cohesion: 0.18
Nodes (4): RelayoutMixin, default_label_width(), face_label_width(), measure()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1560 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **55 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `mb`, `test_stub_quarantine.py`, `GizmoMixin`, `test_selection_outline.py`, `viewport_splat_refine.py`, `window.py`, `SplatMixin`, `test_undo_history.py`, `OrbitCamera`, `test_fog_toggle.py`, `Gizmo`, `time`, `test_sceneops_sao.py`, `SplatUploadMixin`, `test_splat_cull.py`, `viewport_diag.py`, `._init_gl_inner`, `PickMixin`, `WalkController`, `DiagMixin`, `AssetMixin`, `SplatLodMixin`, `normalize`, `test_pure_select.py`, `viewport_postfx.py`, `vp`, `test_splat_bundle.py`, `TopicEntity`, `viewport.py`, `test_asset_interactivity.py`, `RelayoutMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `SplatPickMixin`, `HistoryMixin`, `SplatAtlasMixin`, `test_splat_integration.py`, `viewport_splats.py`, `OutlineMixin`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07575757575757576 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `menubar.py`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `test_fog_toggle.py`, `time`, `._prompt_asset_import`, `time`, `camera.py`, `fullscreen.py`, `test_video_import_qt.py`, `TextPopupMixin`, `ColorPopupMixin`, `normalize`, `test_subscene.py`, `FakeViewport`, `TopicEntity`, `test_walk_rise.py`, `ImageUIMixin`, `test_scene_update.py`, `test_clipping.py`, `test_image_attach.py`, `test_outliner.py`, `test_color_popup.py`, `Viewport`, `htmlexport/__init__.py`, `PanelSlider`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `RelayoutTuningDialog`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.06810035842293907 - nodes in this community are weakly interconnected._
- **Why does `ActionsMixin` connect `ActionsMixin` to `spec_constants.py`, `test_splat_pick.py`, `Viewport`, `test_sceneops_sao.py`, `viewport.py`, `_AddHost`, `record_edit`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
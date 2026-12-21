# Graph Report - mindMapPython  (2026-12-21)

## Corpus Check
- 262 files · ~909,662 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4288 nodes · 9092 edges · 207 communities (145 shown, 62 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 779 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `db179a81`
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
- plan_schema.py
- time
- viewport_diag.py
- distill.py
- fullscreen.py
- viewport.py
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
- trs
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
- GpuSplatSorter
- test_walk_rise.py
- asr.py
- glb.py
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
- look_at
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
- viewport_splat_atlas.py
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
- normalize
- GpuCache
- HistoryMixin
- RelayoutMixin
- .write_scene
- RefineStatus
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- test_pipeline.py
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
- bake.py
- splatsort.py
- test_ai_core.py
- SplatRefineMixin
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- live_words
- htmlexport/__init__.py
- ColorPanel
- time
- test_glinfo.py
- textgeom.py
- split_supported
- SplatUploadMixin
- boot_document
- pytest
- record_edit
- test_video_import_qt.py
- test_distill_structure.py
- splatatlas_gpu.py
- test_corpus_schema.py
- test_html_export_walk.py
- TextPopupMixin
- leaves
- viewport_splat_bundle.py
- ollama.py
- glinfo.py
- pathlib
- outliner.py
- _OutlineTree
- scene_json.py
- SplatLodMixin
- test_pure_select.py
- GpuDenseSorter
- stubglb.py
- TypeFace
- blur_weights
- _ema
- FakeViewport
- typeface.py
- scan_library
- test_architecture.py
- splatattr.py
- videojump.py
- splatsort_gpu.py
- test_splat_atlas_gpu.py
- fade_table
- test_attach_survives_legacy_subscene_reload
- _PaintStub
- AssetError
- test_free_zoom.py
- .draw
- _FakeSlotAtlas
- test_splat_lod_cap_state_and_cancel
- OllamaBackend
- _FakePanel
- test_outliner_seek_stamp_is_orange_in_the_time_column
- ExportHtmlMixin
- _Bundle
- _StubAttachDialog
- RelayoutMixin
- .set_clipping
- _plan_from_candidates
- win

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
- `test_salvage_json_fenced_and_prose()` --calls--> `salvage_json()`  [INFERRED]
  tests/unit/test_ai_core.py → src/mindmap/ai/plan_schema.py
- `test_salvage_json_plain()` --calls--> `salvage_json()`  [INFERRED]
  tests/unit/test_ai_core.py → src/mindmap/ai/plan_schema.py
- `test_salvage_json_prefers_balanced_object()` --calls--> `salvage_json()`  [INFERRED]
  tests/unit/test_ai_core.py → src/mindmap/ai/plan_schema.py
- `test_salvage_json_raises_on_garbage()` --calls--> `salvage_json()`  [INFERRED]
  tests/unit/test_ai_core.py → src/mindmap/ai/plan_schema.py
- `test_salvage_json_repairs_trailing_comma()` --calls--> `salvage_json()`  [INFERRED]
  tests/unit/test_ai_core.py → src/mindmap/ai/plan_schema.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (207 total, 62 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.12
Nodes (14): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _de_overlap(), transcribe() (+6 more)

### Community 1 - "numpy"
Cohesion: 0.07
Nodes (49): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+41 more)

### Community 2 - "TopicEntity"
Cohesion: 0.12
Nodes (13): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_t_popup_applies_to_topic_too(), test_t_popup_apply_bakes_absolute_and_adds_up() (+5 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "draw_command"
Cohesion: 0.15
Nodes (12): unpack_rows(), draw_command(), ctx(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties() (+4 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.07
Nodes (20): _v(), _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.14
Nodes (7): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated(), test_scene_entity_of_reuses_typed_instance(), test_text_entities_include_ready_labelled_asset()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.05
Nodes (10): report(), step(), _POINT, _RECT, SceneOpenMixin, _action_labels(), controls_html(), install_menus() (+2 more)

### Community 17 - "test_subtitles.py"
Cohesion: 0.10
Nodes (21): find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated() (+13 more)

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
Cohesion: 0.11
Nodes (15): Cancelled, Client, _http_hint(), ModelMissing, OllamaError, ServerDown, transport(), test_cancel_between_units() (+7 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.10
Nodes (15): fillers_from_json(), fillers_to_json(), ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic() (+7 more)

### Community 25 - "plan_schema.py"
Cohesion: 0.14
Nodes (18): clamp_words(), _clean(), format_candidates(), _is_placeholder(), map_topics(), _real_title(), _render_digest(), _resolve() (+10 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (7): all_assets_resolved(), build_entries(), FrameSampler, now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "viewport_diag.py"
Cohesion: 0.07
Nodes (11): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box() (+3 more)

### Community 28 - "distill.py"
Cohesion: 0.11
Nodes (16): build_outline(), build_plan(), distill(), fill_notes(), map_windows(), _node_lines(), _plan_from_outline(), _plan_is_weak() (+8 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 30 - "viewport.py"
Cohesion: 0.05
Nodes (16): main(), PostFxMixin, _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry() (+8 more)

### Community 33 - "relayout.py"
Cohesion: 0.11
Nodes (15): build_tree(), _compact(), effective_times(), _forest(), _hue(), link_graph(), _mean_radius(), order_children() (+7 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (14): PickMixin, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored() (+6 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.15
Nodes (13): _viewport_payload_provider(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level() (+5 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.09
Nodes (17): build_state(), add(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _spread_no_overlap() (+9 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.05
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "normalize"
Cohesion: 0.09
Nodes (21): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+13 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.10
Nodes (19): _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full() (+11 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (31): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_failed_record_does_not_block_later_requests() (+23 more)

### Community 47 - "trs"
Cohesion: 0.11
Nodes (8): OutlineMixin, _splat_world_aabb(), trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (25): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+17 more)

### Community 51 - "TopicEntity"
Cohesion: 0.11
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain(), _FakeViewport

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.14
Nodes (13): _band(), build_text_mesh(), _offset_ring(), face(), test_bevel_direction(), test_dimensions_sane(), test_empty_message_yields_none(), test_glyph_upright() (+5 more)

### Community 54 - "images.py"
Cohesion: 0.15
Nodes (14): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+6 more)

### Community 56 - "TopicEntity"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.10
Nodes (18): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+10 more)

### Community 58 - "GpuSplatSorter"
Cohesion: 0.14
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.10
Nodes (9): ASRCancel, ASRError, _cuda_ok(), FasterWhisperBackend, make_backend(), _fw(), _openai(), OpenAICompatBackend (+1 more)

### Community 61 - "glb.py"
Cohesion: 0.14
Nodes (10): file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload(), test_quarantine_paths() (+2 more)

### Community 62 - "viewport.py"
Cohesion: 0.16
Nodes (9): config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density() (+1 more)

### Community 63 - "PanelSlider"
Cohesion: 0.20
Nodes (3): PanelSlider, test_every_queued_panel_gets_its_own_target(), test_slide_never_overshoots()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "encode_scene"
Cohesion: 0.12
Nodes (19): basic_subscene_state(), decode_scene(), dump_scene(), encode_scene(), _ueuler(), _uv3(), corpus_files(), deep_close() (+11 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "subscene.py"
Cohesion: 0.09
Nodes (16): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node(), test_create_cancels_on_empty_name() (+8 more)

### Community 68 - "ImageUIMixin"
Cohesion: 0.12
Nodes (3): AttachImagesDialog, ImageUIMixin, is_image_path()

### Community 69 - "test_outliner.py"
Cohesion: 0.15
Nodes (16): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree() (+8 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (19): _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map(), test_label_anchor_is_box_face_centre() (+11 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "look_at"
Cohesion: 0.08
Nodes (10): main(), synth_payload(), main(), _pick_band(), splat_ray_hits(), SplatPickMixin, look_at(), perspective() (+2 more)

### Community 73 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (9): _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_ensure_attr_zero_fills_and_survives_failed_growth(), test_garbage_attr_rows_never_rasterize(), test_indirect_count_is_the_sort_survivor_count() (+1 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.12
Nodes (13): OutlinePanel, test_activating_a_row_flies_the_camera(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_glyph_delegate_paints_the_icon_column(), test_glyph_icons_keep_transparent_margins(), test_icon_column_glyph_differentiates_families(), test_renames_propagate_on_the_next_poll() (+5 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+7 more)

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
Cohesion: 0.10
Nodes (11): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_format_tc(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps() (+3 more)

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
Nodes (14): describe(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+6 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 94 - "Viewport"
Cohesion: 0.08
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "test_color_popup.py"
Cohesion: 0.18
Nodes (15): component_colors(), set_component_color(), _run(), test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours() (+7 more)

### Community 98 - "lod_diag.py"
Cohesion: 0.22
Nodes (10): node(), main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+2 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "viewport_splat_atlas.py"
Cohesion: 0.11
Nodes (6): atlas_mode(), _slim_key(), splat_cull_params(), stage, AtlasDraw, view_resort_needed()

### Community 103 - "SplatAtlasMixin"
Cohesion: 0.15
Nodes (3): resolve_mode(), SplatAtlasMixin, test_resolve_mode_precedence()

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
Cohesion: 0.16
Nodes (10): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+2 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.09
Nodes (17): _clip(), _FakeAtlas, FakeCtx, FakeTex, _make_vp(), _mirror_nodes(), _oracle(), _payload() (+9 more)

### Community 114 - "normalize"
Cohesion: 0.12
Nodes (15): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+7 more)

### Community 115 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 118 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 120 - "RefineStatus"
Cohesion: 0.23
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (23): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+15 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.14
Nodes (14): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once() (+6 more)

### Community 124 - "test_pipeline.py"
Cohesion: 0.06
Nodes (26): block_boxes(), block_cull_boxes(), block_priority(), view_forward(), aabb_visible(), bounds_from_parts(), frustum_planes(), run() (+18 more)

### Community 127 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 130 - "topicbox.py"
Cohesion: 0.18
Nodes (5): box_scale(), message(), text_hexc(), text_size(), wrap()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "run"
Cohesion: 0.48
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

### Community 139 - "bake.py"
Cohesion: 0.14
Nodes (6): _as_list(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), bake_bundle_payload()

### Community 140 - "splatsort.py"
Cohesion: 0.08
Nodes (18): perrec_rpx(), record_paint(), kept_count(), resort_needed(), sort_depths(), sort_order(), visible_mask(), test_min_px_gate_changes_the_survivor_count() (+10 more)

### Community 141 - "test_ai_core.py"
Cohesion: 0.13
Nodes (13): plan_chunks(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text(), test_plan_chunks_coverage_and_overlap(), test_plan_chunks_short_input_is_single_window() (+5 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AddTopicDialog"
Cohesion: 0.17
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 146 - "live_words"
Cohesion: 0.25
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 147 - "htmlexport/__init__.py"
Cohesion: 0.10
Nodes (10): boot_fillers(), embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta() (+2 more)

### Community 149 - "time"
Cohesion: 0.09
Nodes (11): main(), lod_converged(), main(), measure(), pct(), splats_settled(), lod_level_stats(), ply_stats() (+3 more)

### Community 151 - "textgeom.py"
Cohesion: 0.16
Nodes (9): _bevel_levels(), _bevel_vec(), _ensure_winding(), _Glyph, _glyph_regions(), _ring_movements(), classify_rings(), point_in_poly() (+1 more)

### Community 152 - "split_supported"
Cohesion: 0.33
Nodes (4): is_video_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_is_video_and_analysis_dir()

### Community 154 - "boot_document"
Cohesion: 0.17
Nodes (9): boot_links(), boot_topics(), boot_document(), export_document_html(), test_boot_export_is_self_sustaining(), test_boot_payload_roundtrip_fields(), test_images_embedded_per_owner(), test_export_ships_walk_modules_and_help_lines() (+1 more)

### Community 155 - "pytest"
Cohesion: 0.36
Nodes (6): _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 156 - "record_edit"
Cohesion: 0.14
Nodes (3): _dig(), _fp(), record_edit()

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.15
Nodes (3): _VideoWorker, test_dialog_values(), test_worker_run_emits_done_and_error()

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 159 - "splatatlas_gpu.py"
Cohesion: 0.16
Nodes (8): bytes_per_splat(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width(), test_payload_packs_with_the_gpu_packers(), test_bytes_per_splat_matches_the_three_textures()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "test_html_export_walk.py"
Cohesion: 0.17
Nodes (6): _js(), test_splat_payload_meta_carries_hard_bbox(), test_splat_pick_module_ports_app_constants(), test_viewer_glue_wires_walk_and_gesture(), test_walk_module_ports_app_constants(), _write_flat_ply()

### Community 163 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 165 - "ollama.py"
Cohesion: 0.18
Nodes (7): base_url(), is_asr_model(), pick_chat(), _rank_asr(), _size_of(), test_pick_chat_skips_asr_and_embeddings(), test_rank_asr_prefers_large()

### Community 166 - "glinfo.py"
Cohesion: 0.20
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 167 - "pathlib"
Cohesion: 0.06
Nodes (12): main(), repo_root(), _gray(), main(), ssim(), load(), main(), crop() (+4 more)

### Community 168 - "outliner.py"
Cohesion: 0.12
Nodes (12): format_tc(), _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual() (+4 more)

### Community 169 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 170 - "scene_json.py"
Cohesion: 0.21
Nodes (7): as_rgb01(), _euler(), hex_to_rgb01(), _num_or_none(), rgb01_to_hex(), test_hex_roundtrip(), test_saved_scene_keeps_the_applied_overrides()

### Community 174 - "stubglb.py"
Cohesion: 0.10
Nodes (9): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), _clean_line(), test_stub_never_clobbers_existing_glb() (+1 more)

### Community 175 - "TypeFace"
Cohesion: 0.22
Nodes (4): TypeFace, test_advance_and_space(), test_glyph_contours_and_winding(), test_no_duplicate_ring_vertices()

### Community 176 - "blur_weights"
Cohesion: 0.23
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 177 - "_ema"
Cohesion: 0.22
Nodes (4): _ema(), atlas_probe(), atlas_rpx(), span()

### Community 179 - "typeface.py"
Cohesion: 0.24
Nodes (4): _clean_ring(), _flatten_cubic(), _flatten_quad(), _split_subpaths()

### Community 180 - "scan_library"
Cohesion: 0.20
Nodes (6): matches_tags(), owner_records(), _query_tokens(), scan_library(), search(), tag_counts()

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 184 - "splatattr.py"
Cohesion: 0.20
Nodes (5): attr_cpu(), _h16(), _ph(), test_attr_texture_matches_the_numpy_oracle(), test_kept_slots_and_sentinels_agree_with_the_pack()

### Community 185 - "videojump.py"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 187 - "test_splat_atlas_gpu.py"
Cohesion: 0.10
Nodes (13): texel_runs(), _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), _payload(), test_capacity_and_attr_rows_clamp_to_free_vram() (+5 more)

### Community 188 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 189 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 190 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 191 - "AssetError"
Cohesion: 0.38
Nodes (4): AssetError, test_missing_texture_is_not_found(), test_undersized_texture_is_rejected(), test_wrong_chunk_version_is_rejected()

### Community 192 - "test_free_zoom.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 199 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1611 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **62 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `AddTopicDialog`, `test_fog_toggle.py`, `time`, `split_supported`, `time`, `fullscreen.py`, `TextPopupMixin`, `scene_json.py`, `normalize`, `._slide`, `TopicEntity`, `test_walk_rise.py`, `test_attach_survives_legacy_subscene_reload`, `PanelSlider`, `test_free_zoom.py`, `subscene.py`, `ImageUIMixin`, `test_outliner.py`, `ExportHtmlMixin`, `test_clipping.py`, `test_image_attach.py`, `win`, `ColorPopupMixin`, `Viewport`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `ClippingDialog`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 44 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 44 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11904761904761904 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `mb`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `AssetEntity`, `SplatRefineMixin`, `window.py`, `SplatGpu`, `test_undo_history.py`, `test_fog_toggle.py`, `Gizmo`, `SplatUploadMixin`, `viewport_diag.py`, `viewport.py`, `PickMixin`, `WalkController`, `AssetMixin`, `SplatLodMixin`, `normalize`, `test_pure_select.py`, `test_splat_refine.py`, `trs`, `test_link_arrows.py`, `test_splat_bundle.py`, `TopicEntity`, `glb.py`, `viewport.py`, `test_attach_survives_legacy_subscene_reload`, `test_asset_interactivity.py`, `.mouseMoveEvent`, `look_at`, `RelayoutMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatAtlasMixin`, `HistoryMixin`, `test_splat_integration.py`, `test_pipeline.py`, `PoseHistory`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.06810035842293907 - nodes in this community are weakly interconnected._
- **Why does `VideoImportMixin` connect `VideoImportDialog` to `MainWindow`, `stubglb.py`, `window.py`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
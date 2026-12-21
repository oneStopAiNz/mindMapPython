# Graph Report - mindMapPython  (2026-12-22)

## Corpus Check
- 271 files · ~916,864 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4403 nodes · 9347 edges · 202 communities (142 shown, 60 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 794 edges (avg confidence: 0.89)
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
- test_outliner.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatMixin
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
- EntityMetaDialog
- relayout.py
- mindmapapp
- PickMixin
- WalkController
- test_html_export_bundle.py
- tree2scene.py
- TextPanel
- viewport_actions.py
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
- .write_scene
- test_splat_bundle.py
- build_text_mesh
- images.py
- draw_command
- TopicEntity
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
- sceneops.py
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
- pipeline.py
- mm-pick.js
- test_ai_core.py
- GpuDenseSorter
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
- networkx
- entity_meta.py
- _FakeAtlas
- HistoryMixin
- _spread_no_overlap
- GpuCache
- diag_scene_stall.py
- re
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- time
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
- menubar.py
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
- AddTopicDialog
- test_attach_survives_legacy_subscene_reload
- record_edit
- test_video_import_qt.py
- test_distill_structure.py
- test_corpus_schema.py
- image_path
- TextPopupMixin
- live_words
- bake.py
- _PaintStub
- glinfo.py
- make_sog_lod_fixture.py
- outliner.py
- FakeViewport
- scene_json.py
- place_at_marker
- test_pure_select.py
- ref
- pathlib
- test_splat_atlas_gpu.py
- OllamaBackend
- viewport_splats.py
- ServerDown
- test_priority_uploads_go_centre_first
- PostFxMixin
- test_architecture.py
- _FakePanel
- videojump.py
- test_outliner_seek_stamp_is_orange_in_the_time_column
- SplatAtlasGpu
- fade_table
- leaves
- ExportHtmlMixin
- SpyDict
- test_free_zoom.py
- _dig
- vp
- test_gpu_prune_drops_only_stale_stranded_unready_records
- win
- _StubAttachDialog

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 101 edges
2. `Viewport` - 85 edges
3. `Viewer` - 54 edges
4. `SceneEntity` - 45 edges
5. `encode_scene()` - 44 edges
6. `AssetEntity` - 40 edges
7. `GalleryWindow` - 40 edges
8. `TopicEntity` - 40 edges
9. `trs()` - 40 edges
10. `OutlinePanel` - 37 edges

## Surprising Connections (you probably didn't know these)
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_set_entity_meta_any_kind_and_undo()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_entity_meta.py → src/mindmap/app/viewport.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (202 total, 60 thin omitted)

### Community 0 - "audio.py"
Cohesion: 0.15
Nodes (11): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _picture_bytes(), _make_wav() (+3 more)

### Community 1 - "numpy"
Cohesion: 0.06
Nodes (50): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+42 more)

### Community 2 - "TopicEntity"
Cohesion: 0.08
Nodes (17): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+9 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "splatattr.py"
Cohesion: 0.12
Nodes (7): attr_cpu(), _h16(), _ph(), _barrier(), _probe_barrier(), test_attr_texture_matches_the_numpy_oracle(), test_kept_slots_and_sentinels_agree_with_the_pack()

### Community 8 - "splatsort.py"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 9 - "test_outliner.py"
Cohesion: 0.15
Nodes (16): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree() (+8 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (21): OutlineMixin, _v(), _click(), _Ctx, _Fbo, _node(), _Obj, _picks() (+13 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.06
Nodes (7): report(), step(), EntityPanelMixin, _POINT, _RECT, SceneOpenMixin, settle()

### Community 17 - "test_subtitles.py"
Cohesion: 0.09
Nodes (23): _clean_line(), find(), load(), parse_text(), _seconds(), _fake_audio(), _mk(), test_find_prefers_stem_match() (+15 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.12
Nodes (16): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+8 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.14
Nodes (10): base_url(), Client, _http_hint(), ModelMissing, OllamaError, transcribe(), test_chat_json_retries_when_server_rejects_think(), transport() (+2 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.17
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 25 - "plan_schema.py"
Cohesion: 0.12
Nodes (22): fill_notes(), clamp_words(), _clean(), format_candidates(), _is_placeholder(), map_topics(), normalize_relation_kind(), _real_title() (+14 more)

### Community 26 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 27 - "viewport_diag.py"
Cohesion: 0.07
Nodes (11): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box() (+3 more)

### Community 28 - "distill.py"
Cohesion: 0.10
Nodes (12): build_outline(), build_plan(), distill(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline(), _plan_is_weak() (+4 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 30 - "viewport.py"
Cohesion: 0.06
Nodes (16): SplatUploadMixin, _link_payloads(), anchor_to_control(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor() (+8 more)

### Community 32 - "EntityMetaDialog"
Cohesion: 0.18
Nodes (4): EntityMetaDialog, _split_tags(), norm_doc(), read_documents()

### Community 33 - "relayout.py"
Cohesion: 0.16
Nodes (10): _compact(), _hue(), _mean_radius(), order_children(), _overlap_hits(), _pack(), plan(), spring_seed() (+2 more)

### Community 35 - "PickMixin"
Cohesion: 0.08
Nodes (14): PickMixin, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals(), test_pending_splat_node_ignored() (+6 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.12
Nodes (18): main(), _viewport_payload_provider(), qapp(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center() (+10 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.14
Nodes (9): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _uid(), _y() (+1 more)

### Community 40 - "viewport_actions.py"
Cohesion: 0.16
Nodes (9): boot_links(), boot_topics(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_images_dedup_identical_bytes(), test_images_embedded_per_owner(), test_export_ships_walk_modules_and_help_lines() (+1 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.05
Nodes (35): splat_face_normal(), splat_ray_hit(), _A, _AddHost, _disc(), _model(), _payload(), _project() (+27 more)

### Community 43 - "normalize"
Cohesion: 0.06
Nodes (30): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+22 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (18): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+10 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.11
Nodes (27): _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_level_switch_cross_fades_the_old_record_out(), test_a_not_yet_resident_blend_partner_only_prefetches() (+19 more)

### Community 47 - "outline_view.py"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+8 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (22): _encode_expmap(), _meta(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_invalid_json_is_a_parse_error(), test_leaf_bounds_contain_their_splats_in_the_raw_frame(), test_malformed_documents_raise_parse_errors() (+14 more)

### Community 51 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.12
Nodes (16): add_tag(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens() (+8 more)

### Community 55 - "draw_command"
Cohesion: 0.15
Nodes (12): unpack_rows(), draw_command(), test_garbage_attr_rows_never_rasterize(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties() (+4 more)

### Community 56 - "TopicEntity"
Cohesion: 0.06
Nodes (37): TopicEntity, test_topic_light_position_matches_original_formula(), audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r() (+29 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (24): export_scene_html(), test_bundle_broken_index_is_quarantined(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene() (+16 more)

### Community 58 - "GpuSplatSorter"
Cohesion: 0.27
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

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
Cohesion: 0.16
Nodes (9): config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density() (+1 more)

### Community 63 - "PanelSlider"
Cohesion: 0.20
Nodes (3): PanelSlider, test_every_queued_panel_gets_its_own_target(), test_slide_never_overshoots()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "json"
Cohesion: 0.08
Nodes (28): basic_subscene_state(), decode_scene(), dump_scene(), encode_scene(), _ueuler(), _uv3(), corpus_files(), deep_close() (+20 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "subscene.py"
Cohesion: 0.09
Nodes (16): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node(), test_create_cancels_on_empty_name() (+8 more)

### Community 69 - "sceneops.py"
Cohesion: 0.17
Nodes (4): fillers_from_json(), fillers_to_json(), LinkHelperAdapter, test_fillers_codec_roundtrip()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (20): _de_overlap(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+12 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 73 - "PaintMixin"
Cohesion: 0.05
Nodes (13): PaintMixin, test_lighted_asset_feeds_the_shared_light_pool(), _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer() (+5 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.12
Nodes (8): _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_ensure_attr_zero_fills_and_survives_failed_growth(), test_indirect_count_is_the_sort_survivor_count(), test_slim_depth_matches_fat_at_opaque_boundary()

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.11
Nodes (13): OutlinePanel, test_activating_a_row_flies_the_camera(), test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_glyph_delegate_paints_the_icon_column(), test_glyph_icons_keep_transparent_margins(), test_monkeypaw_scene_outlines_by_assigned_text(), test_renames_propagate_on_the_next_poll() (+5 more)

### Community 79 - "splatatlas_gpu.py"
Cohesion: 0.11
Nodes (10): vram_slots(), bytes_per_splat(), _set(), pack_core(), pack_sh(), pack_shape(), sh_stride(), tile_width() (+2 more)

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
Nodes (12): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_format_tc(), test_hover_hint_badges_knowledge_fields(), test_hover_hint_reports_seekable_once() (+4 more)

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
Cohesion: 0.08
Nodes (19): is_asr_model(), pick_chat(), _rank_asr(), _size_of(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache() (+11 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "test_ai_core.py"
Cohesion: 0.11
Nodes (11): plan_chunks(), _client_with(), transport(), test_cancel_between_units(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text() (+3 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.09
Nodes (14): Viewport, vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence() (+6 more)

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
Cohesion: 0.14
Nodes (16): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+8 more)

### Community 103 - "SplatAtlasMixin"
Cohesion: 0.15
Nodes (3): resolve_mode(), SplatAtlasMixin, test_resolve_mode_precedence()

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
Cohesion: 0.06
Nodes (16): _as_list(), AssetBaker, box_model(), entity_text(), _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), TextBaker (+8 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.12
Nodes (16): _clip(), FakeCtx, FakeTex, _make_vp(), _mirror_nodes(), _oracle(), _payload(), test_age_out_frees_anything_unplaced_stalls_ago() (+8 more)

### Community 113 - "networkx"
Cohesion: 0.20
Nodes (5): build_tree(), effective_times(), _forest(), link_graph(), _postorder()

### Community 114 - "entity_meta.py"
Cohesion: 0.09
Nodes (11): format_tc(), MetaMixin, _annotation(), _line(), norm_lines(), read_notes(), read_tags(), resolve_doc() (+3 more)

### Community 117 - "_spread_no_overlap"
Cohesion: 0.18
Nodes (8): _spread_no_overlap(), _asset_extent(), default_label_width(), face_label_width(), measure(), footprint(), _num(), test_dense_import_has_no_overlapping_footprints()

### Community 118 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 119 - "diag_scene_stall.py"
Cohesion: 0.15
Nodes (8): finish(), log(), mk(), w(), ms(), _probe(), run(), traced_watch()

### Community 120 - "re"
Cohesion: 0.31
Nodes (4): _candidates(), DistillError, _repair_truncation(), salvage_json()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.05
Nodes (24): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+16 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "time"
Cohesion: 0.05
Nodes (31): main(), synth_payload(), main(), main(), block_boxes(), block_cull_boxes(), look_at(), mb() (+23 more)

### Community 125 - "stage"
Cohesion: 0.09
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 127 - "PoseHistory"
Cohesion: 0.27
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 130 - "topicbox.py"
Cohesion: 0.17
Nodes (7): box_scale(), message(), text_hexc(), text_size(), wrap(), add(), _topic()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.14
Nodes (10): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp(), test_missing_texture_is_not_found(), test_undersized_texture_is_rejected(), test_wrong_chunk_version_is_rejected() (+2 more)

### Community 132 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.07
Nodes (5): _fmt(), RelayoutTuningDialog, analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 139 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 140 - "test_splat_render.py"
Cohesion: 0.13
Nodes (11): _draw_cube(), _draw_splats(), scene(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors() (+3 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AssetImportDialog"
Cohesion: 0.16
Nodes (6): AssetImportDialog, QHBoxLayout_row(), is_video_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other(), test_is_video_and_analysis_dir()

### Community 147 - "htmlexport/__init__.py"
Cohesion: 0.07
Nodes (15): boot_fillers(), embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta() (+7 more)

### Community 149 - "time"
Cohesion: 0.15
Nodes (7): lod_converged(), main(), measure(), pct(), splats_settled(), main(), _Rec

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 155 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 156 - "record_edit"
Cohesion: 0.10
Nodes (3): record_edit(), RelayoutMixin, RelayoutUIMixin

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.15
Nodes (3): _VideoWorker, test_dialog_values(), test_worker_run_emits_done_and_error()

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "image_path"
Cohesion: 0.33
Nodes (4): delete_image(), image_path(), images_dir(), sidecar_path()

### Community 163 - "live_words"
Cohesion: 0.29
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 164 - "bake.py"
Cohesion: 0.05
Nodes (21): _cull_pad(), _median_splat_radius(), _pick_band(), splat_ray_hits(), bounds_from_parts(), AssetError, file_sha1(), _has_draco() (+13 more)

### Community 165 - "_PaintStub"
Cohesion: 0.25
Nodes (3): _PaintStub, _Prog, _Uniform

### Community 166 - "glinfo.py"
Cohesion: 0.23
Nodes (5): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib()

### Community 167 - "make_sog_lod_fixture.py"
Cohesion: 0.14
Nodes (9): _gray(), main(), ssim(), load(), main(), crop(), naive_decode(), save_lossless() (+1 more)

### Community 168 - "outliner.py"
Cohesion: 0.13
Nodes (12): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+4 more)

### Community 170 - "scene_json.py"
Cohesion: 0.21
Nodes (7): as_rgb01(), _euler(), hex_to_rgb01(), _num_or_none(), rgb01_to_hex(), test_hex_roundtrip(), test_saved_scene_keeps_the_applied_overrides()

### Community 171 - "place_at_marker"
Cohesion: 0.29
Nodes (4): place_at_marker(), resolve_place(), test_place_at_marker_follows_floated_helper(), test_resolve_place_zero_swap_quirk()

### Community 173 - "ref"
Cohesion: 0.33
Nodes (4): full(), index(), ref(), test_a_failed_record_does_not_block_later_requests()

### Community 174 - "pathlib"
Cohesion: 0.08
Nodes (10): main(), repo_root(), ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub() (+2 more)

### Community 175 - "test_splat_atlas_gpu.py"
Cohesion: 0.12
Nodes (7): texel_runs(), _covered(), FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 177 - "viewport_splats.py"
Cohesion: 0.06
Nodes (20): atlas_mode(), block_priority(), view_forward(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), frustum_planes() (+12 more)

### Community 178 - "ServerDown"
Cohesion: 0.40
Nodes (3): ServerDown, test_server_down_maps_to_friendly_error(), transport()

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 185 - "videojump.py"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 186 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 187 - "SplatAtlasGpu"
Cohesion: 0.09
Nodes (8): SplatAtlasGpu, _sub(), FakeCtx, _payload(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 188 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 189 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 192 - "test_free_zoom.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1654 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **60 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `test_scene_progress.py` to `TopicEntity`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `SplatLodMixin`, `SplatRefineMixin`, `window.py`, `SplatMixin`, `test_undo_history.py`, `test_fog_toggle.py`, `Gizmo`, `viewport_diag.py`, `record_edit`, `test_attach_survives_legacy_subscene_reload`, `viewport.py`, `PickMixin`, `WalkController`, `bake.py`, `AssetMixin`, `test_pure_select.py`, `test_link_arrows.py`, `PostFxMixin`, `test_splat_bundle.py`, `TopicEntity`, `.__init__`, `test_asset_interactivity.py`, `json`, `vp`, `look_at`, `PaintMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatAtlasMixin`, `entity_meta.py`, `HistoryMixin`, `test_splat_integration.py`, `time`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 46 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.06490384615384616 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `VideoImportDialog`, `test_outliner.py`, `SceneNavHistory`, `menubar.py`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `AssetImportDialog`, `test_fog_toggle.py`, `time`, `AddTopicDialog`, `time`, `record_edit`, `fullscreen.py`, `test_attach_survives_legacy_subscene_reload`, `TextPopupMixin`, `scene_json.py`, `normalize`, `._slide`, `TopicEntity`, `test_walk_rise.py`, `ExportHtmlMixin`, `PanelSlider`, `test_free_zoom.py`, `subscene.py`, `ImageUIMixin`, `._close_edit`, `._open_edit`, `._rebase_edit`, `win`, `test_clipping.py`, `test_image_attach.py`, `ColorPopupMixin`, `test_scene_progress.py`, `test_color_popup.py`, `lod_diag.py`, `test_fullscreen.py`, `archive_scene_copy`, `ClippingDialog`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Should `TopicEntity` be split into smaller, more focused modules?**
  _Cohesion score 0.0812807881773399 - nodes in this community are weakly interconnected._
- **Why does `GalleryWindow` connect `GalleryWindow` to `image_path`, `ImageUIMixin`, `ImageCanvas`, `test_image_attach.py`, `window.py`, `images.py`, `.reload`, `TagChipList`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
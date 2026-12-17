# Graph Report - mindMapPython  (2026-12-18)

## Corpus Check
- 222 files · ~779,049 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3563 nodes · 7523 edges · 168 communities (116 shown, 52 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 723 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `256a015e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.py
- build_text_mesh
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
- test_link_arrows.py
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- test_sceneops_sao.py
- splatsort.py
- widget.py
- outliner.py
- distill.py
- fullscreen.py
- GalleryWindow
- relayout.py
- mindmapapp
- PaintMixin
- WalkController
- viewport_paint.py
- json
- TextPanel
- htmlexport/__init__.py
- AssetMixin
- test_glb_corpus.py
- test_splat_attr.py
- Viewer
- pipeline.py
- test_splat_refine.py
- ProgressOverlay
- test_splat_decode.py
- test_outliner.py
- test_sog_lod.py
- TextPopupMixin
- test_splat_bundle.py
- splatatlas_gpu.py
- json
- timecode.py
- test_html_export.py
- test_corpus_schema.py
- test_ai_core.py
- asr.py
- ProgressOverlay
- .__init__
- test_gl_context_discipline.py
- test_asset_interactivity.py
- TopicEntity
- test_image_store.py
- PickMixin
- ImageUIMixin
- HistoryMixin
- test_video_pipeline.py
- OrbitCamera
- stubglb.py
- GpuSplatSorter
- PanelSlider
- normalize
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- test_splat_sh_degree.py
- GL
- test_pipeline.py
- SceneLibrary
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- AssetImportDialog
- mm-pick.js
- make_icon.py
- SplatBundleMixin
- json
- Viewport
- test_color_popup.py
- tree2scene.py
- test_gizmo.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- SplatRefineMixin
- resolve_asset_nodes
- math
- test_fullscreen.py
- test_splat_cull.py
- TagChipList
- ClippingDialog
- trs
- _VideoWorker
- viewport_relayout.py
- test_video_import_qt.py
- pack.py
- bench_splat_fps.py
- test_splat_lod_bundles_config.py
- .__init__
- RefineStatus
- PoseHistory
- SplatLodMixin
- test_keymap_contract.py
- test_splat_integration.py
- SplatAtlasMixin
- GpuCache
- ImageCanvas
- mm-splat.js
- record_edit
- SplatUploadMixin
- test_asset_path_resolution.py
- ColorPopupMixin
- build.py
- test_stub_quarantine.py
- VideoImportDialog
- test_architecture.py
- test_free_zoom.py
- TransformAdapter
- ref
- test_outliner_badge_is_orange_in_column_one
- viewport_postfx.py
- test_walk_mode.py
- OutlinerDock
- test_subscene.py
- walk_pop_probe.py
- _StubAttachDialog
- AddTopicDialog
- audio.py
- test_priority_uploads_go_centre_first
- BinBuilder
- _synthetic
- .rearrange_map
- pathlib
- snap
- export_html.py
- split_supported
- blur_weights
- vp
- test_gpu_prune_drops_only_stale_stranded_unready_records
- os
- _OutlineTree
- LinkHelperAdapter
- bake.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 99 edges
2. `Viewport` - 78 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 38 edges
6. `AssetEntity` - 37 edges
7. `SceneEntity` - 35 edges
8. `ActionsMixin` - 35 edges
9. `encode_scene()` - 35 edges
10. `OrbitCamera` - 34 edges

## Surprising Connections (you probably didn't know these)
- `test_hover_hint_reports_seekable_once()` --uses--> `Viewport`  [INFERRED]
  tests/unit/test_video_seek.py → src/mindmap/app/viewport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_canvas_double_click_forwards_fullscreen()` --uses--> `ImageCanvas`  [INFERRED]
  tests/unit/test_image_attach.py → src/mindmap/app/image_canvas.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (168 total, 52 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.13
Nodes (13): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), main() (+5 more)

### Community 1 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.10
Nodes (14): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance() (+6 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "viewport_splats.py"
Cohesion: 0.06
Nodes (15): _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes(), AtlasDraw, kept_count() (+7 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.15
Nodes (10): _draw_cube(), _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them() (+2 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.05
Nodes (20): OutlineMixin, _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog (+12 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 13 - "numpy"
Cohesion: 0.07
Nodes (49): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+41 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "pyside6_qtcore"
Cohesion: 0.09
Nodes (7): report(), step(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 16 - "test_subscene.py"
Cohesion: 0.13
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 17 - "test_link_arrows.py"
Cohesion: 0.07
Nodes (36): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+28 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.12
Nodes (16): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+8 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "time"
Cohesion: 0.09
Nodes (10): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run() (+2 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.13
Nodes (11): fillers_from_json(), fillers_to_json(), ground_plane_hit(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down() (+3 more)

### Community 25 - "splatsort.py"
Cohesion: 0.11
Nodes (14): resort_needed(), sort_depths(), sort_order(), scene(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+6 more)

### Community 26 - "widget.py"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 27 - "outliner.py"
Cohesion: 0.15
Nodes (11): format_tc(), count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic() (+3 more)

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.12
Nodes (15): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _hue(), _mean_radius(), _num() (+7 more)

### Community 37 - "viewport_paint.py"
Cohesion: 0.15
Nodes (7): anchor_to_control(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 38 - "json"
Cohesion: 0.12
Nodes (21): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+13 more)

### Community 40 - "htmlexport/__init__.py"
Cohesion: 0.17
Nodes (11): boot_fillers(), boot_links(), boot_topics(), runtime_from_document(), boot_document(), export_document_html(), test_boot_export_is_self_sustaining(), test_boot_payload_roundtrip_fields() (+3 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (10): attr_cpu(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle(), test_indirect_count_is_the_sort_survivor_count() (+2 more)

### Community 45 - "pipeline.py"
Cohesion: 0.10
Nodes (16): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+8 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.12
Nodes (23): _drive(), _open(), _ready_state(), _Rec, test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_level_switch_cross_fades_the_old_record_out(), test_a_not_yet_resident_blend_partner_only_prefetches(), test_a_steady_selection_switches_nothing_once_the_records_are_ready() (+15 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.16
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 49 - "test_outliner.py"
Cohesion: 0.11
Nodes (16): _asset(), FakeViewport, _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree() (+8 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (22): _encode_expmap(), _meta(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_invalid_json_is_a_parse_error(), test_leaf_bounds_contain_their_splats_in_the_raw_frame(), test_malformed_documents_raise_parse_errors() (+14 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "splatatlas_gpu.py"
Cohesion: 0.05
Nodes (27): bytes_per_splat(), live_words(), SplatAtlasGpu, _sub(), texel_runs(), pack_core(), pack_sh(), pack_shape() (+19 more)

### Community 54 - "json"
Cohesion: 0.10
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 56 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.08
Nodes (18): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+10 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "test_ai_core.py"
Cohesion: 0.13
Nodes (15): plan_chunks(), _candidates(), salvage_json(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text() (+7 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 62 - ".__init__"
Cohesion: 0.16
Nodes (8): config_path(), load_config(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density(), splat_sh_degree()

### Community 63 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.16
Nodes (7): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "TopicEntity"
Cohesion: 0.14
Nodes (6): TopicEntity, test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula(), test_topic_text_transform_reproduces_chain()

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 69 - "HistoryMixin"
Cohesion: 0.15
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "stubglb.py"
Cohesion: 0.17
Nodes (9): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_slugify(), test_stub_never_clobbers_existing_glb() (+1 more)

### Community 73 - "GpuSplatSorter"
Cohesion: 0.09
Nodes (10): _barrier(), GpuSplatSorter, _probe_barrier(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics() (+2 more)

### Community 74 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 75 - "normalize"
Cohesion: 0.12
Nodes (15): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults(), test_normalize_scale_forms() (+7 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.16
Nodes (6): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.13
Nodes (15): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+7 more)

### Community 81 - "test_pipeline.py"
Cohesion: 0.19
Nodes (7): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload(), test_quarantine_paths(), test_readd_of_loaded_asset_becomes_ready(), test_set_assets_and_pump_headless()

### Community 82 - "SceneLibrary"
Cohesion: 0.14
Nodes (6): embed_images(), norm_key(), resolve_link(), SceneLibrary, _build_meta(), export_runtime_html()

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

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 93 - "json"
Cohesion: 0.20
Nodes (10): load(), main(), crop(), naive_decode(), save_lossless(), test_missing_texture_is_not_found(), test_undersized_texture_is_rejected(), test_wrong_chunk_version_is_rejected() (+2 more)

### Community 94 - "Viewport"
Cohesion: 0.08
Nodes (15): LodRingsMixin, Viewport, vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state() (+7 more)

### Community 96 - "test_color_popup.py"
Cohesion: 0.13
Nodes (16): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+8 more)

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

### Community 103 - "resolve_asset_nodes"
Cohesion: 0.22
Nodes (4): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes()

### Community 105 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "test_splat_cull.py"
Cohesion: 0.04
Nodes (24): box_vertices(), DiagMixin, sphere_vertices(), block_boxes(), block_cull_boxes(), block_distances(), block_priority(), view_forward() (+16 more)

### Community 110 - "trs"
Cohesion: 0.05
Nodes (27): main(), synth_payload(), main(), main(), look_at(), mb(), perspective(), trs() (+19 more)

### Community 113 - "test_video_import_qt.py"
Cohesion: 0.20
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 114 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 115 - "bench_splat_fps.py"
Cohesion: 0.36
Nodes (4): main(), measure(), pct(), splats_settled()

### Community 117 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 119 - "RefineStatus"
Cohesion: 0.10
Nodes (14): node(), RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done() (+6 more)

### Community 120 - "PoseHistory"
Cohesion: 0.24
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (22): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+14 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 125 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 129 - "record_edit"
Cohesion: 0.12
Nodes (3): record_edit(), resolve_place(), test_resolve_place_zero_swap_quirk()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.33
Nodes (4): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir()

### Community 132 - "ColorPopupMixin"
Cohesion: 0.19
Nodes (4): ColorPopupMixin, as_rgb01(), rgb01_to_hex(), test_saved_scene_keeps_the_applied_overrides()

### Community 133 - "build.py"
Cohesion: 0.14
Nodes (12): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+4 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.10
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "test_free_zoom.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 139 - "ref"
Cohesion: 0.33
Nodes (4): full(), index(), ref(), test_a_failed_record_does_not_block_later_requests()

### Community 140 - "test_outliner_badge_is_orange_in_column_one"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_badge_is_orange_in_column_one(), __init__()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "test_subscene.py"
Cohesion: 0.12
Nodes (12): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first(), test_create_subscene_flow() (+4 more)

### Community 146 - "walk_pop_probe.py"
Cohesion: 0.36
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 149 - "audio.py"
Cohesion: 0.15
Nodes (11): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), _picture_bytes(), _make_wav() (+3 more)

### Community 153 - "_synthetic"
Cohesion: 0.50
Nodes (4): _synthetic(), test_block_bounds_contain_every_member_leaf(), test_block_counts_and_refs_add_up_to_the_index(), test_blocks_group_consecutive_leaves_up_to_the_target()

### Community 154 - ".rearrange_map"
Cohesion: 0.22
Nodes (4): RelayoutMixin, default_label_width(), face_label_width(), measure()

### Community 155 - "pathlib"
Cohesion: 0.14
Nodes (4): _gray(), main(), ssim(), main()

### Community 156 - "snap"
Cohesion: 1.00
Nodes (3): snap(), attempt(), done()

### Community 157 - "export_html.py"
Cohesion: 0.15
Nodes (4): ExportHtmlMixin, runtime_from_viewport(), export_viewport_html(), _viewport_payload_provider()

### Community 159 - "blur_weights"
Cohesion: 0.20
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 165 - "os"
Cohesion: 0.26
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 177 - "bake.py"
Cohesion: 0.08
Nodes (10): _cull_pad(), _median_splat_radius(), AssetError, file_sha1(), _has_draco(), load_payload(), _as_list(), _splat_world_aabb() (+2 more)

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1303 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **52 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `main.py`, `test_asset_annotations.py`, `ColorPopupMixin`, `VideoImportDialog`, `test_free_zoom.py`, `SceneNavHistory`, `test_undo_history.py`, `pyside6_qtcore`, `test_subscene.py`, `test_link_arrows.py`, `walk_pop_probe.py`, `test_fog_toggle.py`, `AddTopicDialog`, `test_walk_mode.py`, `time`, `fullscreen.py`, `export_html.py`, `._open_edit`, `._rebase_edit`, `test_outliner.py`, `TextPopupMixin`, `._slide`, `ImageUIMixin`, `PanelSlider`, `test_clipping.py`, `test_image_attach.py`, `AssetImportDialog`, `Viewport`, `test_color_popup.py`, `test_fullscreen.py`, `ClippingDialog`, `viewport_relayout.py`, `test_video_import_qt.py`, `bench_splat_fps.py`, `.__init__`, `RefineStatus`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12666666666666668 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `SplatUploadMixin`, `test_asset_annotations.py`, `MainWindow`, `ActionsMixin`, `SplatMixin`, `test_stub_quarantine.py`, `test_selection_outline.py`, `viewport_postfx.py`, `test_undo_history.py`, `pyside6_qtcore`, `test_link_arrows.py`, `test_fog_toggle.py`, `Gizmo`, `.rearrange_map`, `blur_weights`, `vp`, `PaintMixin`, `WalkController`, `AssetMixin`, `test_splat_bundle.py`, `.__init__`, `test_asset_interactivity.py`, `PickMixin`, `HistoryMixin`, `test_image_attach.py`, `test_pipeline.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `json`, `SplatRefineMixin`, `test_splat_cull.py`, `trs`, `.__init__`, `SplatLodMixin`, `test_splat_integration.py`, `SplatAtlasMixin`, `.mouseMoveEvent`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `Viewport` (e.g. with `WalkController` and `MainWindow`) actually correct?**
  _`Viewport` has 47 INFERRED edges - model-reasoned connections that need verification._
- **Should `build_text_mesh` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
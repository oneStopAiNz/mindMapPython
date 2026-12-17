# Graph Report - mindMapPython  (2026-12-18)

## Corpus Check
- 222 files · ~778,294 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3557 nodes · 7510 edges · 168 communities (118 shown, 50 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 732 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `31c5f22a`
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
- test_relayout.py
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
- stubglb.py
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
- pack.py
- json
- TextPanel
- lod_diag.py
- AssetMixin
- test_glb_corpus.py
- test_splat_attr.py
- Viewer
- pipeline.py
- test_splat_refine.py
- SceneLoadFlow
- test_splat_decode.py
- test_outliner.py
- test_sog_lod.py
- TextPopupMixin
- test_splat_bundle.py
- SplatAtlasGpu
- json
- timecode.py
- test_html_export.py
- test_corpus_schema.py
- test_ai_core.py
- asr.py
- encode_scene
- .__init__
- TopicEntity
- test_asset_interactivity.py
- .reload
- test_image_store.py
- PickMixin
- ImageUIMixin
- ProgressOverlay
- test_video_pipeline.py
- OrbitCamera
- TagChipList
- GpuSplatSorter
- PanelSlider
- normalize
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- test_splat_sh_degree.py
- GL
- scan_library
- SceneLibrary
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- mm-pick.js
- make_icon.py
- SplatBundleMixin
- make_sog_lod_fixture.py
- Viewport
- test_color_popup.py
- tree2scene.py
- test_gizmo.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- spec_constants.py
- test_splat_atlas_gpu.py
- math
- test_fullscreen.py
- test_splat_cull.py
- test_attach_survives_legacy_subscene_reload
- ClippingDialog
- trs
- test_video_import_qt.py
- Viewport
- _png
- boot_document
- viewport_splats.py
- test_splat_lod_bundles_config.py
- .__init__
- RefineStatus
- PoseHistory
- SplatLodMixin
- test_keymap_contract.py
- test_splat_integration.py
- SplatAtlasMixin
- GpuCache
- time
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
- bake.py
- TransformAdapter
- test_splat_lod_cap_state_and_cancel
- viewport_postfx.py
- test_walk_mode.py
- OutlinerDock
- _FakeViewport
- walk_pop_probe.py
- main
- AddTopicDialog
- audio.py
- .part_tint
- BinBuilder
- _StubAttachDialog
- .rearrange_map
- pathlib
- htmlexport/__init__.py
- live_words
- blur_weights
- test_text_size_scales_shared_transform_for_both_kinds
- os
- _OutlineTree
- LinkHelperAdapter
- viewport_splat_bundle.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 98 edges
2. `Viewport` - 76 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 38 edges
6. `AssetEntity` - 37 edges
7. `SceneEntity` - 35 edges
8. `ActionsMixin` - 35 edges
9. `encode_scene()` - 35 edges
10. `OrbitCamera` - 34 edges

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

## Communities (168 total, 50 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.10
Nodes (19): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+11 more)

### Community 1 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.12
Nodes (13): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too(), test_t_popup_apply_bakes_absolute_and_adds_up() (+5 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "test_relayout.py"
Cohesion: 0.06
Nodes (24): _dig(), _fp(), HistoryMixin, wrapper(), RelayoutUIMixin, audit(), _load_video_scene(), test_dense_video_scene_has_no_overlap() (+16 more)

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
Cohesion: 0.21
Nodes (4): AssetEntity, test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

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
Cohesion: 0.08
Nodes (18): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeWindow, test_asset_selection_stores_link_on_node() (+10 more)

### Community 17 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), scene(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint() (+9 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.05
Nodes (23): OrbitCamera, Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height() (+15 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "stubglb.py"
Cohesion: 0.17
Nodes (9): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_slugify(), test_stub_never_clobbers_existing_glb() (+1 more)

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.11
Nodes (13): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+5 more)

### Community 25 - "splatsort.py"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 26 - "widget.py"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 27 - "outliner.py"
Cohesion: 0.19
Nodes (7): count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.12
Nodes (15): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _hue(), _mean_radius(), _num() (+7 more)

### Community 35 - "PaintMixin"
Cohesion: 0.06
Nodes (13): PaintMixin, test_lighted_asset_feeds_the_shared_light_pool(), _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer() (+5 more)

### Community 36 - "WalkController"
Cohesion: 0.06
Nodes (5): block_priority(), _ready(), SplatRefineMixin, WalkController, test_block_priority_favors_centre_over_edge_and_behind()

### Community 37 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 38 - "json"
Cohesion: 0.15
Nodes (16): decode_scene(), hex_to_rgb01(), _ueuler(), _uv3(), corpus_files(), deep_close(), test_assets_key_additive_only(), test_decode_encode_roundtrip() (+8 more)

### Community 40 - "lod_diag.py"
Cohesion: 0.24
Nodes (9): main(), _qapp(), run(), fail(), tick(), on_done(), _settled(), _snap() (+1 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (10): attr_cpu(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle(), test_indirect_count_is_the_sort_survivor_count() (+2 more)

### Community 45 - "pipeline.py"
Cohesion: 0.11
Nodes (15): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+7 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (33): block_boxes(), ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic() (+25 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.11
Nodes (21): test_invalid_json_is_a_parse_error(), test_missing_bundle_is_not_found(), test_slice_outside_the_chunk_is_rejected(), _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values() (+13 more)

### Community 49 - "test_outliner.py"
Cohesion: 0.12
Nodes (14): _asset(), FakeViewport, _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree() (+6 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.07
Nodes (24): _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip(), test_leaf_bounds_contain_their_splats_in_the_raw_frame() (+16 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "SplatAtlasGpu"
Cohesion: 0.18
Nodes (8): bytes_per_splat(), SplatAtlasGpu, _sub(), _payload(), test_bytes_per_splat_matches_the_three_textures(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots(), test_sh_texels_follow_the_packer_at_the_slot()

### Community 54 - "json"
Cohesion: 0.15
Nodes (14): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+6 more)

### Community 56 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (15): _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe(), test_export_walks_subscenes_and_seeds_missing() (+7 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "test_ai_core.py"
Cohesion: 0.13
Nodes (15): plan_chunks(), _candidates(), salvage_json(), _client_with(), test_clamp_words(), test_client_tags_and_chat_json(), h(), test_client_transcribe_sends_base64_and_returns_text() (+7 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "encode_scene"
Cohesion: 0.14
Nodes (9): dump_scene(), encode_scene(), _euler(), link_helper(), _num_or_none(), rgb01_to_hex(), _v(), test_saved_scene_keeps_the_applied_overrides() (+1 more)

### Community 62 - ".__init__"
Cohesion: 0.15
Nodes (9): boot_links(), config_path(), load_config(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density() (+1 more)

### Community 63 - "TopicEntity"
Cohesion: 0.14
Nodes (5): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_topic_light_position_matches_original_formula()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - ".reload"
Cohesion: 0.17
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 73 - "GpuSplatSorter"
Cohesion: 0.12
Nodes (11): main(), look_at(), GpuSplatSorter, unproject(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order() (+3 more)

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
Cohesion: 0.21
Nodes (15): _gallery(), _sidecar(), test_canvas_double_click_forwards_fullscreen(), test_gallery_checked_tags_filter(), test_gallery_delete_removes_files(), test_gallery_fullscreen_hides_chrome(), test_gallery_loads_library_and_thumbs(), test_gallery_owner_filter() (+7 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.14
Nodes (8): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_monkeypaw_scene_outlines_by_assigned_text(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_tree_breaks_down_groups_and_names_every_row(), test_viewport_selection_highlights_the_row()

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (15): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+7 more)

### Community 81 - "scan_library"
Cohesion: 0.20
Nodes (6): matches_tags(), owner_records(), _query_tokens(), scan_library(), search(), tag_counts()

### Community 82 - "SceneLibrary"
Cohesion: 0.19
Nodes (4): norm_key(), resolve_link(), SceneLibrary, _build_meta()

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

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 93 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (6): load(), main(), crop(), node(), naive_decode(), save_lossless()

### Community 94 - "Viewport"
Cohesion: 0.10
Nodes (12): test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback(), test_load_state_heals_empty_fillers() (+4 more)

### Community 96 - "test_color_popup.py"
Cohesion: 0.13
Nodes (16): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+8 more)

### Community 97 - "tree2scene.py"
Cohesion: 0.23
Nodes (7): build_state(), take(), _hue(), _rgb(), scene_document(), _topic(), _uid()

### Community 98 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "spec_constants.py"
Cohesion: 0.14
Nodes (5): CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 103 - "test_splat_atlas_gpu.py"
Cohesion: 0.12
Nodes (8): texel_runs(), _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), test_texel_runs_cover_exactly_the_naive_texels(), test_texel_runs_source_offsets_follow_the_texel_order()

### Community 105 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "test_splat_cull.py"
Cohesion: 0.07
Nodes (17): block_cull_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), bundle(), _drive(), _open() (+9 more)

### Community 108 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 110 - "trs"
Cohesion: 0.05
Nodes (18): main(), main(), box_vertices(), DiagMixin, sphere_vertices(), mb(), perspective(), trs() (+10 more)

### Community 111 - "test_video_import_qt.py"
Cohesion: 0.10
Nodes (6): is_video_path(), _VideoWorker, test_dialog_values(), test_is_video_and_analysis_dir(), test_worker_run_emits_done_and_error(), win()

### Community 113 - "_png"
Cohesion: 0.28
Nodes (8): library(), _png(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_zoom_fit_and_clamps(), vp(), _window()

### Community 115 - "boot_document"
Cohesion: 0.36
Nodes (6): boot_topics(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_images_dedup_identical_bytes(), test_images_embedded_per_owner()

### Community 116 - "viewport_splats.py"
Cohesion: 0.07
Nodes (15): view_forward(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes(), kept_count() (+7 more)

### Community 117 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 119 - "RefineStatus"
Cohesion: 0.26
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 120 - "PoseHistory"
Cohesion: 0.24
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (22): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+14 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.13
Nodes (14): splat_fit_scale(), _pump_ready(), test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind(), test_pre_autofit_scene_scale_100_healed_once() (+6 more)

### Community 124 - "SplatAtlasMixin"
Cohesion: 0.22
Nodes (3): atlas_mode(), SplatAtlasMixin, AtlasDraw

### Community 125 - "GpuCache"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 126 - "time"
Cohesion: 0.16
Nodes (7): synth_payload(), lod_level_stats(), ply_stats(), stats(), main(), _Rec, run()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 133 - "build.py"
Cohesion: 0.10
Nodes (18): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+10 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.11
Nodes (3): analysis_dir(), VideoImportDialog, VideoImportMixin

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "bake.py"
Cohesion: 0.05
Nodes (15): _as_list(), _splat_world_aabb(), _depth_mask(), _set(), SplatGpu, pack_core(), pack_sh(), pack_shape() (+7 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.24
Nodes (14): _key(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_restores_orbit_band(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers(), test_sprint_reaches_triple_terminal_speed() (+6 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - "walk_pop_probe.py"
Cohesion: 0.36
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 147 - "main"
Cohesion: 0.36
Nodes (4): main(), measure(), pct(), splats_settled()

### Community 148 - "AddTopicDialog"
Cohesion: 0.18
Nodes (4): AddTopicDialog, AssetImportDialog, AttachImagesDialog, QHBoxLayout_row()

### Community 149 - "audio.py"
Cohesion: 0.14
Nodes (12): AudioError, extract_wav(), find_ffmpeg(), slice_wav(), wav_duration(), _wav_is_target(), transcribe(), _picture_bytes() (+4 more)

### Community 151 - "BinBuilder"
Cohesion: 0.09
Nodes (7): embed_images(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), BinBuilder, export_runtime_html()

### Community 154 - ".rearrange_map"
Cohesion: 0.22
Nodes (4): RelayoutMixin, default_label_width(), face_label_width(), measure()

### Community 155 - "pathlib"
Cohesion: 0.13
Nodes (4): _gray(), main(), ssim(), main()

### Community 157 - "htmlexport/__init__.py"
Cohesion: 0.11
Nodes (7): boot_fillers(), ExportHtmlMixin, runtime_from_document(), runtime_from_viewport(), export_scene_html(), export_viewport_html(), _viewport_payload_provider()

### Community 159 - "blur_weights"
Cohesion: 0.23
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 165 - "os"
Cohesion: 0.22
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 177 - "viewport_splat_bundle.py"
Cohesion: 0.07
Nodes (15): _cull_pad(), _median_splat_radius(), AssetError, file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest() (+7 more)

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1296 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `SplatUploadMixin`, `test_asset_annotations.py`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `SplatMixin`, `test_relayout.py`, `test_stub_quarantine.py`, `test_selection_outline.py`, `viewport_postfx.py`, `test_undo_history.py`, `pyside6_qtcore`, `test_link_arrows.py`, `OrbitCamera`, `test_fog_toggle.py`, `.rearrange_map`, `PaintMixin`, `WalkController`, `AssetMixin`, `test_splat_refine.py`, `viewport_splat_bundle.py`, `test_splat_bundle.py`, `.__init__`, `test_asset_interactivity.py`, `PickMixin`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `Viewport`, `test_splat_cull.py`, `test_attach_survives_legacy_subscene_reload`, `trs`, `_png`, `SplatLodMixin`, `test_splat_integration.py`, `SplatAtlasMixin`, `time`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 41 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 41 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `main.py`, `test_asset_annotations.py`, `ColorPopupMixin`, `VideoImportDialog`, `test_relayout.py`, `SceneNavHistory`, `test_undo_history.py`, `pyside6_qtcore`, `test_subscene.py`, `test_walk_mode.py`, `walk_pop_probe.py`, `main`, `test_fog_toggle.py`, `OrbitCamera`, `time`, `._open_edit`, `fullscreen.py`, `htmlexport/__init__.py`, `lod_diag.py`, `test_outliner.py`, `TextPopupMixin`, `._rebase_edit`, `._slide`, `encode_scene`, `ImageUIMixin`, `PanelSlider`, `test_clipping.py`, `._prompt_asset_import`, `Viewport`, `test_color_popup.py`, `test_fullscreen.py`, `test_attach_survives_legacy_subscene_reload`, `ClippingDialog`, `test_video_import_qt.py`, `_png`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 45 inferred relationships involving `Viewport` (e.g. with `run()` and `test_asset_annotations_survive_save_load()`) actually correct?**
  _`Viewport` has 45 INFERRED edges - model-reasoned connections that need verification._
- **Should `build_text_mesh` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
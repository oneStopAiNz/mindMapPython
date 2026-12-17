# Graph Report - mindMapPython  (2026-12-17)

## Corpus Check
- 219 files · ~738,442 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3549 nodes · 7496 edges · 169 communities (118 shown, 51 thin omitted)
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
- Tween
- Gizmo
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
- test_link_arrows.py
- asr.py
- .reload
- .__init__
- TopicEntity
- test_asset_interactivity.py
- viewport_splat_refine.py
- test_image_store.py
- PickMixin
- ImageUIMixin
- ProgressOverlay
- test_video_pipeline.py
- OrbitCamera
- pack_sh
- GpuSplatSorter
- PanelSlider
- normalize
- test_clipping.py
- test_image_attach.py
- json
- test_splat_sh_degree.py
- GL
- TagChipList
- htmlexport/__init__.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- ._prompt_asset_import
- mm-pick.js
- make_icon.py
- SplatBundleMixin
- SplatGpu
- Viewport
- test_color_popup.py
- tree2scene.py
- test_gizmo.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- OrbitCamera
- test_splat_atlas_gpu.py
- math
- test_fullscreen.py
- test_splat_cull.py
- bake.py
- ClippingDialog
- trs
- test_video_import_qt.py
- test_camera.py
- _VideoWorker
- OutlineMixin
- viewport_diag.py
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
- TextBaker
- SplatUploadMixin
- test_asset_path_resolution.py
- ColorPopupMixin
- build.py
- test_stub_quarantine.py
- VideoImportMixin
- test_architecture.py
- splatatlas_gpu.py
- TransformAdapter
- run
- viewport_postfx.py
- test_walk_mode.py
- OutlinerDock
- camera.py
- walk_pop_probe.py
- main
- AddTopicDialog
- audio.py
- test_outliner_badge_is_orange_in_column_one
- BinBuilder
- test_splat_detail_menu_contract
- .rearrange_map
- pathlib
- splatsort_gpu.py
- viewport.py
- test_splat_lod_cap_menu_contract
- ExportHtmlMixin
- os
- test_monkeypaw_scene_outlines_by_assigned_text
- menubar.py
- _OutlineTree
- _PaintStub
- search
- pathlib

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 99 edges
2. `Viewport` - 77 edges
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
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_canvas_double_click_forwards_fullscreen()` --uses--> `ImageCanvas`  [INFERRED]
  tests/unit/test_image_attach.py → src/mindmap/app/image_canvas.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (169 total, 51 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.11
Nodes (18): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+10 more)

### Community 1 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.09
Nodes (21): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_new_asset_nodes_are_typed_entities(), test_scene_entity_of_reuses_typed_instance(), test_t_popup_applies_to_topic_too() (+13 more)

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
Cohesion: 0.08
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.14
Nodes (6): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_entities_share_the_abstract_base(), test_missing_bbox_is_tolerated()

### Community 13 - "numpy"
Cohesion: 0.07
Nodes (49): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+41 more)

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "pyside6_qtcore"
Cohesion: 0.09
Nodes (3): report(), step(), SceneOpenMixin

### Community 16 - "test_subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 17 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 18 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "stubglb.py"
Cohesion: 0.15
Nodes (10): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_slugify(), test_stub_glb_is_quarantined_as_stub() (+2 more)

### Community 21 - "Client"
Cohesion: 0.11
Nodes (14): Client, _http_hint(), ModelMissing, OllamaError, ServerDown, transport(), test_cancel_between_units(), test_chat_json_retries_when_server_rejects_think() (+6 more)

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
Cohesion: 0.17
Nodes (9): count_label(), display_name(), _dot_icon(), one_line(), scene_signature(), topic_badge(), add_topic(), test_scene_signature_detects_time_change() (+1 more)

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
Cohesion: 0.05
Nodes (13): PaintMixin, test_lighted_asset_feeds_the_shared_light_pool(), _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer() (+5 more)

### Community 37 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 38 - "json"
Cohesion: 0.10
Nodes (24): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+16 more)

### Community 40 - "lod_diag.py"
Cohesion: 0.22
Nodes (10): node(), main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+2 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "test_splat_attr.py"
Cohesion: 0.10
Nodes (10): attr_cpu(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle(), test_indirect_count_is_the_sort_survivor_count() (+2 more)

### Community 45 - "pipeline.py"
Cohesion: 0.11
Nodes (14): describe(), _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run() (+6 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (31): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_failed_record_does_not_block_later_requests() (+23 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.10
Nodes (20): file_sha1(), test_load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values() (+12 more)

### Community 49 - "test_outliner.py"
Cohesion: 0.09
Nodes (21): OutlinePanel, _asset(), _key(), _qt(), _rows(), walk(), test_activating_a_row_flies_the_camera(), test_bare_keymap_keys_reach_the_viewport_from_the_tree() (+13 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.06
Nodes (26): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+18 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "SplatAtlasGpu"
Cohesion: 0.15
Nodes (9): SplatAtlasGpu, _sub(), pack_core(), pack_shape(), test_splat_payload_bakes_exact_gpu_bytes(), _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots() (+1 more)

### Community 54 - "json"
Cohesion: 0.15
Nodes (14): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner(), normalize_tags() (+6 more)

### Community 56 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (22): runtime_from_document(), boot_document(), export_document_html(), export_scene_html(), _isolated_image_dir(), _make_glb(), read_meta(), ref_off() (+14 more)

### Community 58 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 59 - "test_link_arrows.py"
Cohesion: 0.14
Nodes (16): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+8 more)

### Community 60 - "asr.py"
Cohesion: 0.07
Nodes (13): ASRCancel, ASRError, _cuda_ok(), FasterWhisperBackend, make_backend(), _fw(), _ollama(), _openai() (+5 more)

### Community 61 - ".reload"
Cohesion: 0.17
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 62 - ".__init__"
Cohesion: 0.16
Nodes (8): config_path(), load_config(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles(), splat_lod_cpu_cache_bytes(), splat_lod_density(), splat_sh_degree()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.13
Nodes (10): _has_draco(), load_payload(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles() (+2 more)

### Community 65 - "viewport_splat_refine.py"
Cohesion: 0.11
Nodes (5): block_priority(), _ready(), SplatRefineMixin, view_forward(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "pack_sh"
Cohesion: 0.25
Nodes (7): bytes_per_splat(), pack_sh(), sh_stride(), test_payload_packs_with_the_gpu_packers(), test_bytes_per_splat_matches_the_three_textures(), test_lower_degree_keeps_leading_coefficients(), test_stride_per_degree()

### Community 73 - "GpuSplatSorter"
Cohesion: 0.13
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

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
Cohesion: 0.09
Nodes (30): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), _StubAttachDialog, test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid() (+22 more)

### Community 78 - "json"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.16
Nodes (14): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree() (+6 more)

### Community 82 - "htmlexport/__init__.py"
Cohesion: 0.08
Nodes (13): norm_key(), resolve_link(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_runtime_html(), export_viewport_html(), _viewport_payload_provider() (+5 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.11
Nodes (10): _ASR, _Chat, _minimal_state(), test_build_cmd_per_player(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_format_tc(), test_hover_hint_reports_seekable_once() (+2 more)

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

### Community 92 - "SplatBundleMixin"
Cohesion: 0.06
Nodes (5): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin, AssetError

### Community 94 - "Viewport"
Cohesion: 0.09
Nodes (14): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+6 more)

### Community 96 - "test_color_popup.py"
Cohesion: 0.18
Nodes (14): component_colors(), set_component_color(), _PaintStub, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently(), test_main_window_apply_closes_popup_and_maps_colours() (+6 more)

### Community 97 - "tree2scene.py"
Cohesion: 0.16
Nodes (10): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+2 more)

### Community 98 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "OrbitCamera"
Cohesion: 0.19
Nodes (8): OrbitCamera, test_distance_clamps(), test_set_state_roundtrip_from_saved_scene(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 103 - "test_splat_atlas_gpu.py"
Cohesion: 0.10
Nodes (10): live_words(), texel_runs(), _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), test_live_words_set_exactly_the_ranges_bits() (+2 more)

### Community 105 - "math"
Cohesion: 0.17
Nodes (4): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "test_splat_cull.py"
Cohesion: 0.08
Nodes (16): block_boxes(), block_cull_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), _drive(), _open() (+8 more)

### Community 108 - "bake.py"
Cohesion: 0.17
Nodes (5): AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb()

### Community 110 - "trs"
Cohesion: 0.07
Nodes (21): main(), synth_payload(), main(), main(), look_at(), mb(), perspective(), trs() (+13 more)

### Community 112 - "test_camera.py"
Cohesion: 0.16
Nodes (8): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor(), test_screen_space_pan_reaches_the_camera_up_axis()

### Community 115 - "viewport_diag.py"
Cohesion: 0.08
Nodes (7): box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 116 - "viewport_splats.py"
Cohesion: 0.08
Nodes (19): _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes(), kept_count(), view_resort_needed() (+11 more)

### Community 117 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 119 - "RefineStatus"
Cohesion: 0.26
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 120 - "PoseHistory"
Cohesion: 0.22
Nodes (5): done(), PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.09
Nodes (13): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+5 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.12
Nodes (13): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+5 more)

### Community 125 - "GpuCache"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 126 - "time"
Cohesion: 0.21
Nodes (3): lod_level_stats(), ply_stats(), stats()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 129 - "TextBaker"
Cohesion: 0.28
Nodes (3): _as_list(), entity_text(), TextBaker

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "ColorPopupMixin"
Cohesion: 0.19
Nodes (4): ColorPopupMixin, as_rgb01(), rgb01_to_hex(), test_saved_scene_keeps_the_applied_overrides()

### Community 133 - "build.py"
Cohesion: 0.13
Nodes (15): box_model(), _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload(), _link_payloads(), _mat() (+7 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportMixin"
Cohesion: 0.08
Nodes (8): is_asr_model(), pick_chat(), _rank_asr(), analysis_dir(), VideoImportDialog, VideoImportMixin, test_pick_chat_skips_asr_and_embeddings(), test_rank_asr_prefers_large()

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "splatatlas_gpu.py"
Cohesion: 0.11
Nodes (5): AtlasDraw, _depth_mask(), _set(), tile_width(), draw_command()

### Community 139 - "run"
Cohesion: 0.43
Nodes (3): main(), _Rec, run()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.29
Nodes (11): _key(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_restores_orbit_band(), test_external_camera_change_disarms(), test_look_and_step_kinematics(), test_strafe_right_uses_screen_right_vector(), test_walk_only_moves_when_keys_held() (+3 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "camera.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 146 - "walk_pop_probe.py"
Cohesion: 0.43
Nodes (5): main(), run(), finish(), sample(), tick()

### Community 147 - "main"
Cohesion: 0.36
Nodes (4): main(), measure(), pct(), splats_settled()

### Community 148 - "AddTopicDialog"
Cohesion: 0.18
Nodes (4): AddTopicDialog, AssetImportDialog, AttachImagesDialog, QHBoxLayout_row()

### Community 149 - "audio.py"
Cohesion: 0.08
Nodes (26): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+18 more)

### Community 150 - "test_outliner_badge_is_orange_in_column_one"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_badge_is_orange_in_column_one(), __init__()

### Community 154 - ".rearrange_map"
Cohesion: 0.22
Nodes (4): RelayoutMixin, default_label_width(), face_label_width(), measure()

### Community 155 - "pathlib"
Cohesion: 0.17
Nodes (4): _gray(), main(), ssim(), main()

### Community 157 - "viewport.py"
Cohesion: 0.21
Nodes (5): boot_fillers(), boot_links(), boot_topics(), scene(), vp()

### Community 165 - "os"
Cohesion: 0.27
Nodes (7): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile()

### Community 169 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 173 - "search"
Cohesion: 0.20
Nodes (6): matches_tags(), owner_records(), _query_tokens(), scan_library(), search(), tag_counts()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1294 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `main.py`, `test_asset_annotations.py`, `ColorPopupMixin`, `VideoImportMixin`, `test_relayout.py`, `SceneNavHistory`, `test_undo_history.py`, `pyside6_qtcore`, `test_subscene.py`, `camera.py`, `walk_pop_probe.py`, `main`, `test_fog_toggle.py`, `test_walk_mode.py`, `time`, `._open_edit`, `test_splat_detail_menu_contract`, `fullscreen.py`, `test_splat_lod_cap_menu_contract`, `ExportHtmlMixin`, `lod_diag.py`, `menubar.py`, `.act_add_topic`, `test_outliner.py`, `TextPopupMixin`, `._rebase_edit`, `._slide`, `ImageUIMixin`, `PanelSlider`, `test_clipping.py`, `test_image_attach.py`, `._prompt_asset_import`, `Viewport`, `test_color_popup.py`, `test_fullscreen.py`, `ClippingDialog`, `test_video_import_qt.py`, `test_keymap_contract.py`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11375661375661375 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `main.py`, `SplatUploadMixin`, `test_asset_annotations.py`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `SplatMixin`, `test_relayout.py`, `test_stub_quarantine.py`, `run`, `test_selection_outline.py`, `viewport_postfx.py`, `test_undo_history.py`, `pyside6_qtcore`, `Gizmo`, `test_fog_toggle.py`, `.rearrange_map`, `viewport.py`, `PaintMixin`, `WalkController`, `AssetMixin`, `test_splat_refine.py`, `test_sog_lod.py`, `test_splat_bundle.py`, `.__init__`, `test_asset_interactivity.py`, `viewport_splat_refine.py`, `PickMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `test_camera.py`, `OutlineMixin`, `viewport_diag.py`, `viewport_splats.py`, `SplatLodMixin`, `SplatAtlasMixin`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `run()`) actually correct?**
  _`Viewport` has 46 INFERRED edges - model-reasoned connections that need verification._
- **Should `build_text_mesh` be split into smaller, more focused modules?**
  _Cohesion score 0.05555555555555555 - nodes in this community are weakly interconnected._
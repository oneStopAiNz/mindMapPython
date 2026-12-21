# Graph Report - mindMapPython  (2026-12-22)

## Corpus Check
- 291 files · ~1,087,837 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 4645 nodes · 9970 edges · 221 communities (160 shown, 61 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 878 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `64f1e04e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- test_ai_core.py
- SplatMixin
- TopicEntity
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- _VP
- sog_lod.py
- _OutlineTree
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- glb.py
- test_subtitles.py
- test_camera.py
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- test_gizmo.py
- test_sceneops_sao.py
- write_stub
- time
- block_boxes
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
- collect.py
- AssetMixin
- test_splat_pick.py
- normalize
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- subscene.py
- test_glb_corpus.py
- test_link_arrows.py
- test_sog_lod.py
- separating_order
- test_splat_bundle.py
- build_text_mesh
- images.py
- GpuDenseSorter
- test_relayout.py
- test_html_export.py
- AssetError
- test_walk_rise.py
- asr.py
- test_splat_attr.py
- GpuSplatSorter
- PanelSlider
- test_asset_interactivity.py
- encode_scene
- test_image_store.py
- test_subscene.py
- ImageUIMixin
- test_gl_context_discipline.py
- test_video_pipeline.py
- OrbitCamera
- look_at
- PaintMixin
- Viewport
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- splatatlas_gpu.py
- GL
- make_icon.py
- numpy
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- run
- mm-pick.js
- SplatDecoder
- test_splat_cull.py
- test_outliner.py
- test_scene_progress.py
- pack.py
- scene_json.py
- lod_diag.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- test_splat_sh_degree.py
- SlotAtlas
- viewport_splat_atlas.py
- SplatGpu
- test_fullscreen.py
- build_thoughtmap.py
- SceneLibrary
- ClippingDialog
- test_splat_atlas_mode.py
- AssetError
- WalkController
- _AddHost
- entity_meta.py
- sort_depths
- HistoryMixin
- viewport.py
- build_plan
- diag_scene_stall.py
- test_entity_meta.py
- TransformActionsMixin
- test_keymap_contract.py
- test_splat_integration.py
- record_edit
- SplatAtlasMixin
- TagChipList
- build
- mm-splat.js
- SceneLoadFlow
- topicbox.py
- test_asset_path_resolution.py
- run
- Tween
- test_stub_quarantine.py
- VideoImportDialog
- pytest
- GizmoMixin
- SplatBundleMixin
- sog_lod_select.py
- test_splat_render.py
- steps
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- AddTopicDialog
- live_words
- menubar.py
- ColorPanel
- AssetImportDialog
- test_glinfo.py
- test_distill_truncation.py
- ._bundle_refine
- RelayoutTuningDialog
- FakeTex
- scenefile.py
- release.yml
- TopicEntity
- test_distill_structure.py
- ship_assets
- test_corpus_schema.py
- GpuCache
- TextPopupMixin
- bake.py
- test_scene_update.py
- splat_face_normal
- glinfo.py
- pathlib
- outliner.py
- FakeViewport
- OutlineMixin
- with
- test_pure_select.py
- math
- .write_scene
- timecode.py
- test_pipeline.py
- viewport_splats.py
- split_supported
- viewport.py
- release
- test_architecture.py
- PoseHistory
- SplatLodMixin
- videojump.py
- parse_text
- SplatAtlasGpu
- test_roundtrip.py
- salvage_json
- _A
- SpyDict
- OrbitCamera
- .rearrange_map
- VideoImportMixin
- viewport_meta.py
- build_mac.sh script
- ollama.py
- test_video_import_qt.py
- ColorPopupMixin
- _StubAttachDialog
- make_sog_lod_fixture.py
- splatsort_gpu.py
- _VideoWorker
- .mouseMoveEvent
- _ready
- ._on_item_activated
- TransformAdapter
- test_outliner_seek_stamp_is_orange_in_the_time_column
- leaves
- OllamaBackend
- PostFxMixin
- search
- test_free_zoom.py
- test_monkeypaw_scene_outlines_by_assigned_text
- ExportHtmlMixin
- .open_scene
- _viewport_payload_provider
- win

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 110 edges
2. `Viewport` - 93 edges
3. `Viewer` - 54 edges
4. `SceneEntity` - 45 edges
5. `encode_scene()` - 44 edges
6. `AssetError` - 43 edges
7. `AssetEntity` - 41 edges
8. `TopicEntity` - 41 edges
9. `GalleryWindow` - 40 edges
10. `trs()` - 40 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_overlay_tick_fades_out()` --uses--> `ProgressOverlay`  [INFERRED]
  tests/unit/test_scene_progress.py → src/mindmap/app/loading.py
- `test_dialog_values()` --uses--> `VideoImportDialog`  [INFERRED]
  tests/unit/test_video_import_qt.py → src/mindmap/app/videoimport.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (221 total, 61 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.11
Nodes (19): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), _client_with() (+11 more)

### Community 2 - "TopicEntity"
Cohesion: 0.09
Nodes (16): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations(), test_normalize_supplies_annotation_defaults() (+8 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "_VP"
Cohesion: 0.11
Nodes (5): _StubWalk, test_double_click_arms_rise_only_for_high_wall_pivots(), test_double_click_below_eye_arms_sink_mode(), test_double_click_falls_back_to_the_reverse_ray(), _VP

### Community 8 - "sog_lod.py"
Cohesion: 0.09
Nodes (13): ChunkTextures, _expmap_unit(), _fail(), _inv_log(), _load_rgba(), make_payload(), _means_only(), merge_payloads() (+5 more)

### Community 9 - "_OutlineTree"
Cohesion: 0.14
Nodes (4): style_tree_columns(), _GlyphDelegate, _OutlineTree, _trigger_menu_chord()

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
Cohesion: 0.06
Nodes (5): report(), step(), EntityPanelMixin, SceneOpenMixin, RelayoutUIMixin

### Community 16 - "glb.py"
Cohesion: 0.10
Nodes (7): AssetJobMixin, _GlbJob, _load_payload_sync(), file_sha1(), _has_draco(), load_payload(), test_stub_glb_is_quarantined_as_stub()

### Community 17 - "test_subtitles.py"
Cohesion: 0.15
Nodes (13): find(), _fake_audio(), _mk(), test_find_prefers_stem_match(), test_find_refuses_to_guess_among_unrelated(), test_find_single_foreign_name_is_taken(), test_pipeline_auto_detects_subtitles(), test_pipeline_explicit_bad_subtitles_raise() (+5 more)

### Community 18 - "test_camera.py"
Cohesion: 0.22
Nodes (7): approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_pan_vertical_clamped(), test_screen_space_pan_reaches_the_camera_up_axis(), test_set_state_roundtrip_from_saved_scene()

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.11
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.11
Nodes (14): Client, _http_hint(), ModelMissing, OllamaError, ServerDown, transport(), test_cancel_between_units(), test_chat_json_retries_when_server_rejects_think() (+6 more)

### Community 23 - "test_gizmo.py"
Cohesion: 0.13
Nodes (19): make_gizmo(), ray_between(), test_auto_shrink_near_pivot(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_and_shrink_floor(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object() (+11 more)

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.10
Nodes (15): fillers_from_json(), fillers_to_json(), ground_plane_hit(), place_at_marker(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic() (+7 more)

### Community 25 - "write_stub"
Cohesion: 0.16
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 26 - "time"
Cohesion: 0.08
Nodes (16): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run() (+8 more)

### Community 27 - "block_boxes"
Cohesion: 0.08
Nodes (7): Binding, box_vertices(), DiagMixin, LodRingsMixin, sphere_vertices(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): fill_notes(), clamp_words(), _clean(), format_candidates(), _is_placeholder(), map_topics(), normalize_relation_kind(), _real_title() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.10
Nodes (8): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _POINT, _RECT, _WINDOWPLACEMENT

### Community 30 - "build.py"
Cohesion: 0.14
Nodes (13): _as_list(), box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload() (+5 more)

### Community 32 - "EntityMetaDialog"
Cohesion: 0.18
Nodes (3): EntityMetaDialog, _split_tags(), norm_doc()

### Community 33 - "relayout.py"
Cohesion: 0.09
Nodes (19): _spread_no_overlap(), _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _forest(), _hue() (+11 more)

### Community 35 - "PickMixin"
Cohesion: 0.07
Nodes (15): PickMixin, LinkHelperAdapter, _asset(), _Cam, _Host, _pick(), test_glb_asset_intersecting_splat_beats_the_splat(), test_hidden_splat_box_never_steals() (+7 more)

### Community 37 - "test_html_export_bundle.py"
Cohesion: 0.16
Nodes (16): main(), _bundle_scene(), _entry(), _export(), _isolated_image_dir(), _node_center(), _read_meta(), test_bundle_bakes_coarsest_level() (+8 more)

### Community 38 - "tree2scene.py"
Cohesion: 0.12
Nodes (9): build_state(), _hue(), _rgb(), _rings(), scene_document(), _slots(), _uid(), _y() (+1 more)

### Community 40 - "collect.py"
Cohesion: 0.16
Nodes (10): boot_fillers(), boot_links(), boot_topics(), boot_document(), export_document_html(), test_boot_payload_roundtrip_fields(), test_images_dedup_identical_bytes(), test_images_embedded_per_owner() (+2 more)

### Community 42 - "test_splat_pick.py"
Cohesion: 0.25
Nodes (18): splat_ray_hit(), _model(), _payload(), _project(), test_centred_splat_wins_inside_the_front_shell(), test_chunked_scan_matches_unchunked(), test_faint_front_floater_does_not_steal_the_click(), test_grazing_needle_yields_to_the_splat_under_the_cursor() (+10 more)

### Community 43 - "normalize"
Cohesion: 0.07
Nodes (27): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+19 more)

### Community 45 - "test_splat_decode.py"
Cohesion: 0.14
Nodes (19): load_payload(), _ply(), _std_row(), test_dragon_ply_real_capture(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored() (+11 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (32): ref(), bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible() (+24 more)

### Community 47 - "subscene.py"
Cohesion: 0.13
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 48 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 49 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.08
Nodes (29): decode_ref(), open_chunk(), parse_lod_meta(), _encode_expmap(), full(), index(), _meta(), test_bounds_contain_the_centres() (+21 more)

### Community 51 - "separating_order"
Cohesion: 0.21
Nodes (7): separating_order(), _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (22): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_bundle_paths_are_recognised(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot() (+14 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band_chain(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.11
Nodes (18): _picture_bytes(), add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), _norm_owner() (+10 more)

### Community 55 - "GpuDenseSorter"
Cohesion: 0.10
Nodes (13): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact() (+5 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.08
Nodes (35): audit(), _load_video_scene(), test_act_rearrange_does_not_move_camera(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive() (+27 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.07
Nodes (23): export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe() (+15 more)

### Community 58 - "AssetError"
Cohesion: 0.11
Nodes (12): Blocks, build_blocks(), _fail(), _int(), Leaf, LodIndex, walk(), SliceRef (+4 more)

### Community 59 - "test_walk_rise.py"
Cohesion: 0.12
Nodes (13): _facing(), _run(), test_classic_walk_to_a_high_point_keeps_floor_behaviour(), test_double_click_below_rise_threshold_stays_classic(), test_double_click_floor_normal_falls_back_to_classic(), test_double_click_high_wall_pivot_arms_rise_mode(), test_double_click_low_wall_pivot_arms_sink_mode(), test_double_click_small_height_gap_stays_classic_downwards() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.10
Nodes (10): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _openai() (+2 more)

### Community 61 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (15): attr_cpu(), _h16(), visible_mask(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program() (+7 more)

### Community 62 - "GpuSplatSorter"
Cohesion: 0.13
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 63 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.14
Nodes (9): test_adapter_roundtrip(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads() (+1 more)

### Community 65 - "encode_scene"
Cohesion: 0.11
Nodes (17): as_rgb01(), decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), rgb01_to_hex() (+9 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.11
Nodes (14): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_images_dir_frozen_mac_app_bundle(), test_images_dir_frozen_plain_binary() (+6 more)

### Community 67 - "test_subscene.py"
Cohesion: 0.12
Nodes (12): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_manifest_carries_subscene(), test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first() (+4 more)

### Community 69 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (21): scene_filename(), _dense_plan(), _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_camera_frames_the_final_map() (+13 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "look_at"
Cohesion: 0.12
Nodes (3): _pick_band(), splat_ray_hits(), SplatPickMixin

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.11
Nodes (29): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+21 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.16
Nodes (12): OutlinePanel, test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_glyph_delegate_paints_the_icon_column(), test_glyph_icons_keep_transparent_margins(), test_icon_column_glyph_differentiates_families(), test_renames_propagate_on_the_next_poll(), test_rows_with_children_get_a_shaded_band() (+4 more)

### Community 79 - "splatatlas_gpu.py"
Cohesion: 0.09
Nodes (12): AtlasDraw, bytes_per_splat(), _depth_mask(), _set(), pack_core(), pack_sh(), sh_stride(), tile_width() (+4 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "numpy"
Cohesion: 0.09
Nodes (29): billboard_basis(), pick_button(), splash_mesh(), world_button_pos(), _pick(), test_a_missing_level_is_never_chosen(), test_a_slow_sweep_changes_level_at_most_once_per_threshold(), test_area_shrinks_with_distance_and_behind_eye_has_negative_depth() (+21 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.10
Nodes (10): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_codec_time_video_roundtrip(), test_hover_hint_badges_knowledge_fields(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps() (+2 more)

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "run"
Cohesion: 0.13
Nodes (14): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+6 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.46
Nodes (7): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab(), slabSpan()

### Community 91 - "SplatDecoder"
Cohesion: 0.13
Nodes (4): _fail(), _parse_ply_header(), SplatDecoder, ply_stats()

### Community 92 - "test_splat_cull.py"
Cohesion: 0.10
Nodes (14): block_boxes(), block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box() (+6 more)

### Community 93 - "test_outliner.py"
Cohesion: 0.18
Nodes (12): _asset(), _key(), _qt(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_tree_has_five_named_columns() (+4 more)

### Community 94 - "test_scene_progress.py"
Cohesion: 0.10
Nodes (12): test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback(), test_load_state_heals_empty_fillers() (+4 more)

### Community 96 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 97 - "scene_json.py"
Cohesion: 0.13
Nodes (16): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+8 more)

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
Cohesion: 0.11
Nodes (15): ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_frozen_config_resolves_beside_launcher(), test_full_degree_packs_the_historic_layout() (+7 more)

### Community 102 - "SlotAtlas"
Cohesion: 0.16
Nodes (8): SlotAtlas, test_free_of_unknown_key_is_a_no_op(), test_freed_ranges_merge_and_are_reused(), test_least_recently_used_record_is_evicted_when_full(), test_ranges_are_contiguous_and_disjoint(), test_records_used_this_frame_are_never_evicted(), test_same_key_keeps_its_range(), test_too_large_or_empty_requests_are_refused()

### Community 103 - "viewport_splat_atlas.py"
Cohesion: 0.10
Nodes (12): atlas_mode(), config_path(), _default_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles() (+4 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "build_thoughtmap.py"
Cohesion: 0.25
Nodes (10): die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec(), main(), topic_message() (+2 more)

### Community 108 - "SceneLibrary"
Cohesion: 0.07
Nodes (14): embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport(), SceneLibrary, _build_meta(), export_runtime_html() (+6 more)

### Community 110 - "test_splat_atlas_mode.py"
Cohesion: 0.05
Nodes (24): fade_table(), resolve_mode(), _clip(), _FA, _FakeAtlas, FakeCtx, _FakeSlotAtlas, FakeTex (+16 more)

### Community 111 - "AssetError"
Cohesion: 0.12
Nodes (11): AssetError, decode_slices(), sample_positions(), load_lod_index(), _bbox_and_percentiles(), bake_bundle_payload(), test_missing_bundle_is_not_found(), test_sample_positions_defaults_to_the_whole_level0_set() (+3 more)

### Community 113 - "_AddHost"
Cohesion: 0.17
Nodes (4): _AddHost, test_add_topic_ground_marker_keeps_default_height(), test_add_topic_lands_at_floated_helper(), test_add_topic_stub_without_float_attr_is_safe()

### Community 114 - "entity_meta.py"
Cohesion: 0.12
Nodes (10): _annotation(), _line(), norm_lines(), read_documents(), read_notes(), read_tags(), resolve_doc(), write_documents() (+2 more)

### Community 115 - "sort_depths"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 116 - "HistoryMixin"
Cohesion: 0.14
Nodes (4): _dig(), _fp(), HistoryMixin, wrapper()

### Community 117 - "viewport.py"
Cohesion: 0.07
Nodes (20): main(), synth_payload(), main(), main(), look_at(), perspective(), trs(), CameraSpec (+12 more)

### Community 118 - "build_plan"
Cohesion: 0.10
Nodes (12): build_outline(), build_plan(), distill(), map_windows(), _node_lines(), _plan_from_candidates(), _plan_from_outline(), _plan_is_weak() (+4 more)

### Community 119 - "diag_scene_stall.py"
Cohesion: 0.39
Nodes (6): finish(), log(), ms(), _probe(), run(), traced_watch()

### Community 120 - "test_entity_meta.py"
Cohesion: 0.13
Nodes (9): qapp(), test_codec_roundtrips_meta_and_keeps_frozen_key_order(), test_html_export_payload_carries_meta(), test_manifest_annotation_keeps_meta(), test_meta_panel_edits_entity(), test_old_scenes_decode_with_empty_meta(), test_pipeline_attaches_transcript_and_subtitle_docs(), test_set_entity_meta_any_kind_and_undo() (+1 more)

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.09
Nodes (14): Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open() (+6 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 125 - "SplatAtlasMixin"
Cohesion: 0.06
Nodes (6): SplatAtlasMixin, GpuTimer, _load(), stage, atlas_probe(), atlas_rpx()

### Community 127 - "build"
Cohesion: 0.18
Nodes (11): env, name, runs-on, strategy, SKIP_ASSETS, os, target, build (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.20
Nodes (10): bucketOrder(), ensureScales(), f16(), faceNormal(), pickBand(), pickSplat(), rayHits(), resortNeeded() (+2 more)

### Community 130 - "topicbox.py"
Cohesion: 0.17
Nodes (7): box_scale(), message(), text_hexc(), text_size(), wrap(), add(), _topic()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 133 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 136 - "pytest"
Cohesion: 0.18
Nodes (10): _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples(), test_cpu_cache_default_and_range(), test_file_value_turns_it_on() (+2 more)

### Community 138 - "SplatBundleMixin"
Cohesion: 0.08
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 139 - "sog_lod_select.py"
Cohesion: 0.13
Nodes (10): block_distances(), box_distance(), leaf_bounds(), level_counts(), select_levels(), Selection, _surface(), test_rest_pose_matches_world_aabb_distance() (+2 more)

### Community 140 - "test_splat_render.py"
Cohesion: 0.12
Nodes (15): mk(), w(), _draw_cube(), _draw_splats(), scene(), cov(), px(), test_composite_fades_ao_over_coverage() (+7 more)

### Community 141 - "steps"
Cohesion: 0.24
Nodes (10): steps, GH_TOKEN, TAG, steps, env, if, name, run (+2 more)

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.10
Nodes (28): boundary_radii(), fit_ramp_q(), level_need(), q_gate(), ramp_select(), ramp_total(), window_finest(), _counts() (+20 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.10
Nodes (25): _key(), test_ctrl_double_click_walk_faces_splat_pivot(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_external_disarm_drops_pending_pivot() (+17 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - "live_words"
Cohesion: 0.25
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 147 - "menubar.py"
Cohesion: 0.24
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 151 - "test_distill_truncation.py"
Cohesion: 0.20
Nodes (3): test_num_ctx_is_opt_in_per_request(), test_salvage_repairs_plan_cut_mid_value(), test_truncation_repair_beats_interior_fragment()

### Community 152 - "._bundle_refine"
Cohesion: 0.13
Nodes (5): block_priority(), SplatRefineMixin, view_forward(), project_area(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 155 - "scenefile.py"
Cohesion: 0.18
Nodes (6): archive_scene_copy(), next_version_number(), SceneFileMixin, versions_dir(), test_archive_creates_v001_then_v002(), test_numbering_isolated_per_stem_and_robust()

### Community 156 - "release.yml"
Cohesion: 0.25
Nodes (7): concurrency, cancel-in-progress, group, jobs, name, mb(), build_linux.sh script

### Community 157 - "TopicEntity"
Cohesion: 0.14
Nodes (6): TopicEntity, test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula()

### Community 158 - "test_distill_structure.py"
Cohesion: 0.13
Nodes (4): StructuredClient, test_fill_notes_noop_when_plan_is_prose_complete(), test_five_pass_build_plan_structure(), test_outline_detail_link_note_run_in_pipeline_end_to_end()

### Community 159 - "ship_assets"
Cohesion: 0.22
Nodes (9): ship_assets, on, push, workflow_dispatch, tags, default, description, type (+1 more)

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "GpuCache"
Cohesion: 0.21
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 163 - "bake.py"
Cohesion: 0.07
Nodes (9): is_bundle_path(), is_splat_file(), AssetBaker, _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb(), BinBuilder (+1 more)

### Community 164 - "test_scene_update.py"
Cohesion: 0.16
Nodes (7): _StubViewport, _StubWin, test_archive_never_saved_scene_returns_none(), test_menu_wires_ctrl_u(), test_update_archives_then_overwrites_and_shows_wheel(), test_update_never_saved_scene_prompts_save_first(), _wait_update()

### Community 165 - "splat_face_normal"
Cohesion: 0.28
Nodes (6): splat_face_normal(), _disc(), test_face_normal_follows_the_quat_and_the_node_transform(), test_face_normal_is_the_thin_axis_of_a_flat_disc(), test_face_normal_rejects_blob_needle_and_missing_rows(), test_pick_splat_queues_camera_side_normal()

### Community 166 - "glinfo.py"
Cohesion: 0.20
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 167 - "pathlib"
Cohesion: 0.05
Nodes (9): main(), repo_root(), _gray(), main(), ssim(), main(), verdict(), main() (+1 more)

### Community 168 - "outliner.py"
Cohesion: 0.11
Nodes (12): _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual(), scene_signature() (+4 more)

### Community 171 - "with"
Cohesion: 0.25
Nodes (8): with, cache, if-no-files-found, name, path, pattern, python-version, retention-days

### Community 173 - "math"
Cohesion: 0.13
Nodes (7): fan_positions(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent(), test_fan_layout_matches_spec_arc()

### Community 174 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 175 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 176 - "test_pipeline.py"
Cohesion: 0.19
Nodes (7): test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload(), test_quarantine_paths(), test_readd_of_loaded_asset_becomes_ready(), test_set_assets_and_pump_headless()

### Community 177 - "viewport_splats.py"
Cohesion: 0.08
Nodes (15): _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes(), perrec_rpx(), record_paint() (+7 more)

### Community 179 - "viewport.py"
Cohesion: 0.10
Nodes (8): SplatUploadMixin, anchor_to_control(), arrow(), box_edges(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 180 - "release"
Cohesion: 0.33
Nodes (6): release, contents, if, needs, permissions, runs-on

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 182 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 185 - "videojump.py"
Cohesion: 0.23
Nodes (9): format_tc(), build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player() (+1 more)

### Community 186 - "parse_text"
Cohesion: 0.19
Nodes (8): _clean_line(), load(), parse_text(), _seconds(), test_parse_dedupes_consecutive_identical_cues(), test_parse_empty_on_garbage(), test_parse_srt_numbering_comma_millis_and_dashes(), test_parse_vtt_cues_times_and_junk_stripping()

### Community 187 - "SplatAtlasGpu"
Cohesion: 0.07
Nodes (15): SplatAtlasGpu, _sub(), texel_runs(), pack_shape(), _covered(), FakeCtx, FakeFbo, _naive() (+7 more)

### Community 188 - "test_roundtrip.py"
Cohesion: 0.23
Nodes (9): corpus_files(), deep_close(), test_assets_key_additive_only(), test_decode_encode_roundtrip(), test_dump_json_is_web_loadable_shape(), test_hex_roundtrip(), test_inverted_light_semantics_preserved(), test_links_stored_on_start_topic_only() (+1 more)

### Community 189 - "salvage_json"
Cohesion: 0.18
Nodes (9): _candidates(), DistillError, _repair_truncation(), salvage_json(), test_salvage_json_fenced_and_prose(), test_salvage_json_plain(), test_salvage_json_prefers_balanced_object(), test_salvage_json_raises_on_garbage() (+1 more)

### Community 192 - "OrbitCamera"
Cohesion: 0.21
Nodes (7): OrbitCamera, test_distance_clamps(), test_near_far_guard_pulls_near_under_far(), test_set_clipping_clamps_into_bands(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band()

### Community 194 - ".rearrange_map"
Cohesion: 0.25
Nodes (4): default_label_width(), face_label_width(), measure(), test_dense_import_has_no_overlapping_footprints()

### Community 199 - "ollama.py"
Cohesion: 0.20
Nodes (6): base_url(), is_asr_model(), pick_chat(), _rank_asr(), _size_of(), test_pick_chat_skips_asr_and_embeddings()

### Community 200 - "test_video_import_qt.py"
Cohesion: 0.25
Nodes (3): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir()

### Community 203 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 210 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 211 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 214 - "search"
Cohesion: 0.40
Nodes (3): matches_tags(), _query_tokens(), search()

### Community 215 - "test_free_zoom.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 216 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.33
Nodes (5): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles(), test_tree_breaks_down_groups_and_names_every_row()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1744 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **61 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `SplatMixin`, `TopicEntity`, `test_asset_path_resolution.py`, `Tween`, `ActionsMixin`, `MainWindow`, `test_stub_quarantine.py`, `GizmoMixin`, `SplatBundleMixin`, `test_selection_outline.py`, `test_undo_history.py`, `window.py`, `glb.py`, `test_fog_toggle.py`, `Gizmo`, `._bundle_refine`, `time`, `block_boxes`, `TopicEntity`, `GpuCache`, `PickMixin`, `WalkController`, `AssetMixin`, `OutlineMixin`, `test_pure_select.py`, `test_splat_refine.py`, `test_pipeline.py`, `test_link_arrows.py`, `viewport.py`, `test_splat_bundle.py`, `build_text_mesh`, `PoseHistory`, `SplatLodMixin`, `test_relayout.py`, `OrbitCamera`, `test_asset_interactivity.py`, `viewport_meta.py`, `look_at`, `PaintMixin`, `test_image_attach.py`, `.mouseMoveEvent`, `_ready`, `PostFxMixin`, `test_video_seek.py`, `test_fillers.py`, `test_splat_cull.py`, `test_scene_progress.py`, `viewport_splat_atlas.py`, `HistoryMixin`, `test_entity_meta.py`, `test_splat_integration.py`, `SplatAtlasMixin`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Are the 55 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 55 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10695187165775401 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TopicEntity`, `run`, `SceneNavHistory`, `ProgressOverlay`, `test_undo_history.py`, `window.py`, `OutlinerDock`, `AddTopicDialog`, `test_walk_mode.py`, `menubar.py`, `ColorPanel`, `AssetImportDialog`, `test_fog_toggle.py`, `RelayoutTuningDialog`, `time`, `scenefile.py`, `fullscreen.py`, `TextPopupMixin`, `test_scene_update.py`, `TextPanel`, `normalize`, `subscene.py`, `test_relayout.py`, `test_walk_rise.py`, `PanelSlider`, `encode_scene`, `VideoImportMixin`, `ImageUIMixin`, `._slide`, `test_video_import_qt.py`, `ColorPopupMixin`, `Viewport`, `test_clipping.py`, `test_image_attach.py`, `test_free_zoom.py`, `test_monkeypaw_scene_outlines_by_assigned_text`, `ExportHtmlMixin`, `win`, `test_outliner.py`, `test_scene_progress.py`, `scene_json.py`, `lod_diag.py`, `test_fullscreen.py`, `ClippingDialog`, `TransformActionsMixin`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.068) - this node is a cross-community bridge._
- **Should `SplatMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.10952380952380952 - nodes in this community are weakly interconnected._
- **Why does `WalkController` connect `WalkController` to `viewport_splat_atlas.py`, `Viewport`, `.mouseMoveEvent`, `_ready`, `window.py`, `viewport.py`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
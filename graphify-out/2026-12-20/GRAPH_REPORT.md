# Graph Report - mindMapPython  (2026-12-20)

## Corpus Check
- 245 files · ~817,756 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3911 nodes · 8273 edges · 185 communities (129 shown, 56 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 759 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2bc2dbe8`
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
- test_outliner.py
- build_thoughtmap.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- ProgressOverlay
- test_undo_history.py
- window.py
- SplatMixin
- viewport_splats.py
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- test_sceneops_sao.py
- SplatAtlasGpu
- stubglb.py
- RefineStatus
- distill.py
- fullscreen.py
- viewport_relayout.py
- GalleryWindow
- relayout.py
- mindmapapp
- mb
- WalkController
- glb.py
- encode_scene
- TextPanel
- collect.py
- AssetMixin
- test_glb_corpus.py
- viewport_diag.py
- Viewer
- test_splat_decode.py
- test_splat_refine.py
- videojump.py
- test_splat_atlas_gpu.py
- PickMixin
- test_sog_lod.py
- sort_depths
- test_splat_bundle.py
- build_text_mesh
- images.py
- test_relayout.py
- test_html_export.py
- test_splat_cull.py
- build.py
- asr.py
- SplatGpu
- .__init__
- resolve_mode
- test_asset_interactivity.py
- test_subscene.py
- test_image_store.py
- tree2scene.py
- ImageUIMixin
- test_link_arrows.py
- test_video_pipeline.py
- OrbitCamera
- live_words
- GpuDenseSorter
- test_splat_attr.py
- ImageCanvas
- test_clipping.py
- test_image_attach.py
- test_outliner.py
- test_splat_sh_degree.py
- GL
- make_icon.py
- test_gizmo.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- pipeline.py
- mm-pick.js
- test_sog_lod_select.py
- SplatBundleMixin
- PanelSlider
- Viewport
- _FakeAtlas
- GpuDenseSorter
- math
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- .write_scene
- trs
- test_fullscreen.py
- test_gl_context_discipline.py
- TagChipList
- ClippingDialog
- BinBuilder
- test_splat_atlas_mode.py
- .reload
- RelayoutTuningDialog
- image_path
- HistoryMixin
- fade_table
- SceneLoadFlow
- OutlineMixin
- test_monkeypaw_scene_outlines_by_assigned_text
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- timecode.py
- test_outliner_seek_stamp_is_orange_in_the_time_column
- leaves
- TransformActionsMixin
- mm-splat.js
- export_html.py
- main.py
- test_asset_path_resolution.py
- check_l0_vs_ply.py
- bake.py
- test_stub_quarantine.py
- VideoImportDialog
- test_splat_lod_bundles_config.py
- GizmoMixin
- pack_shape
- record_edit
- test_color_popup.py
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- AssetBaker
- math
- TransformAdapter
- ColorPanel
- TextBaker
- lod_diag.py
- glinfo.py
- FakeCtx
- menubar.py
- make_sog_lod_fixture.py
- test_free_zoom.py
- AtlasDraw
- test_video_import_qt.py
- sh_stride
- .read_splats
- test_corpus_schema.py
- _OutlineTree
- TextPopupMixin
- PoseHistory
- ._on_item_activated
- _FakeSlotAtlas
- DiagMixin
- pathlib
- outliner.py
- AddTopicDialog
- sphere_vertices
- FakeViewport
- test_pure_select.py
- history.py
- _Prog
- test_live_words_matches_the_bit_array_oracle
- test_gpu_timer.py
- test_attach_survives_legacy_subscene_reload
- run
- test_color_popup.py
- test_architecture.py
- .open_scene
- _StubAttachDialog

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 97 edges
2. `Viewport` - 79 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `AssetEntity` - 39 edges
6. `trs()` - 39 edges
7. `TopicEntity` - 37 edges
8. `OutlinePanel` - 37 edges
9. `encode_scene()` - 36 edges
10. `SceneEntity` - 35 edges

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

## Communities (185 total, 56 thin omitted)

### Community 0 - "test_ai_core.py"
Cohesion: 0.07
Nodes (27): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+19 more)

### Community 1 - "numpy"
Cohesion: 0.12
Nodes (27): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+19 more)

### Community 2 - "TopicEntity"
Cohesion: 0.06
Nodes (20): TopicEntity, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_entities_share_the_abstract_base(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool() (+12 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 7 - "test_outliner.py"
Cohesion: 0.17
Nodes (12): _asset(), _key(), _qt(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_columns_are_user_resizable(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree(), test_tree_has_five_named_columns() (+4 more)

### Community 8 - "build_thoughtmap.py"
Cohesion: 0.25
Nodes (10): die(), find_app_exe(), find_repo_root(), first_line(), load_codec(), load_spec(), main(), topic_message() (+2 more)

### Community 9 - "test_splat_render.py"
Cohesion: 0.16
Nodes (10): _draw_cube(), _draw_splats(), test_composite_fades_ao_over_coverage(), test_coverage_attachment_records_splat_alpha(), test_coverage_format_is_float_backed(), test_nearer_opaque_still_occludes_splats(), test_splat_projection_and_colors(), test_splats_blend_over_opaque_behind_them() (+2 more)

### Community 10 - "SceneNavHistory"
Cohesion: 0.06
Nodes (19): _same_path(), SceneNavHistory, SceneNavMixin, restore(), _FakeWin, test_back_forward_flow_with_buttons(), test_failed_nav_load_keeps_history(), test_home_button_returns_to_the_first_scene() (+11 more)

### Community 11 - "test_selection_outline.py"
Cohesion: 0.07
Nodes (19): _click(), _Ctx, _Fbo, _node(), _Obj, _picks(), _Prog, _Stub (+11 more)

### Community 12 - "AssetEntity"
Cohesion: 0.16
Nodes (5): AssetEntity, test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_missing_bbox_is_tolerated()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "window.py"
Cohesion: 0.07
Nodes (6): report(), step(), _POINT, _RECT, SceneOpenMixin, RelayoutUIMixin

### Community 17 - "viewport_splats.py"
Cohesion: 0.06
Nodes (26): atlas_mode(), _ema(), _slim_key(), splat_cull_params(), aabb_visible(), bounds_from_parts(), frustum_planes(), atlas_probe() (+18 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.15
Nodes (12): OrbitCamera, approx(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped(), test_polar_clamp_never_below_floor() (+4 more)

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
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 24 - "test_sceneops_sao.py"
Cohesion: 0.10
Nodes (15): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional() (+7 more)

### Community 25 - "SplatAtlasGpu"
Cohesion: 0.11
Nodes (3): SplatAtlasGpu, test_capacity_and_attr_rows_clamp_to_free_vram(), test_lru_evicts_an_unused_record_when_the_atlas_is_full()

### Community 26 - "stubglb.py"
Cohesion: 0.18
Nodes (8): ensure_plan_assets(), prompt_text(), slugify(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 27 - "RefineStatus"
Cohesion: 0.23
Nodes (4): RefineStatus, _FakeViewport, test_line_is_empty_when_nothing_refines(), test_line_reads_refining_n_of_m_chunks()

### Community 28 - "distill.py"
Cohesion: 0.12
Nodes (22): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, clamp_words(), _clean() (+14 more)

### Community 29 - "fullscreen.py"
Cohesion: 0.11
Nodes (6): _env(), _fs_inset(), FullscreenMixin, _MONITORINFO, _on_windows(), _WINDOWPLACEMENT

### Community 33 - "relayout.py"
Cohesion: 0.07
Nodes (22): RelayoutMixin, _asset_extent(), build_tree(), _compact(), default_label_width(), effective_times(), face_label_width(), measure() (+14 more)

### Community 35 - "mb"
Cohesion: 0.07
Nodes (14): main(), main(), PaintMixin, look_at(), mb(), perspective(), trs(), cube_geometry() (+6 more)

### Community 37 - "glb.py"
Cohesion: 0.19
Nodes (7): file_sha1(), _has_draco(), load_payload(), test_load_payload(), test_stub_glb_is_quarantined_as_stub(), test_dragon_ply_real_capture(), test_ply_decode_bakes_values()

### Community 38 - "encode_scene"
Cohesion: 0.11
Nodes (24): main(), repo_root(), decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none() (+16 more)

### Community 40 - "collect.py"
Cohesion: 0.08
Nodes (16): boot_fillers(), boot_links(), boot_topics(), embed_images(), norm_key(), resolve_link(), runtime_from_document(), runtime_from_viewport() (+8 more)

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "viewport_diag.py"
Cohesion: 0.22
Nodes (3): box_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent()

### Community 45 - "test_splat_decode.py"
Cohesion: 0.10
Nodes (24): AssetError, test_invalid_json_is_a_parse_error(), test_missing_bundle_is_not_found(), test_missing_texture_is_not_found(), test_slice_outside_the_chunk_is_rejected(), test_undersized_texture_is_rejected(), test_wrong_chunk_version_is_rejected(), _ply() (+16 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.07
Nodes (31): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_block_with_its_centre_behind_the_eye_stays_visible(), test_a_failed_record_does_not_block_later_requests() (+23 more)

### Community 47 - "videojump.py"
Cohesion: 0.27
Nodes (7): build_cmd(), _default_popen(), find_player(), _kind(), launch(), _os_startfile(), test_build_cmd_per_player()

### Community 48 - "test_splat_atlas_gpu.py"
Cohesion: 0.13
Nodes (8): _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), _payload(), test_sh_texels_follow_the_packer_at_the_slot(), test_texel_runs_cover_exactly_the_naive_texels()

### Community 49 - "PickMixin"
Cohesion: 0.10
Nodes (3): PickMixin, anchor_to_control(), LinkHelperAdapter

### Community 50 - "test_sog_lod.py"
Cohesion: 0.05
Nodes (22): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+14 more)

### Community 51 - "sort_depths"
Cohesion: 0.12
Nodes (13): resort_needed(), sort_depths(), sort_order(), scene(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single() (+5 more)

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "build_text_mesh"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 54 - "images.py"
Cohesion: 0.12
Nodes (16): add_tag(), import_image(), import_images(), matches_tags(), _norm_owner(), normalize_tags(), owner_records(), _query_tokens() (+8 more)

### Community 56 - "test_relayout.py"
Cohesion: 0.09
Nodes (31): audit(), _load_video_scene(), test_cross_links_cluster_topics(), test_dense_video_scene_has_no_overlap(), test_edit_menu_has_rearrange_with_ctrl_r(), test_empty_and_degenerate_scenes(), test_forest_cycle_and_coincident_inputs_survive(), test_label_width_heuristic_and_face_callback() (+23 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (23): export_document_html(), export_scene_html(), _isolated_image_dir(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene() (+15 more)

### Community 58 - "test_splat_cull.py"
Cohesion: 0.07
Nodes (18): LodRingsMixin, block_boxes(), block_cull_boxes(), main(), _Rec, run(), bundle(), _drive() (+10 more)

### Community 59 - "build.py"
Cohesion: 0.14
Nodes (13): _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload(), _link_payloads(), arrow(), box_edges() (+5 more)

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 62 - ".__init__"
Cohesion: 0.06
Nodes (15): SplatAtlasMixin, GpuCache, config_path(), load_config(), splat_atlas(), splat_gpu_cache_bytes(), splat_lod_budget(), splat_lod_bundles() (+7 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "test_subscene.py"
Cohesion: 0.07
Nodes (19): basic_subscene_state(), resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), _FakeViewport, _FakeWindow (+11 more)

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "tree2scene.py"
Cohesion: 0.10
Nodes (16): build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic(), _uid() (+8 more)

### Community 69 - "test_link_arrows.py"
Cohesion: 0.13
Nodes (17): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+9 more)

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "live_words"
Cohesion: 0.25
Nodes (4): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), test_live_diff_spans_and_identity()

### Community 73 - "GpuDenseSorter"
Cohesion: 0.13
Nodes (8): GpuSplatSorter, _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order(), test_gpu_sort_matches_cpu_oracle_semantics(), test_gpu_sort_sort_into_vbo(), test_supported_probe()

### Community 74 - "test_splat_attr.py"
Cohesion: 0.07
Nodes (15): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+7 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.22
Nodes (7): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_pick_ray_uses_live_planes(), test_viewport_action_returns_effective_planes()

### Community 77 - "test_image_attach.py"
Cohesion: 0.15
Nodes (23): _gallery(), library(), _png(), _sidecar(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection(), test_attach_without_selection_lands_unsorted(), test_canvas_double_click_forwards_fullscreen() (+15 more)

### Community 78 - "test_outliner.py"
Cohesion: 0.15
Nodes (12): OutlinePanel, test_branch_cells_stay_dark(), test_clicking_a_row_selects_through_the_viewport(), test_glyph_delegate_paints_the_icon_column(), test_glyph_icons_keep_transparent_margins(), test_icon_column_glyph_differentiates_families(), test_renames_propagate_on_the_next_poll(), test_rows_with_children_get_a_shaded_band() (+4 more)

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.14
Nodes (17): pack_sh(), test_payload_packs_with_the_gpu_packers(), ctx(), _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read() (+9 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.11
Nodes (9): _ASR, _Chat, _minimal_state(), test_codec_frozen_key_order_holds_without_time(), test_format_tc(), test_hover_hint_reports_seekable_once(), test_pipeline_stores_video_and_timestamps(), test_topic_badge_text() (+1 more)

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
Cohesion: 0.13
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "test_sog_lod_select.py"
Cohesion: 0.12
Nodes (22): _pick(), test_a_missing_level_is_never_chosen(), test_a_slow_sweep_changes_level_at_most_once_per_threshold(), test_area_shrinks_with_distance_and_behind_eye_has_negative_depth(), test_band_holds_the_coarser_level_when_refining_is_not_yet_allowed(), test_band_holds_the_finer_level_when_within_25_percent_over_target(), test_budget_coarsens_the_farthest_leaves_first(), test_budget_is_not_touched_when_it_fits() (+14 more)

### Community 92 - "SplatBundleMixin"
Cohesion: 0.06
Nodes (4): _Bundle, _cull_pad(), _median_splat_radius(), SplatBundleMixin

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.08
Nodes (14): Viewport, vp(), test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence() (+6 more)

### Community 97 - "GpuDenseSorter"
Cohesion: 0.07
Nodes (15): _ph(), unpack_rows(), GpuDenseSorter, draw_command(), _barrier(), _probe_barrier(), _ctx430(), _read_ic() (+7 more)

### Community 98 - "math"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - ".write_scene"
Cohesion: 0.25
Nodes (7): box_scale(), Builder, make_uid(), walk(), slugify(), text_hexc(), warn()

### Community 105 - "trs"
Cohesion: 0.05
Nodes (11): main(), synth_payload(), PostFxMixin, SplatUploadMixin, _depth_mask(), tile_width(), CameraSpec, ControlsSpec (+3 more)

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.29
Nodes (7): _make_vp(), _mirror_nodes(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_config_validator_rejects_unknown_atlas(), test_mirror_check_mode_never_throttles(), test_mirror_serves_primaries_and_refuses_secondaries_when_tight()

### Community 112 - ".reload"
Cohesion: 0.13
Nodes (3): is_image_path(), split_supported(), test_lod_meta_is_routed_as_a_model_not_as_other()

### Community 115 - "image_path"
Cohesion: 0.39
Nodes (4): delete_image(), image_path(), images_dir(), sidecar_path()

### Community 117 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 120 - "test_monkeypaw_scene_outlines_by_assigned_text"
Cohesion: 0.33
Nodes (5): _rows(), walk(), test_monkeypaw_scene_outlines_by_assigned_text(), test_outliner_dock_spawns_floats_and_toggles(), test_tree_breaks_down_groups_and_names_every_row()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.06
Nodes (23): Binding, Keymap, exponential_in_out(), Tween, TweenSystem, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound() (+15 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "timecode.py"
Cohesion: 0.20
Nodes (9): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), test_match_time_finds_segment_by_keywords() (+1 more)

### Community 125 - "test_outliner_seek_stamp_is_orange_in_the_time_column"
Cohesion: 0.33
Nodes (4): _row_map(), walk(), test_outliner_seek_stamp_is_orange_in_the_time_column(), __init__()

### Community 126 - "leaves"
Cohesion: 0.40
Nodes (3): layout_scene(), walk(), leaves()

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 130 - "main.py"
Cohesion: 0.06
Nodes (32): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), snap() (+24 more)

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "check_l0_vs_ply.py"
Cohesion: 0.29
Nodes (3): lod_level_stats(), ply_stats(), stats()

### Community 133 - "bake.py"
Cohesion: 0.18
Nodes (4): _as_list(), entity_text(), _heal_and_seat(), _splat_world_aabb()

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.07
Nodes (5): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_worker_run_emits_done_and_error()

### Community 136 - "test_splat_lod_bundles_config.py"
Cohesion: 0.31
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 138 - "pack_shape"
Cohesion: 0.23
Nodes (4): _sub(), pack_core(), pack_shape(), test_records_round_trip_through_their_slots()

### Community 140 - "test_color_popup.py"
Cohesion: 0.16
Nodes (6): ColorPopupMixin, as_rgb01(), component_colors(), rgb01_to_hex(), test_main_window_apply_closes_popup_and_maps_colours(), test_saved_scene_keeps_the_applied_overrides()

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.08
Nodes (8): block_distances(), block_priority(), SplatRefineMixin, view_forward(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 145 - "AssetBaker"
Cohesion: 0.27
Nodes (3): AssetBaker, _resolve_asset_file(), resolve_asset_nodes()

### Community 146 - "math"
Cohesion: 0.10
Nodes (8): style_dict(), clamp_cache_bytes(), blur_offsets(), blur_weights(), test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values()

### Community 149 - "TextBaker"
Cohesion: 0.22
Nodes (4): box_model(), TextBaker, _mat(), _topic_payload()

### Community 150 - "lod_diag.py"
Cohesion: 0.22
Nodes (10): node(), main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+2 more)

### Community 151 - "glinfo.py"
Cohesion: 0.21
Nodes (5): _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 152 - "FakeCtx"
Cohesion: 0.22
Nodes (5): FakeCtx, FakeTex, _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics()

### Community 153 - "menubar.py"
Cohesion: 0.28
Nodes (4): _action_labels(), controls_html(), install_menus(), show_controls_dialog()

### Community 154 - "make_sog_lod_fixture.py"
Cohesion: 0.39
Nodes (5): load(), main(), crop(), naive_decode(), save_lossless()

### Community 155 - "test_free_zoom.py"
Cohesion: 0.18
Nodes (7): test_distance_clamps(), test_act_free_zoom_keeps_checkable_in_sync(), test_default_off_spec_clamp_active(), test_disable_reclamps_distance_at_once(), test_free_zoom_dollies_past_the_spec_band(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 157 - "test_video_import_qt.py"
Cohesion: 0.20
Nodes (4): is_video_path(), test_dialog_values(), test_is_video_and_analysis_dir(), win()

### Community 158 - "sh_stride"
Cohesion: 0.32
Nodes (3): bytes_per_splat(), sh_stride(), test_bytes_per_splat_matches_the_three_textures()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 163 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 167 - "pathlib"
Cohesion: 0.07
Nodes (10): lod_converged(), main(), measure(), pct(), splats_settled(), _gray(), main(), ssim() (+2 more)

### Community 168 - "outliner.py"
Cohesion: 0.09
Nodes (15): format_tc(), _bold(), count_label(), display_name(), _dot_icon(), _icon(), one_line(), row_visual() (+7 more)

### Community 169 - "AddTopicDialog"
Cohesion: 0.17
Nodes (3): AddTopicDialog, AssetImportDialog, QHBoxLayout_row()

### Community 176 - "test_live_words_matches_the_bit_array_oracle"
Cohesion: 0.40
Nodes (4): _clip(), _oracle(), test_live_words_matches_the_bit_array_oracle(), test_live_words_random_ranges_match_oracle()

### Community 177 - "test_gpu_timer.py"
Cohesion: 0.10
Nodes (9): GpuTimer, _load(), stage, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission() (+1 more)

### Community 178 - "test_attach_survives_legacy_subscene_reload"
Cohesion: 0.22
Nodes (6): _legacy_scene(), test_asset_uid_survives_manifest_roundtrip(), test_attach_survives_legacy_subscene_reload(), test_duplicate_asset_gets_fresh_uid(), test_legacy_manifest_uid_survives_reload(), load_uid()

### Community 179 - "run"
Cohesion: 0.36
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 180 - "test_color_popup.py"
Cohesion: 0.21
Nodes (11): set_component_color(), _PaintStub, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_each_component_colours_independently(), test_point_light_uniform_uses_the_light_row(), test_rgb_forms_all_land_on_the_same_component(), test_roundtrip_preserves_three_distinct_colours() (+3 more)

### Community 181 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1463 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `TopicEntity`, `main.py`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `test_stub_quarantine.py`, `GizmoMixin`, `test_selection_outline.py`, `viewport_splat_refine.py`, `window.py`, `SplatMixin`, `viewport_splats.py`, `math`, `test_fog_toggle.py`, `Gizmo`, `test_undo_history.py`, `test_free_zoom.py`, `relayout.py`, `mb`, `DiagMixin`, `AssetMixin`, `test_pure_select.py`, `.mouseMoveEvent`, `test_splat_refine.py`, `PickMixin`, `test_attach_survives_legacy_subscene_reload`, `test_splat_bundle.py`, `test_relayout.py`, `test_splat_cull.py`, `.__init__`, `test_asset_interactivity.py`, `test_link_arrows.py`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `trs`, `HistoryMixin`, `OutlineMixin`, `_ema`, `test_splat_integration.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `test_ai_core.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0730804810360777 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `export_html.py`, `main.py`, `TopicEntity`, `VideoImportDialog`, `test_outliner.py`, `SceneNavHistory`, `test_color_popup.py`, `._open_edit`, `test_undo_history.py`, `window.py`, `test_walk_mode.py`, `test_fog_toggle.py`, `lod_diag.py`, `time`, `test_free_zoom.py`, `test_video_import_qt.py`, `fullscreen.py`, `TextPopupMixin`, `pathlib`, `AddTopicDialog`, `test_attach_survives_legacy_subscene_reload`, `run`, `test_color_popup.py`, `._slide`, `test_relayout.py`, `test_subscene.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `PanelSlider`, `Viewport`, `test_fullscreen.py`, `ClippingDialog`, `RelayoutTuningDialog`, `test_monkeypaw_scene_outlines_by_assigned_text`, `test_keymap_contract.py`, `test_splat_integration.py`, `TransformActionsMixin`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `Viewport` (e.g. with `run()` and `test_asset_annotations_survive_save_load()`) actually correct?**
  _`Viewport` has 47 INFERRED edges - model-reasoned connections that need verification._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.12162162162162163 - nodes in this community are weakly interconnected._
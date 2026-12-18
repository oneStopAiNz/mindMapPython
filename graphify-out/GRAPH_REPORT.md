# Graph Report - mindMapPython  (2026-12-19)

## Corpus Check
- 238 files · ~809,885 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: .glb 5, (none) 2, .ico 1)

## Summary
- 3811 nodes · 8044 edges · 184 communities (128 shown, 56 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 762 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `cea4d314`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.py
- test_sog_lod_rings.py
- test_asset_annotations.py
- check_sao_mask.py
- entities.py
- MainWindow
- ActionsMixin
- SplatMixin
- test_pipeline.py
- test_splat_render.py
- SceneNavHistory
- test_selection_outline.py
- AssetEntity
- test_splat_order.py
- test_undo_history.py
- pyside6_qtcore
- pack_shape
- GpuTimer
- OrbitCamera
- test_fog_toggle.py
- Gizmo
- Client
- SceneEntity
- time
- viewport_actions.py
- SplatAtlasGpu
- widget.py
- scene_signature
- distill.py
- fullscreen.py
- GalleryWindow
- relayout.py
- mindmapapp
- mb
- WalkController
- Tween
- encode_scene
- TextPanel
- collect.py
- AssetMixin
- test_glb_corpus.py
- htmlexport/__init__.py
- Viewer
- pipeline.py
- test_splat_refine.py
- build_text_mesh
- test_splat_decode.py
- test_outliner.py
- test_sog_lod.py
- ColorPopupMixin
- test_splat_bundle.py
- textgeom.py
- images.py
- test_link_arrows.py
- test_html_export.py
- tree2scene.py
- TopicEntity
- asr.py
- ProgressOverlay
- build_thoughtmap.py
- OutlineMixin
- test_asset_interactivity.py
- test_subscene.py
- test_image_store.py
- resolve_asset_nodes
- ImageUIMixin
- PickMixin
- test_video_pipeline.py
- OrbitCamera
- pack_sh
- draw_command
- test_splat_attr.py
- trs
- test_clipping.py
- test_image_attach.py
- OutlinePanel
- test_splat_sh_degree.py
- GL
- make_icon.py
- test_gl_context_discipline.py
- repro_shadow_sao.py
- SceneModel
- test_video_seek.py
- BinView
- test_fillers.py
- mm-math.js
- stubglb.py
- mm-pick.js
- TypeFace
- SplatBundleMixin
- PanelSlider
- Viewport
- SplatGpu
- test_ai_core.py
- test_gizmo.py
- test_splat_gpu_cache_config.py
- test_asr_backends.py
- viewport_splat_refine.py
- TransformAdapter
- test_fullscreen.py
- block_boxes
- TagChipList
- ClippingDialog
- resolve_mode
- test_splat_atlas_mode.py
- SplatGpu
- test_color_popup.py
- pack.py
- export_html.py
- HistoryMixin
- fullscreen.py
- normalize
- typeface.py
- PoseHistory
- _ema
- test_keymap_contract.py
- test_splat_integration.py
- FakeCtx
- test_pipeline.py
- look_at
- ImageCanvas
- mm-splat.js
- record_edit
- viewport_paint.py
- test_asset_path_resolution.py
- pathlib
- build.py
- test_stub_quarantine.py
- VideoImportDialog
- test_architecture.py
- fade_table
- compare_ssim.py
- stage
- math
- blur_weights
- viewport_splat_refine.py
- test_walk_mode.py
- OutlinerDock
- _FakeAtlas
- .rearrange_map
- _FakeSlotAtlas
- ColorPanel
- lod_diag.py
- BinBuilder
- SplatUploadMixin
- AssetImportDialog
- glinfo.py
- viewport_assets.py
- test_splat_lod_bundles_config.py
- AddTopicDialog
- viewport_splat_bundle.py
- audit_scenes.py
- test_corpus_schema.py
- viewport.py
- TextPopupMixin
- split_supported
- viewport_splats.py
- test_glinfo.py
- make_sog_lod_fixture.py
- ._rebuild
- test_dragon_ply_real_capture
- _OutlineTree
- _StubAttachDialog
- FakeViewport
- box_vertices
- live_words
- run
- test_splat_atlas_gpu.py
- test_subscene.py
- test_free_zoom.py
- snap
- _isolated_image_dir

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 99 edges
2. `Viewport` - 77 edges
3. `Viewer` - 46 edges
4. `GalleryWindow` - 40 edges
5. `trs()` - 39 edges
6. `AssetEntity` - 37 edges
7. `encode_scene()` - 36 edges
8. `SceneEntity` - 35 edges
9. `ActionsMixin` - 35 edges
10. `OrbitCamera` - 34 edges

## Surprising Connections (you probably didn't know these)
- `test_scene_entity_of_reuses_typed_instance()` --uses--> `AssetEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py
- `test_canvas_double_click_forwards_fullscreen()` --uses--> `ImageCanvas`  [INFERRED]
  tests/unit/test_image_attach.py → src/mindmap/app/image_canvas.py
- `test_camera_defaults_follow_spec()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_clipping.py → src/mindmap/render/camera.py
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_delete_topic_undo_restores_links_and_selection()` --uses--> `TopicEntity`  [INFERRED]
  tests/unit/test_undo_history.py → src/mindmap/entities.py

## Import Cycles
- 2-file cycle: `src/mindmap/ai/asr.py -> src/mindmap/ai/pipeline.py -> src/mindmap/ai/asr.py`

## Communities (184 total, 56 thin omitted)

### Community 0 - "main.py"
Cohesion: 0.10
Nodes (13): check(), _data_root(), _env_tune_runtime(), export_cli(), tune(), gui(), _export_quit(), main() (+5 more)

### Community 1 - "test_sog_lod_rings.py"
Cohesion: 0.09
Nodes (43): _counts(), test_a_small_q_change_keeps_last_paints_q(), test_boundary_radii_blank_levels_above_the_cap(), test_boundary_radii_grow_by_sqrt2_per_level(), test_cap_confines_the_selection_and_the_blend_partner(), test_cap_never_picks_a_level_the_block_does_not_have(), test_coarsest_level_never_blends_to_a_missing_record(), test_fit_is_the_smallest_offset_inside_the_budget() (+35 more)

### Community 2 - "test_asset_annotations.py"
Cohesion: 0.08
Nodes (17): test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_c_shortcut_edits_asset_colours(), test_entities_are_dict_compatible(), test_l_shortcut_toggles_asset_light(), test_lighted_asset_feeds_the_shared_light_pool(), test_new_asset_nodes_are_typed_entities(), test_normalize_roundtrips_annotations() (+9 more)

### Community 3 - "check_sao_mask.py"
Cohesion: 0.42
Nodes (7): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load()

### Community 4 - "entities.py"
Cohesion: 0.17
Nodes (20): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+12 more)

### Community 8 - "test_pipeline.py"
Cohesion: 0.16
Nodes (10): aabb_visible(), bounds_from_parts(), frustum_planes(), _Rec, run(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility() (+2 more)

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

### Community 13 - "test_splat_order.py"
Cohesion: 0.25
Nodes (6): _box(), test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre(), test_any_separated_pair_is_ordered_away_from_the_eye(), test_empty_input_gives_an_empty_order(), test_overlapping_boxes_are_counted_as_ambiguous(), test_two_boxes_along_x_draw_the_far_one_first()

### Community 14 - "test_undo_history.py"
Cohesion: 0.06
Nodes (14): test_asset_annotation_and_import_undo(), test_asset_transform_undo_syncs_manifest(), test_color_apply_undo_cancel_no_entry(), test_delete_topic_undo_restores_links_and_selection(), test_duplicate_topic_undo_redo(), test_empty_scope_records_nothing(), test_filler_to_topic_conversion_undoes_as_one_step(), test_gizmo_drag_gesture_is_one_undo_step() (+6 more)

### Community 15 - "pyside6_qtcore"
Cohesion: 0.05
Nodes (12): report(), step(), format_tc(), SceneOpenMixin, _action_labels(), controls_html(), install_menus(), show_controls_dialog() (+4 more)

### Community 16 - "pack_shape"
Cohesion: 0.22
Nodes (6): _sub(), pack_core(), pack_shape(), _payload(), test_lru_evicts_an_unused_record_when_the_atlas_is_full(), test_records_round_trip_through_their_slots()

### Community 17 - "GpuTimer"
Cohesion: 0.19
Nodes (7): GpuTimer, _ctx430(), _spin(), test_gpu_timer_collects_in_stream_order(), test_gpu_timer_disabled_never_raises(), test_gpu_timer_measures_gpu_elapsed_not_submission(), test_gpu_timer_ring_full_drops_samples()

### Community 18 - "OrbitCamera"
Cohesion: 0.14
Nodes (14): OrbitCamera, approx(), test_distance_clamps(), test_ground_pan_keeps_height(), test_home_pose_reproduces_start_position(), test_middle_drag_pans_up_down(), test_orbit_right_drag_convention(), test_pan_vertical_clamped() (+6 more)

### Community 19 - "test_fog_toggle.py"
Cohesion: 0.11
Nodes (8): _Prog, test_act_fog_keeps_checkable_in_sync(), test_apply_fog_uniform_fans_out_and_skips_unchanged(), test_every_fog_program_gates_the_blend(), test_view_menu_fog_toggle_contract(), _Uni, _view_actions(), vp()

### Community 20 - "Gizmo"
Cohesion: 0.10
Nodes (4): Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter()

### Community 21 - "Client"
Cohesion: 0.08
Nodes (21): base_url(), Client, _http_hint(), is_asr_model(), ModelMissing, OllamaError, pick_chat(), _rank_asr() (+13 more)

### Community 23 - "time"
Cohesion: 0.12
Nodes (8): all_assets_resolved(), build_entries(), FrameSampler, main(), now_ms(), pump_events(), purge_payloads(), run()

### Community 24 - "viewport_actions.py"
Cohesion: 0.11
Nodes (13): fillers_from_json(), fillers_to_json(), ground_plane_hit(), resolve_place(), tour_step(), test_fillers_codec_roundtrip(), test_ground_hit_basic(), test_ground_hit_rejects_upward() (+5 more)

### Community 26 - "widget.py"
Cohesion: 0.13
Nodes (9): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), test_billboard_basis_faces_camera(), test_fan_layout_matches_spec_arc(), test_pick_button_nearest() (+1 more)

### Community 28 - "distill.py"
Cohesion: 0.09
Nodes (29): build_plan(), distill(), map_windows(), _plan_from_candidates(), _plan_is_weak(), Cancelled, _candidates(), clamp_words() (+21 more)

### Community 33 - "relayout.py"
Cohesion: 0.12
Nodes (15): _asset_extent(), build_tree(), _compact(), effective_times(), footprint(), _hue(), _mean_radius(), _num() (+7 more)

### Community 37 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 38 - "encode_scene"
Cohesion: 0.11
Nodes (22): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), _num_or_none(), _ueuler(), _uv3() (+14 more)

### Community 40 - "collect.py"
Cohesion: 0.15
Nodes (6): embed_images(), norm_key(), resolve_link(), SceneLibrary, _build_meta(), export_runtime_html()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 43 - "htmlexport/__init__.py"
Cohesion: 0.12
Nodes (13): boot_fillers(), boot_links(), boot_topics(), runtime_from_document(), runtime_from_viewport(), boot_document(), export_document_html(), export_viewport_html() (+5 more)

### Community 45 - "pipeline.py"
Cohesion: 0.13
Nodes (13): _de_overlap(), _default_workdir(), PipelineCancel, PipelineError, read_transcript_cache(), _rel_video(), run(), chk() (+5 more)

### Community 46 - "test_splat_refine.py"
Cohesion: 0.08
Nodes (26): bundle(), _drive(), _open(), _ready_state(), _Rec, _synthetic(), test_a_level_switch_cross_fades_the_old_record_out(), test_a_not_yet_resident_blend_partner_only_prefetches() (+18 more)

### Community 47 - "build_text_mesh"
Cohesion: 0.18
Nodes (11): build_text_mesh(), face(), test_bevel_direction(), test_dimensions_sane(), test_empty_message_yields_none(), test_glyph_upright(), test_mesh_generation_caps_oriented(), test_mesh_orientation_outward() (+3 more)

### Community 48 - "test_splat_decode.py"
Cohesion: 0.16
Nodes (17): _ply(), _std_row(), test_missing_file_kind(), test_payload_not_ready_guard(), test_ply_decode_bakes_values(), test_ply_full_sh_band_stored(), test_ply_incremental_matches_full(), test_ply_median_pivot_and_robust_extent() (+9 more)

### Community 49 - "test_outliner.py"
Cohesion: 0.17
Nodes (14): _asset(), _key(), _qt(), _rows(), walk(), test_bare_keymap_keys_reach_the_viewport_from_the_tree(), test_ctrl_chords_fire_from_the_outliner_tree(), test_navigation_keys_stay_in_the_tree() (+6 more)

### Community 50 - "test_sog_lod.py"
Cohesion: 0.05
Nodes (29): _encode_expmap(), full(), index(), _meta(), ref(), test_bounds_contain_the_centres(), test_decode_matches_the_naive_reference(), test_expmap_v3_quaternions_round_trip() (+21 more)

### Community 51 - "ColorPopupMixin"
Cohesion: 0.19
Nodes (4): ColorPopupMixin, as_rgb01(), rgb01_to_hex(), test_saved_scene_keeps_the_applied_overrides()

### Community 52 - "test_splat_bundle.py"
Cohesion: 0.14
Nodes (21): _add(), bundle(), _drive(), test_a_failed_finer_record_is_dropped_not_quarantined(), test_bad_chunk_quarantines_the_bundle(), test_bundle_is_off_without_the_config_flag(), test_chunk_payloads_are_the_decoded_splats_minus_the_pivot(), test_chunks_are_draw_nodes_with_their_own_model_and_bounds() (+13 more)

### Community 53 - "textgeom.py"
Cohesion: 0.12
Nodes (10): _band(), _bevel_levels(), _bevel_vec(), _ensure_winding(), _Glyph, _offset_ring(), _ring_movements(), classify_rings() (+2 more)

### Community 54 - "images.py"
Cohesion: 0.10
Nodes (20): add_tag(), delete_image(), image_path(), images_dir(), import_image(), import_images(), matches_tags(), _norm_owner() (+12 more)

### Community 56 - "test_link_arrows.py"
Cohesion: 0.06
Nodes (36): _face(), _FakeMouseEvent, _lk3(), _screen_ray(), test_adapter_rot_scale_writes_dropped(), test_auto_anchor_follows_topics(), test_auto_anchor_is_curve_midpoint(), test_delete_selected_removes_link() (+28 more)

### Community 57 - "test_html_export.py"
Cohesion: 0.09
Nodes (19): export_scene_html(), _make_glb(), mini_root(), read_meta(), ref_off(), _splat_scene(), test_assets_bake_textures_and_dedupe(), test_cli_export_split() (+11 more)

### Community 58 - "tree2scene.py"
Cohesion: 0.13
Nodes (12): slugify(), build_state(), take(), _hue(), _rgb(), scene_document(), scene_filename(), _topic() (+4 more)

### Community 59 - "TopicEntity"
Cohesion: 0.16
Nodes (5): TopicEntity, test_entities_share_the_abstract_base(), test_text_offset_and_rotation_move_shared_label_for_both_kinds(), test_text_size_scales_shared_transform_for_both_kinds(), test_topic_light_position_matches_original_formula()

### Community 60 - "asr.py"
Cohesion: 0.08
Nodes (12): ASRCancel, ASRError, _cuda_ok(), describe(), FasterWhisperBackend, make_backend(), _fw(), _ollama() (+4 more)

### Community 61 - "ProgressOverlay"
Cohesion: 0.08
Nodes (3): ProgressOverlay, SceneLoadFlow, done()

### Community 62 - "build_thoughtmap.py"
Cohesion: 0.05
Nodes (30): box_scale(), Builder, make_uid(), walk(), die(), find_app_exe(), find_repo_root(), first_line() (+22 more)

### Community 64 - "test_asset_interactivity.py"
Cohesion: 0.15
Nodes (8): test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset(), test_seat_stable_across_save_load_cycles(), test_textures_present_in_payloads(), vpa()

### Community 65 - "test_subscene.py"
Cohesion: 0.13
Nodes (8): resolve_subscene_link(), sanitize_scene_name(), subscene_target(), SubSceneMixin, write_basic_subscene(), test_resolve_subscene_link(), test_sanitize_scene_name(), test_subscene_target_folder_named_after_scene()

### Community 66 - "test_image_store.py"
Cohesion: 0.13
Nodes (12): library(), _png(), _sidecar(), test_add_remove_set_tags_round_trip(), test_delete_image_removes_both_files(), test_image_path_finds_by_sidecar_and_by_glob(), test_import_images_batch_merges_shared_and_per_file_tags(), test_import_renames_source_to_uid_without_collisions() (+4 more)

### Community 67 - "resolve_asset_nodes"
Cohesion: 0.15
Nodes (5): _as_list(), _heal_and_seat(), _resolve_asset_file(), resolve_asset_nodes(), _splat_world_aabb()

### Community 69 - "PickMixin"
Cohesion: 0.10
Nodes (3): PickMixin, anchor_to_control(), LinkHelperAdapter

### Community 70 - "test_video_pipeline.py"
Cohesion: 0.08
Nodes (17): FakeClient, _mini_plan(), test_build_plan_falls_back_to_candidates_when_reduce_fails(), test_build_plan_prefers_fallback_over_weak_single_section(), test_build_state_deterministic(), test_build_state_shape_and_links(), test_map_windows_reports_zero_topic_windows_without_dropping_others(), test_pipeline_empty_transcript_raises() (+9 more)

### Community 71 - "OrbitCamera"
Cohesion: 0.14
Nodes (5): exponentialInOut(), flyTo(), OrbitCamera, tweenCamera(), TweenSystem

### Community 72 - "pack_sh"
Cohesion: 0.19
Nodes (8): bytes_per_splat(), pack_sh(), sh_stride(), test_payload_packs_with_the_gpu_packers(), test_bytes_per_splat_matches_the_three_textures(), test_sh_texels_follow_the_packer_at_the_slot(), test_lower_degree_keeps_leading_coefficients(), test_stride_per_degree()

### Community 73 - "draw_command"
Cohesion: 0.16
Nodes (12): _ph(), unpack_rows(), draw_command(), _ctx430(), _read_ic(), _setup(), test_dense_drops_overflow_rows_and_keeps_count_exact(), test_dense_gather_is_deterministic_and_stable_on_ties() (+4 more)

### Community 74 - "test_splat_attr.py"
Cohesion: 0.08
Nodes (13): attr_cpu(), _h16(), _ctx430(), _params(), _payload(), sorted_attr(), test_attr_render_matches_the_fat_vertex_program(), test_attr_texture_matches_the_numpy_oracle() (+5 more)

### Community 75 - "trs"
Cohesion: 0.17
Nodes (14): main(), main(), look_at(), perspective(), trs(), unproject(), project(), test_home_pose_looks_at_origin() (+6 more)

### Community 76 - "test_clipping.py"
Cohesion: 0.16
Nodes (9): _edit_actions(), test_camera_defaults_follow_spec(), test_dialog_reset_restores_defaults(), test_dialog_sliders_live_apply(), test_edit_menu_entry_opens_dialog(), test_near_far_guard_pulls_near_under_far(), test_pick_ray_uses_live_planes(), test_set_clipping_clamps_into_bands() (+1 more)

### Community 77 - "test_image_attach.py"
Cohesion: 0.10
Nodes (30): _gallery(), _legacy_scene(), library(), _png(), _sidecar(), test_asset_uid_survives_manifest_roundtrip(), test_attach_asset_selection_uses_stable_uid(), test_attach_images_to_topic_selection() (+22 more)

### Community 78 - "OutlinePanel"
Cohesion: 0.19
Nodes (6): OutlinePanel, test_activating_a_row_flies_the_camera(), test_clicking_a_row_selects_through_the_viewport(), test_renames_propagate_on_the_next_poll(), test_skyline_cubes_populate_lazily(), test_viewport_selection_highlights_the_row()

### Community 79 - "test_splat_sh_degree.py"
Cohesion: 0.18
Nodes (13): _payload(), _render(), test_degree_zero_and_no_sh_pack_zeros(), test_env_var_selects_the_file(), test_file_value_is_read(), test_full_degree_packs_the_historic_layout(), test_gpu_records_shrink_with_degree(), test_invalid_degree_is_rejected() (+5 more)

### Community 81 - "make_icon.py"
Cohesion: 0.33
Nodes (5): build(), _glow(), main(), _node(), _rounded_tile()

### Community 82 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 83 - "repro_shadow_sao.py"
Cohesion: 0.23
Nodes (10): report(), shot(), step_boot_off(), step_boot_on(), step_color(), step_load(), step_loaded_off(), step_loaded_on_again() (+2 more)

### Community 84 - "SceneModel"
Cohesion: 0.20
Nodes (3): bakeCluster(), PayloadGL, SceneModel

### Community 85 - "test_video_seek.py"
Cohesion: 0.05
Nodes (30): _all_nodes(), attach_timestamps(), _is_num(), match_time(), parse_tc(), _stamp(), tokenize(), build_cmd() (+22 more)

### Community 86 - "BinView"
Cohesion: 0.24
Nodes (4): b64ToBytes(), BinView, gunzip(), loadPayload()

### Community 87 - "test_fillers.py"
Cohesion: 0.12
Nodes (10): _select_filler(), test_boot_fillers_structure(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_duplicate_on_topic_is_noop(), test_duplicate_topic_adds_copy(), test_slabs_hit_and_miss() (+2 more)

### Community 88 - "mm-math.js"
Cohesion: 0.36
Nodes (6): invert(), lookAt(), m4(), mul(), perspective(), trs()

### Community 89 - "stubglb.py"
Cohesion: 0.22
Nodes (6): ensure_plan_assets(), _stub_mesh(), StubError, write_stub(), test_stub_never_clobbers_existing_glb(), test_stub_writes_glb_and_sidecar()

### Community 90 - "mm-pick.js"
Cohesion: 0.48
Nodes (6): pick(), ray(), raySphere(), selCenter(), selTopCenter(), slab()

### Community 91 - "TypeFace"
Cohesion: 0.23
Nodes (5): _glyph_regions(), TypeFace, test_advance_and_space(), test_glyph_contours_and_winding(), test_no_duplicate_ring_vertices()

### Community 93 - "PanelSlider"
Cohesion: 0.13
Nodes (6): PanelSlider, _FakePanel, _run(), test_every_queued_panel_gets_its_own_target(), test_parked_panel_hides_and_reopening_shows(), test_slide_never_overshoots()

### Community 94 - "Viewport"
Cohesion: 0.09
Nodes (13): Viewport, test_boot_scene_default_unchanged(), test_boot_scene_skipped(), test_flow_end_to_end(), test_flow_missing_file(), test_iter_load_state_matches_load_state(), test_iter_load_state_stage_sequence(), test_load_boot_scene_fallback() (+5 more)

### Community 97 - "test_ai_core.py"
Cohesion: 0.09
Nodes (20): AudioError, extract_wav(), find_ffmpeg(), plan_chunks(), slice_wav(), wav_duration(), _wav_is_target(), transcribe() (+12 more)

### Community 98 - "test_gizmo.py"
Cohesion: 0.20
Nodes (14): make_gizmo(), ray_between(), test_axis_drag_bounded_for_far_cursor(), test_bump_size_scales_and_clamps(), test_default_size_is_smallest(), test_drag_has_no_snap_in_on_first_move(), test_local_space_basis_rotates_with_object(), test_pick_x_axis() (+6 more)

### Community 99 - "test_splat_gpu_cache_config.py"
Cohesion: 0.31
Nodes (6): test_file_value_is_read(), test_invalid_budget_is_rejected(), test_invalid_lod_budget_is_rejected(), test_lod_budget_default_and_file_value(), test_partial_file_keeps_default(), _write()

### Community 100 - "test_asr_backends.py"
Cohesion: 0.07
Nodes (12): _FakeASR, _FakeChat, _FakeModel, _FakeSeg, _Resp, test_faster_whisper_transcribe_all(), test_make_backend_ollama_uses_client(), test_openai_backend_http_error_maps_to_hint() (+4 more)

### Community 101 - "viewport_splat_refine.py"
Cohesion: 0.13
Nodes (4): block_priority(), SplatRefineMixin, view_forward(), test_block_priority_favors_centre_over_edge_and_behind()

### Community 106 - "test_fullscreen.py"
Cohesion: 0.18
Nodes (10): test_backend_resolution(), test_escape_key_exits_fullscreen(), test_exit_fullscreen_noop_when_windowed(), test_fullscreen_hides_chrome_and_restores(), test_fullscreen_is_borderless_not_native_state(), test_fullscreen_native_env_fallback(), test_inset_env_can_be_disabled(), test_outliner_reappears_only_if_it_was_open() (+2 more)

### Community 107 - "block_boxes"
Cohesion: 0.13
Nodes (7): DiagMixin, block_boxes(), block_distances(), _surface(), test_rest_pose_matches_world_aabb_distance(), test_tilted_pose_matches_true_rotated_box(), test_block_boxes_are_the_coarse_robust_boxes()

### Community 111 - "test_splat_atlas_mode.py"
Cohesion: 0.29
Nodes (7): _make_vp(), _mirror_nodes(), test_chunk_ready_and_settled_use_atlas_in_draw_mode(), test_chunk_ready_routes_per_record_when_off(), test_config_validator_rejects_unknown_atlas(), test_mirror_check_mode_never_throttles(), test_mirror_serves_primaries_and_refuses_secondaries_when_tight()

### Community 112 - "SplatGpu"
Cohesion: 0.13
Nodes (13): resort_needed(), sort_depths(), sort_order(), test_two_captures_draw_with_shared_and_distinct_payloads(), test_behind_camera_clamped_not_dropped(), test_depths_increase_away_from_camera(), test_empty_and_single(), test_model_translate_shifts_depth() (+5 more)

### Community 113 - "test_color_popup.py"
Cohesion: 0.13
Nodes (16): component_colors(), set_component_color(), _PaintStub, _Prog, test_box_row_keeps_the_base_colour_in_sync(), test_color_apply_defers_gl_work_to_paint(), test_color_panel_rows_are_independent(), test_each_component_colours_independently() (+8 more)

### Community 114 - "pack.py"
Cohesion: 0.29
Nodes (6): _b64_stream_write(), _gzip_bytes(), _html_head(), _html_tail(), _read_static(), write_html()

### Community 117 - "fullscreen.py"
Cohesion: 0.20
Nodes (6): _env(), _fs_inset(), _MONITORINFO, _POINT, _RECT, _WINDOWPLACEMENT

### Community 118 - "normalize"
Cohesion: 0.16
Nodes (11): _annotation(), derive_uid(), entry_kind(), normalize(), _xyz(), test_normalize_scale_forms(), test_derive_uid_is_stable_and_distinct(), test_normalize_carries_asset_uid() (+3 more)

### Community 119 - "typeface.py"
Cohesion: 0.24
Nodes (4): _clean_ring(), _flatten_cubic(), _flatten_quad(), _split_subpaths()

### Community 120 - "PoseHistory"
Cohesion: 0.24
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 122 - "test_keymap_contract.py"
Cohesion: 0.09
Nodes (13): Binding, Keymap, test_attach_images_key_bound(), test_enter_without_ctrl_ignored(), test_fullscreen_keys_bound(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist() (+5 more)

### Community 123 - "test_splat_integration.py"
Cohesion: 0.10
Nodes (16): splat_fit_scale(), _pump_ready(), _StubBundle, test_add_splat_paths_routes_and_pumps(), test_authored_splat_scale_respected(), test_detail_switch_drops_sort_snapshots(), test_duplicate_splat_requeues_or_marks_ready(), test_manifest_roundtrip_preserves_kind() (+8 more)

### Community 124 - "FakeCtx"
Cohesion: 0.22
Nodes (5): FakeCtx, FakeTex, _payload(), test_age_out_frees_anything_unplaced_stalls_ago(), test_all_ready_and_range_ready_semantics()

### Community 125 - "test_pipeline.py"
Cohesion: 0.19
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 126 - "look_at"
Cohesion: 0.07
Nodes (11): GpuDenseSorter, _barrier(), GpuSplatSorter, _probe_barrier(), _ctx430(), _depths(), test_gpu_sort_is_deterministic_and_index_ordered_within_bucket(), test_gpu_sort_is_exact_depth_order() (+3 more)

### Community 128 - "mm-splat.js"
Cohesion: 0.24
Nodes (3): bucketOrder(), resortNeeded(), SplatPayload

### Community 129 - "record_edit"
Cohesion: 0.14
Nodes (3): _dig(), _fp(), record_edit()

### Community 130 - "viewport_paint.py"
Cohesion: 0.20
Nodes (8): _link_payloads(), arrow(), box_edges(), catmull(), cube_geometry(), link_anchor(), link_control(), test_helper_is_control_and_anchor_snaps_to_curve()

### Community 131 - "test_asset_path_resolution.py"
Cohesion: 0.25
Nodes (5): _entry(), test_absolute_asset_still_loads(), test_missing_relative_asset_still_fails(), test_relative_asset_resolves_via_scene_dir(), vp()

### Community 132 - "pathlib"
Cohesion: 0.05
Nodes (11): lod_converged(), main(), measure(), pct(), splats_settled(), prompt_text(), lod_level_stats(), ply_stats() (+3 more)

### Community 133 - "build.py"
Cohesion: 0.15
Nodes (10): box_model(), entity_text(), TextBaker, _asset_payloads(), build_scene(), _f3(), _fillers_payload(), _light_payload() (+2 more)

### Community 134 - "test_stub_quarantine.py"
Cohesion: 0.33
Nodes (6): _entry(), test_pump_quarantines_stub_as_failed(), test_real_model_replacing_the_stub_loads(), test_scene_relative_stub_also_quarantined(), vp(), _write_stub()

### Community 135 - "VideoImportDialog"
Cohesion: 0.06
Nodes (8): analysis_dir(), VideoImportDialog, VideoImportMixin, _VideoWorker, test_dialog_values(), test_is_video_and_analysis_dir(), test_worker_run_emits_done_and_error(), win()

### Community 136 - "test_architecture.py"
Cohesion: 0.43
Nodes (3): _project_files(), test_every_module_under_500_lines(), test_no_private_cross_module_imports_in_package()

### Community 137 - "fade_table"
Cohesion: 0.25
Nodes (4): fade_table(), _FA, test_fade_table_empty_when_nothing_fades(), test_fade_table_rows_sorted_deduped_and_sparse()

### Community 138 - "compare_ssim.py"
Cohesion: 0.36
Nodes (4): _gray(), main(), ssim(), main()

### Community 140 - "math"
Cohesion: 0.15
Nodes (5): test_controls_physics_and_clamps(), test_link_values(), test_radial_widget_values(), test_topic_geometry_values(), test_world_fix_center_and_quat_stay_consistent()

### Community 141 - "blur_weights"
Cohesion: 0.20
Nodes (5): style_dict(), blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 142 - "viewport_splat_refine.py"
Cohesion: 0.11
Nodes (13): block_cull_boxes(), bundle(), _drive(), _open(), test_a_block_whose_reach_grazes_the_frustum_edge_stays_visible(), test_block_cull_boxes_wrap_the_robust_boxes(), test_draw_nodes_are_boxed_by_the_padded_cull_box(), test_refine_visibility_follows_the_padded_box() (+5 more)

### Community 143 - "test_walk_mode.py"
Cohesion: 0.20
Nodes (15): _key(), test_edit_keys_fire_while_walking(), test_enter_keeps_pose_and_pivots_ahead(), test_escape_and_capture_scope(), test_exit_leaves_camera_untouched(), test_external_camera_change_disarms(), test_look_eases_toward_mouse_target(), test_q_rises_e_lowers() (+7 more)

### Community 144 - "OutlinerDock"
Cohesion: 0.12
Nodes (3): OutlinerDock, settle(), y()

### Community 146 - ".rearrange_map"
Cohesion: 0.29
Nodes (3): default_label_width(), face_label_width(), measure()

### Community 149 - "lod_diag.py"
Cohesion: 0.12
Nodes (13): RefineStatus, main(), _qapp(), run(), fail(), tick(), on_done(), _settled() (+5 more)

### Community 154 - "glinfo.py"
Cohesion: 0.20
Nodes (6): clamp_cache_bytes(), _clear_errors(), free_bytes(), _probe(), vram_kib(), vram_slots()

### Community 155 - "viewport_assets.py"
Cohesion: 0.14
Nodes (12): AssetError, file_sha1(), _has_draco(), load_payload(), test_add_asset_paths_preserves_moved_asset(), test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload() (+4 more)

### Community 156 - "test_splat_lod_bundles_config.py"
Cohesion: 0.27
Nodes (4): test_cpu_cache_default_and_range(), test_file_value_turns_it_on(), test_non_boolean_is_rejected(), _write()

### Community 158 - "viewport_splat_bundle.py"
Cohesion: 0.12
Nodes (3): _Bundle, _cull_pad(), _median_splat_radius()

### Community 160 - "test_corpus_schema.py"
Cohesion: 0.38
Nodes (7): corpus_files(), _load(), rotation_is_euler_underscored(), test_corpus_present(), test_filler_contract_fields(), test_top_level_contract_fields(), test_topic_contract_fields()

### Community 161 - "viewport.py"
Cohesion: 0.05
Nodes (10): main(), synth_payload(), PostFxMixin, RelayoutMixin, RelayoutUIMixin, CameraSpec, ControlsSpec, TopicSpec (+2 more)

### Community 165 - "viewport_splats.py"
Cohesion: 0.06
Nodes (16): atlas_mode(), _ema(), _slim_key(), splat_cull_params(), AtlasDraw, _depth_mask(), _set(), tile_width() (+8 more)

### Community 167 - "make_sog_lod_fixture.py"
Cohesion: 0.33
Nodes (6): load(), main(), crop(), node(), naive_decode(), save_lossless()

### Community 168 - "._rebuild"
Cohesion: 0.29
Nodes (3): display_name(), one_line(), add_topic()

### Community 173 - "box_vertices"
Cohesion: 0.11
Nodes (6): box_vertices(), LodRingsMixin, sphere_vertices(), test_box_distance_is_zero_inside_and_to_the_nearest_face_or_corner(), test_each_box_is_twelve_edges_on_its_own_extent(), test_sphere_vertices_lie_on_radius_about_centre()

### Community 174 - "live_words"
Cohesion: 0.18
Nodes (8): live_diff(), live_words(), test_live_words_set_exactly_the_ranges_bits(), _clip(), _oracle(), test_live_diff_spans_and_identity(), test_live_words_matches_the_bit_array_oracle(), test_live_words_random_ranges_match_oracle()

### Community 179 - "run"
Cohesion: 0.48
Nodes (7): main(), run(), finish(), grab_done(), sample(), set_mark(), tick()

### Community 180 - "test_splat_atlas_gpu.py"
Cohesion: 0.11
Nodes (9): texel_runs(), _covered(), FakeCtx, FakeFbo, FakeTex, _naive(), test_capacity_and_attr_rows_clamp_to_free_vram(), test_texel_runs_cover_exactly_the_naive_texels() (+1 more)

### Community 181 - "test_subscene.py"
Cohesion: 0.12
Nodes (12): basic_subscene_state(), _FakeViewport, _FakeWindow, test_asset_manifest_carries_subscene(), test_asset_selection_stores_link_on_node(), test_basic_subscene_state_is_minimal_and_loadable(), test_create_cancels_on_empty_name(), test_create_prompts_to_save_unnamed_scene_first() (+4 more)

### Community 184 - "test_free_zoom.py"
Cohesion: 0.47
Nodes (3): test_act_free_zoom_keeps_checkable_in_sync(), test_view_menu_free_zoom_contract(), _view_actions()

### Community 186 - "snap"
Cohesion: 1.00
Nodes (3): snap(), attempt(), done()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 1415 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MainWindow` connect `MainWindow` to `main.py`, `test_asset_annotations.py`, `pathlib`, `VideoImportDialog`, `SceneNavHistory`, `test_undo_history.py`, `pyside6_qtcore`, `test_walk_mode.py`, `test_fog_toggle.py`, `ColorPanel`, `lod_diag.py`, `time`, `AssetImportDialog`, `AddTopicDialog`, `fullscreen.py`, `viewport.py`, `TextPopupMixin`, `split_supported`, `test_outliner.py`, `ColorPopupMixin`, `run`, `._slide`, `test_free_zoom.py`, `test_link_arrows.py`, `._open_edit`, `._rebase_edit`, `test_subscene.py`, `ImageUIMixin`, `test_clipping.py`, `test_image_attach.py`, `PanelSlider`, `Viewport`, `test_fullscreen.py`, `ClippingDialog`, `test_color_popup.py`, `export_html.py`, `test_keymap_contract.py`, `test_splat_integration.py`?**
  _High betweenness centrality (0.094) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `MainWindow` (e.g. with `run()` and `main()`) actually correct?**
  _`MainWindow` has 42 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `main.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10344827586206896 - nodes in this community are weakly interconnected._
- **Why does `Viewport` connect `Viewport` to `test_asset_annotations.py`, `test_asset_path_resolution.py`, `MainWindow`, `ActionsMixin`, `SplatMixin`, `test_pipeline.py`, `test_stub_quarantine.py`, `test_selection_outline.py`, `blur_weights`, `viewport_splat_refine.py`, `pyside6_qtcore`, `test_undo_history.py`, `test_fog_toggle.py`, `Gizmo`, `ColorPanel`, `.mouseMoveEvent`, `SplatUploadMixin`, `viewport_assets.py`, `viewport.py`, `mb`, `WalkController`, `AssetMixin`, `box_vertices`, `test_splat_refine.py`, `test_splat_bundle.py`, `test_link_arrows.py`, `build_thoughtmap.py`, `OutlineMixin`, `test_asset_interactivity.py`, `PickMixin`, `test_image_attach.py`, `test_video_seek.py`, `test_fillers.py`, `SplatBundleMixin`, `viewport_splat_refine.py`, `block_boxes`, `HistoryMixin`, `_ema`, `test_splat_integration.py`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 46 inferred relationships involving `Viewport` (e.g. with `MainWindow` and `run()`) actually correct?**
  _`Viewport` has 46 INFERRED edges - model-reasoned connections that need verification._
- **Should `test_sog_lod_rings.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08748114630467571 - nodes in this community are weakly interconnected._
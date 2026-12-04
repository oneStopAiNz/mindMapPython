# Graph Report - mindMapPython  (2026-12-05)

## Corpus Check
- 73 files · ~161,753 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .glb 4, (none) 2)

## Summary
- 1012 nodes · 2121 edges · 42 communities (27 shown, 15 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 205 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f1a7d373`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PaintMixin
- textgeom.py
- TextPopupMixin
- test_color_popup.py
- scene_json.py
- MainWindow
- ActionsMixin
- window.py
- test_fillers.py
- viewport_paint.py
- Keymap
- AssetMixin
- write_text_offset
- Tween
- entities.py
- viewport.py
- viewport_assets.py
- app_state_at_capture
- Viewport
- test_sceneops_sao.py
- test_gl_context_discipline.py
- SceneEntity
- math
- test_asset_annotations.py
- sceneops.py
- PoseHistory
- .text_transform
- TransformAdapter
- mindmapapp
- viewport_postfx.py
- test_pipeline.py
- text_popup.py
- viewport.py
- TextPanel
- test_glb_corpus.py
- test_sceneops_sao.py
- trs

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 53 edges
2. `SceneEntity` - 35 edges
3. `AssetEntity` - 33 edges
4. `Viewport` - 33 edges
5. `ActionsMixin` - 30 edges
6. `OrbitCamera` - 25 edges
7. `PaintMixin` - 23 edges
8. `TopicEntity` - 23 edges
9. `Gizmo` - 22 edges
10. `build_text_mesh()` - 22 edges

## Surprising Connections (you probably didn't know these)
- `test_point_light_uniform_uses_the_light_row()` --uses--> `PaintMixin`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/viewport_paint.py
- `main()` --uses--> `OrbitCamera`  [INFERRED]
  scripts/diag_standalone.py → src/mindmap/render/camera.py
- `home_mvp()` --calls--> `OrbitCamera`  [INFERRED]
  tests/assets/test_pipeline.py → src/mindmap/render/camera.py
- `project()` --uses--> `OrbitCamera`  [INFERRED]
  tests/unit/test_matrix.py → src/mindmap/render/camera.py
- `test_entities_share_the_abstract_base()` --uses--> `SceneEntity`  [INFERRED]
  tests/assets/test_asset_annotations.py → src/mindmap/entities.py

## Import Cycles
- None detected.

## Communities (42 total, 15 thin omitted)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 3 - "test_color_popup.py"
Cohesion: 0.06
Nodes (24): ColorPanel, PanelSlider, as_rgb01(), component_colors(), set_component_color(), _FakePanel, _PaintStub, _Prog (+16 more)

### Community 4 - "scene_json.py"
Cohesion: 0.10
Nodes (27): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), rgb01_to_hex(), _ueuler() (+19 more)

### Community 5 - "MainWindow"
Cohesion: 0.06
Nodes (4): AddTopicDialog, AssetImportDialog, QHBoxLayout_row(), MainWindow

### Community 7 - "window.py"
Cohesion: 0.06
Nodes (26): measure(), s_boot(), s_color(), s_done(), s_off(), s_on(), s_save_load(), _gray() (+18 more)

### Community 8 - "test_fillers.py"
Cohesion: 0.18
Nodes (6): _select_filler(), test_delete_filler_removes_cube(), test_delete_topic_removes_it_and_prunes_links(), test_duplicate_filler_adds_copy(), test_slabs_hit_and_miss(), test_slabs_parallel_outside()

### Community 9 - "viewport_paint.py"
Cohesion: 0.31
Nodes (3): look_at(), perspective(), test_pick_select_and_move_asset()

### Community 10 - "Keymap"
Cohesion: 0.12
Nodes (7): Binding, Keymap, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open()

### Community 13 - "Tween"
Cohesion: 0.18
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 14 - "entities.py"
Cohesion: 0.24
Nodes (14): _clamp_axis(), clamp_offset_abs(), clamp_offset_delta(), clamp_rot_abs(), clamp_rot_delta(), clamp_size_abs(), clamp_size_delta(), compose_text_offset() (+6 more)

### Community 15 - "viewport.py"
Cohesion: 0.10
Nodes (7): main(), boot_links(), CameraSpec, ControlsSpec, TopicSpec, TweenSpec, WorldSpec

### Community 16 - "viewport_assets.py"
Cohesion: 0.24
Nodes (8): aabb_visible(), bounds_from_parts(), frustum_planes(), home_mvp(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "Viewport"
Cohesion: 0.06
Nodes (19): boot_topics(), Viewport, OrbitCamera, Gizmo, ray_segment_dist(), test_text_entities_include_ready_labelled_asset(), vp(), test_gizmo_center_on_adapter() (+11 more)

### Community 19 - "test_sceneops_sao.py"
Cohesion: 0.22
Nodes (4): blur_offsets(), blur_weights(), test_blur_kernel_matches_three_gaussian(), test_blur_offsets_directional()

### Community 21 - "test_gl_context_discipline.py"
Cohesion: 0.14
Nodes (11): _Rec, call(), _Stub, test_dynamic_rebuild_defers_when_context_not_current(), test_dynamic_rebuild_never_creates_empty_buffers(), buffer(), simple_vertex_array(), test_dynamic_rebuild_runs_in_a_current_context() (+3 more)

### Community 23 - "math"
Cohesion: 0.07
Nodes (24): rotmat(), billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), make_gizmo(), ray_between() (+16 more)

### Community 24 - "test_asset_annotations.py"
Cohesion: 0.05
Nodes (27): AssetEntity, TopicEntity, test_annotate_asset_updates_node_and_manifest(), test_asset_annotations_survive_save_load(), test_asset_box_colour_tints_parts_by_brightness(), test_asset_entity_handles_numpy_bbox_fields(), test_asset_light_defaults_off_and_text_key(), test_c_shortcut_edits_asset_colours() (+19 more)

### Community 25 - "sceneops.py"
Cohesion: 0.14
Nodes (7): boot_fillers(), fillers_from_json(), fillers_to_json(), resolve_place(), test_boot_fillers_structure(), test_fillers_codec_roundtrip(), test_resolve_place_zero_swap_quirk()

### Community 26 - "PoseHistory"
Cohesion: 0.22
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 28 - "TransformAdapter"
Cohesion: 0.06
Nodes (15): PickMixin, AssetError, file_sha1(), _has_draco(), load_payload(), TransformAdapter, test_adapter_roundtrip(), test_asset_delete_and_duplicate() (+7 more)

### Community 36 - "test_pipeline.py"
Cohesion: 0.05
Nodes (22): check(), _data_root(), gui(), snap(), main(), GpuCache, _annotation(), default_layout() (+14 more)

### Community 37 - "text_popup.py"
Cohesion: 0.18
Nodes (3): read_text_size(), write_text_rotation(), write_text_size()

### Community 38 - "viewport.py"
Cohesion: 0.22
Nodes (4): arrow(), box_edges(), catmull(), cube_geometry()

### Community 42 - "test_glb_corpus.py"
Cohesion: 0.29
Nodes (5): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget()

### Community 46 - "test_sceneops_sao.py"
Cohesion: 0.21
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 47 - "trs"
Cohesion: 0.36
Nodes (6): trs(), project(), test_home_pose_looks_at_origin(), test_mb_uploads_column_major_and_depth_in_range(), test_trs_translation_unscaled_in_column3(), test_web_screen_layout()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 360 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `PaintMixin`, `viewport_postfx.py`, `test_pipeline.py`, `MainWindow`, `ActionsMixin`, `window.py`, `AssetMixin`, `viewport.py`, `test_sceneops_sao.py`, `test_asset_annotations.py`, `TransformAdapter`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `MainWindow` (e.g. with `test_c_shortcut_edits_asset_colours()` and `test_l_shortcut_toggles_asset_light()`) actually correct?**
  _`MainWindow` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `PaintMixin` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `TextPopupMixin`, `test_color_popup.py`, `test_pipeline.py`, `scene_json.py`, `window.py`, `Keymap`, `test_asset_annotations.py`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 12 inferred relationships involving `AssetEntity` (e.g. with `AssetMixin` and `test_asset_box_colour_tints_parts_by_brightness()`) actually correct?**
  _`AssetEntity` has 12 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
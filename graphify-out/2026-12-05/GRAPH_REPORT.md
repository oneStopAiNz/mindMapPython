# Graph Report - mindMapPython  (2026-12-05)

## Corpus Check
- 67 files · ~152,485 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: .glb 4, (none) 2)

## Summary
- 758 nodes · 1602 edges · 36 communities (24 shown, 12 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 155 edges (avg confidence: 0.89)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `96134b63`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- numpy
- textgeom.py
- Viewport
- math
- json
- MainWindow
- ActionsMixin
- window.py
- test_color_popup.py
- TransformAdapter
- Keymap
- main.py
- pytest
- Tween
- test_pipeline.py
- load_payload
- GpuCache
- app_state_at_capture
- OrbitCamera
- test_sceneops_sao.py
- AssetMixin
- TextPanel
- viewport_actions.py
- pathlib
- ColorPanel
- sceneops.py
- PoseHistory
- AddTopicDialog
- manifest.py
- mindmapapp
- test_pipeline.py

## God Nodes (most connected - your core abstractions)
1. `MainWindow` - 48 edges
2. `Viewport` - 35 edges
3. `ActionsMixin` - 31 edges
4. `OrbitCamera` - 26 edges
5. `Gizmo` - 23 edges
6. `build_text_mesh()` - 22 edges
7. `PaintMixin` - 17 edges
8. `AssetMixin` - 17 edges
9. `mb()` - 17 edges
10. `TransformAdapter` - 16 edges

## Surprising Connections (you probably didn't know these)
- `test_color_panel_rows_are_independent()` --uses--> `ColorPanel`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/dialogs.py
- `test_point_light_uniform_uses_the_light_row()` --uses--> `PaintMixin`  [INFERRED]
  tests/unit/test_color_popup.py → src/mindmap/app/viewport_paint.py
- `test_quarantine_paths()` --uses--> `AssetError`  [INFERRED]
  tests/assets/test_pipeline.py → src/mindmap/assets/glb.py
- `main()` --uses--> `OrbitCamera`  [INFERRED]
  scripts/diag_standalone.py → src/mindmap/render/camera.py
- `home_mvp()` --uses--> `OrbitCamera`  [INFERRED]
  tests/assets/test_pipeline.py → src/mindmap/render/camera.py

## Import Cycles
- None detected.

## Communities (36 total, 12 thin omitted)

### Community 0 - "numpy"
Cohesion: 0.06
Nodes (22): main(), PaintMixin, PostFxMixin, look_at(), mb(), perspective(), trs(), arrow() (+14 more)

### Community 1 - "textgeom.py"
Cohesion: 0.06
Nodes (30): _band(), _bevel_levels(), _bevel_vec(), build_text_mesh(), _ensure_winding(), _Glyph, _glyph_regions(), _offset_ring() (+22 more)

### Community 2 - "Viewport"
Cohesion: 0.06
Nodes (19): Viewport, blur_offsets(), blur_weights(), test_asset_delete_and_duplicate(), test_empty_fillers_regenerate(), test_intentional_y_not_mistaken_for_legacy(), test_legacy_baked_lift_is_healed_on_load(), test_pick_select_and_move_asset() (+11 more)

### Community 3 - "math"
Cohesion: 0.08
Nodes (23): billboard_basis(), fan_positions(), pick_button(), splash_mesh(), world_button_pos(), make_gizmo(), ray_between(), test_bump_size_scales_and_clamps() (+15 more)

### Community 4 - "json"
Cohesion: 0.14
Nodes (19): decode_scene(), dump_scene(), encode_scene(), _euler(), hex_to_rgb01(), link_helper(), rgb01_to_hex(), _ueuler() (+11 more)

### Community 7 - "window.py"
Cohesion: 0.13
Nodes (5): report(), step(), _action_labels(), controls_html(), show_controls_dialog()

### Community 8 - "test_color_popup.py"
Cohesion: 0.07
Nodes (21): PanelSlider, component_colors(), set_component_color(), _FakePanel, _PaintStub, _Prog, _run(), test_box_row_keeps_the_base_colour_in_sync() (+13 more)

### Community 9 - "TransformAdapter"
Cohesion: 0.13
Nodes (3): PickMixin, TransformAdapter, test_adapter_roundtrip()

### Community 10 - "Keymap"
Cohesion: 0.13
Nodes (7): Binding, Keymap, test_enter_without_ctrl_ignored(), test_gizmo_guard(), test_gizmo_size_keys_dispatch(), test_gizmo_size_shortcuts_exist(), test_global_keys_suppressed_while_popup_open()

### Community 11 - "main.py"
Cohesion: 0.17
Nodes (7): check(), _data_root(), gui(), snap(), main(), default_layout(), test_default_layout_deterministic_grid()

### Community 12 - "pytest"
Cohesion: 0.16
Nodes (12): glb_files(), test_assets_present(), test_glb_loads_in_trimesh(), test_glb_parses(), test_scene_budget(), corpus_files(), _load(), rotation_is_euler_underscored() (+4 more)

### Community 13 - "Tween"
Cohesion: 0.17
Nodes (9): exponential_in_out(), Tween, TweenSystem, test_easing_endpoints(), test_easing_is_exponential_shape(), test_easing_monotonic_and_symmetric(), test_keyless_tweens_coexist(), test_tween_reaches_exact_end_and_fires_done() (+1 more)

### Community 14 - "test_pipeline.py"
Cohesion: 0.19
Nodes (7): aabb_visible(), bounds_from_parts(), frustum_planes(), test_bounds_from_parts(), test_culler_basic_visibility(), test_culler_perf_20k_boxes(), test_culler_straddling_counts_visible()

### Community 15 - "load_payload"
Cohesion: 0.26
Nodes (4): AssetError, file_sha1(), _has_draco(), load_payload()

### Community 16 - "GpuCache"
Cohesion: 0.23
Nodes (5): GpuCache, FakeGpu, test_cache_dedup_and_accounting(), test_cache_evicts_stale_lru_respects_cooldown(), test_cache_reupload_after_eviction()

### Community 17 - "app_state_at_capture"
Cohesion: 0.14
Nodes (13): app_state_at_capture, device_pixel_ratio, filler_layout, home_pose, note, renderer, viewport_css, captures (+5 more)

### Community 18 - "OrbitCamera"
Cohesion: 0.07
Nodes (15): OrbitCamera, Gizmo, ray_segment_dist(), rotmat(), test_gizmo_center_on_adapter(), approx(), test_distance_clamps(), test_ground_pan_keeps_height() (+7 more)

### Community 19 - "test_sceneops_sao.py"
Cohesion: 0.21
Nodes (8): ground_plane_hit(), tour_step(), test_ground_hit_basic(), test_ground_hit_rejects_upward(), test_tour_double_advance_up_after_down(), test_tour_down_after_up_extra_decrement(), test_tour_down_from_zero_wraps_to_last(), test_tour_no_links()

### Community 22 - "viewport_actions.py"
Cohesion: 0.24
Nodes (4): boot_fillers(), boot_links(), boot_topics(), test_boot_fillers_structure()

### Community 23 - "pathlib"
Cohesion: 0.18
Nodes (3): _gray(), main(), ssim()

### Community 25 - "sceneops.py"
Cohesion: 0.20
Nodes (5): fillers_from_json(), fillers_to_json(), resolve_place(), test_fillers_codec_roundtrip(), test_resolve_place_zero_swap_quirk()

### Community 26 - "PoseHistory"
Cohesion: 0.31
Nodes (4): PoseHistory, test_pose_guards_empty(), test_pose_prev_wraps_negative(), test_pose_push_and_wrap()

### Community 28 - "manifest.py"
Cohesion: 0.28
Nodes (4): normalize(), scan(), _xyz(), test_normalize_scale_forms()

### Community 35 - "test_pipeline.py"
Cohesion: 0.33
Nodes (5): test_add_asset_paths_row_and_pristine_manifest(), test_asset_report_headless(), test_load_payload(), test_quarantine_paths(), test_set_assets_and_pump_headless()

## Knowledge Gaps
- **1 isolated node(s):** `mindmapapp`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 275 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Viewport` connect `Viewport` to `numpy`, `textgeom.py`, `test_pipeline.py`, `ActionsMixin`, `window.py`, `TransformAdapter`, `Tween`, `GpuCache`, `OrbitCamera`, `AssetMixin`, `TextPanel`, `viewport_actions.py`, `PoseHistory`?**
  _High betweenness centrality (0.136) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `MainWindow` (e.g. with `AddTopicDialog` and `ColorPanel`) actually correct?**
  _`MainWindow` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `mindmapapp` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `numpy` be split into smaller, more focused modules?**
  _Cohesion score 0.05516431924882629 - nodes in this community are weakly interconnected._
- **Why does `MainWindow` connect `MainWindow` to `json`, `window.py`, `test_color_popup.py`, `Keymap`, `main.py`, `TextPanel`, `ColorPanel`, `AddTopicDialog`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `Viewport` (e.g. with `GpuCache` and `OrbitCamera`) actually correct?**
  _`Viewport` has 17 INFERRED edges - model-reasoned connections that need verification._
- **Should `textgeom.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05764145954521417 - nodes in this community are weakly interconnected._
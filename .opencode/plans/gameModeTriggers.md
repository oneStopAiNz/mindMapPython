# Game-mode triggers — plan & delivery contract

Session start: 2026-12-23. This file is the delivery contract: every item below
is checked off (`[x]`) only when its code, tests and docs are green. Deviations
are recorded in the **Change log** at the bottom, never by silently editing the
items.

## User decisions (locked 2026-12-23)
- F8 always opens the Load Snapshot file dialog (same flow as the File menu).
- The post-overlay trigger event fires **only on natural end of playback** —
  Esc/click aborts emit nothing.
- Scope this session: Phase 1 (F8 + fullscreen-keep) **+** Phase 2 (trigger
  engine, zones) **+** Phase 3 (ambient/SFX). Authoring UI & game mode stay a
  later milestone (Phase 4, out of scope here).

## Phase 1 — F8 shortcut + stay fullscreen
- [x] P1.1 `keymap.py`: `Binding("F8", "load_snapshot")` — popup-suppressed
      like F9 (NOT in `NEVER_SUPPRESSED`); note in the row.
- [x] P1.2 `window.py` `_wire_keymap`: `"load_snapshot": lambda:
      self.act_load_snapshot()` (+ `Qt.Key_F8` mapping in `keyPressEvent`).
- [x] P1.3 `snapshot.py` `_snap_replay_closed()`: no longer leaves the replay
      fullscreen; F12/Esc exit manually. F9 capture restore untouched.
      `OverlayState.natural_end` + `on_overlay_closed(reason)` +
      `vp.on_overlay_event(name, payload)` landed with it.
      Updated `snapshot.py` / `video_overlay.py` docstrings.
- [x] P1.4 tests: `test_keymap_contract.py` — `EXPECTED_ACTIONS` +
      `test_load_snapshot_key_bound`; `test_snapshot.py` —
      `test_replay_close_keeps_fullscreen`; `test_video_overlay.py` —
      `test_done_hooks_report_finished_vs_aborted`. (Menubar `\tF8` hint +
      help-sheet labels added too — bonus.)

## Phase 2 — trigger engine (`src/mindmap/game/triggers.py`, Qt-free)
- [x] P2.1 Rule schema (scene.json additive key `"triggers"`, old scenes
      decode unchanged, web ignores it). Zone rules: `on.bbox {min,max}`,
      `on.facing {azimuth_deg, tolerance_deg, elevation_deg?}`, `on.dwell_ms`,
      `on.exit` (fires leaving a completed visit, the "stop the forest ambience
      on the way out" rule); rule-level `once` + `cooldown_ms`.
      ```json
      {"uid":"t1","name":"after intro, wake the dragon node","enabled":true,
       "on":{"event":"overlay.closed","video":"intro.mp4"},
       "do":[{"action":"set_attr","target":"<topic uid|label|asset name>",
              "attr":"color","value":"#ff3030"},
             {"action":"load_snapshot","path":"shots/beast.png"}],
       "once":false,"cooldown_ms":3000}
      ```
- [x] P2.2 `norm_triggers(raw)` sanitizer (pattern: `norm_plane`) in the game
      module; `scene_json.decode_scene/encode_scene` round-trip `triggers`
      (emit only when non-empty so existing files stay byte-stable).
- [x] P2.3 `TriggerEngine`: action registry injected (name -> callable);
      `set_rules()`; `feed_event(name, payload)` with subject matching
      (`video` basename); `once` + `cooldown_ms` guards so chained
      snapshot->event->snapshot loops can't thrash; action errors logged,
      never raised.
- [x] P2.4 Events: `overlay.closed{reason,video}` **natural end only** —
      `OverlayState.natural_end` distinguishes media-end from Esc/click/error
      stops; `vp.on_overlay_closed(reason)` + generic
      `vp.on_overlay_event(name, payload)`; `overlay.started{video}` at fade
      completion; `scene.loaded` from `SceneOpenMixin.open_scene`. The
      `app/game.py` glue drops non-finished closes before the engine (the
      viewport still reports both reasons for window bookkeeping).
- [x] P2.5 Zones: `poll_camera(now, position, target)` — AABB containment +
      facing angle vs the forward vector (dot/acos, wrap-safe by construction)
      + `dwell_ms` (facing loss restarts the clock); edge-triggered with
      re-arm on leaving the box; `poll_wanted()` early-out. Viewport hook
      `on_camera_poll(now_ms)` called from `ActionsMixin._tick` (viewport
      stays engine-agnostic).
- [x] P2.6 `TriggersMixin` (new `app/game.py`) composed into MainWindow:
      owns engine + AudioBus, builds the action registry — `set_attr` →
      `apply_attr()` resolves uid/message/name targets, edits topics/assets
      inside `begin_edit/end_edit` (undo + save persist), colour attrs follow
      the codec contract (base colour wins, overrides cleared);
      `load_snapshot` → `act_load_snapshot(path=…)` scene-dir-relative, no
      dialog; `ambient`/`sfx` → AudioBus. Rules re-arm + ambient hard-stops
      on scene load.
- [x] P2.7 tests `tests/unit/test_triggers.py` (16): schema/normalisation,
      event matching incl. `video` filter + empty payload guard,
      once/cooldown, action-exception isolation, zone dwell/re-arm, facing
      wrap, facing-loss dwell restart, exit rules, `poll_wanted`, scene_json
      round-trip + legacy-inert, window glue (undoable set_attr, aborted
      overlay stays silent).

## Phase 3 — audio (`src/mindmap/app/audio.py`)
- [x] P3.1 `AudioBus`: one looping **ambient channel** (QMediaPlayer +
      QAudioOutput, timer-ramped volume fade when swapping tracks) +
      **SFX pool** of 4 recycled one-shot players (EndOfMedia frees a voice,
      oldest stolen when full); injectable player/audio factories (pattern:
      `VideoPlayer`); missing files log + no-op; `stop_all()`; ambient
      auto-stops on scene reload.
- [x] P3.2 `MINDMAP_NO_SOUND=1` mutes everything (env read at construction,
      per-bus override for tests).
- [x] P3.3 tests `tests/unit/test_audio.py` (8): fade-in ramp, same-request
      ignore, crossfade swap frees the old, stop paths, mute, pool recycling,
      pool steal, missing-file log.

## Architecture fallout (500-line gate)
- [x] PA.1 `viewport_actions.py` crossed 500 with the trigger hooks →
      scene persistence split to **`app/viewport_scene.py`** (`SceneMixin`:
      save_state / iter_load_state / load_state / load_boot_scene, now also
      carrying the `triggers` key through save/load/boot).
- [x] PA.2 `window.py` (DEBT 560) crossed its cap → popup undo-scoping moved
      to **`app/window_edit.py`** (`WindowEditMixin`), semantics unchanged.

## Phase 5 — docs & gates
- [x] P5.1 `Functions.md`: F8 row in the key table (§11) + File-menu line;
      Esc row notes the abort silence; §6.18 rewritten (F8, fullscreen stays,
      event list item 6, new tests named); **new §6.20 "Scene triggers —
      events, zones & ambient sound"** with the full schema + examples;
      `MINDMAP_NO_SOUND` in the §1 env list; §10 gains the `triggers` key
      bullet; §13 opens with the changed-fullscreen behaviour note + the
      authoring-UI known gap; §14 code map rows added/updated for
      `game/triggers.py`, `app/game.py`, `app/audio.py`,
      `app/viewport_scene.py`, `app/window_edit.py`.
- [x] P5.2 `pytest tests -q` — **1150 passed** (1126 before the Phase 2/3
      suites landed: +16 triggers, +8 audio, +1 keymap F8, +1 replay-keeps-
      fullscreen, +1 finished-vs-aborted; architecture gate green incl. the
      viewport_actions split and the window.py DEBT trim).
- [x] P5.3 `graphify update .` + closing session mind-map + offscreen
      end-to-end smoke (scene load arms rules; F8 dispatch; natural overlay
      end mutates the node undoably; aborted end silent; zone dwell fires;
      rules survive SAVE).

## Phase 4 (same session, 2026-12-23) — authoring UI + zone preview
- [x] P4.1 `TriggerEngine.zone_vis()` + `state_for(uid)` — per-rule display
      phases (armed/inside/visit/cool) and readable firing state.
- [x] P4.2 `ZonePreviewMixin` (appended to `app/viewport_diag.py`, reuses
      the DIAG line shaders + `box_vertices`): wireframe box per zone rule,
      state-coloured (cyan/amber/green/red; grey = disabled, magenta =
      dialog-selected); F7 `toggle_zone_preview` (keymap row + window
      handler + keyPressEvent map), forced-on while the dialog is open
      (`vp._zone_edit`), paint call added in `viewport_paint.py` after the
      LOD rings. Viewport.py grew ZERO net lines (merged import + base).
- [x] P4.3 `app/trigger_ui.py` — `TriggerDialog` (modeless; rule list,
      condition form with From-camera / From-view capture, validated JSON
      actions editor, apply/revert, add zone / add event / duplicate /
      delete, live status feedback) + `TriggerUIMixin.act_triggers`
      (single instance, Edit ▸ Scene Triggers…). Store path sanitises
      through `norm_triggers` BEFORE handing rules to the engine.
- [x] P4.4 glue updates: camera poll pushes `vp._zone_vis` (repaint only on
      phase change); `_game_scene_loaded` reloads an open dialog; poll
      unhook now tolerates <5 transient errors before detaching.
- [x] P4.5 menu: Edit ▸ Scene Triggers…; controls-sheet label for F7.
- [x] P4.6 tests: `tests/unit/test_trigger_ui.py` (9 — capture/apply/reject/
      dup/delete/selection/F7/reload-tracking/close cleanup + `look_angles`
      inverse-of-engine proof), `zone_vis` phases test, F7 keymap contract;
      full suite **1162 passed**, gate green (window 554 ≤ 560, viewport 499,
      trigger_ui 434).
- [x] P4.7 `Functions.md`: F7 key row, Edit-menu line, §6.20 authoring +
      preview paragraphs, §13 gap rewritten to what's still missing, §14
      code-map row extended.

## Phase 5 (same session) — examples doc + zones as scene objects
- [x] P5a.1 `docs/gameActionExamples.md` — copy-paste recipes: per-action
      snippets (set_attr flavours incl. asset attrs, load_snapshot chaining,
      ambient in/out, sfx), four worked whole-rule examples (post-video wake,
      forest in, silence out, look-gated snapshot gate), event list and notes.
- [x] P5a.2 `ZoneAdapter` (`render/sceneops.py`, beside the other gizmo
      adapters): gizmo pos→bbox CENTER, scale→edge SIZES (0.2 clamp), rot
      discarded; mutates the SAME min/max lists the scene rule and engine
      alias, so drags retarget the live rule without re-arm.
- [x] P5a.3 zone selection kind end-to-end: `_select_at("zone")` (rejects
      non-zone rules, sets `_zone_sel` focus colour), `sel_center`/
      `sel_top_center` adapter-aware (fly-to works), outliner **Triggers**
      group with dashed-cyan `Zone` rows (uid/bbox/dwell tooltip, italic
      disabled, signature-tracked renames), row click = viewport select,
      Delete key = `delete_trigger_zone` → `on_triggers_changed` glue
      re-arms engine + dialog reloads, undo-restores a zone selection
      (history `_selection_desc`/`_restore_selection`), dialog form
      re-reads on window activation after gizmo drags.
- [x] P5a.4 **Fat preview lines (the 10x ask)**: `glLineWidth>1` is a silent
      no-op on NVIDIA core profiles, so zone boxes now render through a
      screen-space ribbon vertex shader (`_ZONE_VERT` +
      `_zone_thick_data` in `viewport_diag.py`): 6 verts/edge, constant
      PIXEL width via aspect-corrected perpendicular NDC offset,
      `ZONE_LINE_PX = 10`, devicePixelRatio-aware, near-plane fallback.
- [x] P5a.5 tests: 8 new (`test_trigger_ui.py` now 17: adapter mapping +
      aliasing proof, engine sees drags, reject path, delete+re-arm,
      outliner rows/select/signature, undo-restore, thick-data builder,
      REAL-GL shader rasterisation proof) — full suite **1170 passed**.
- [x] P5a.6 docs: Functions.md §6.20 gained Authoring & zone-editing blocks
      + recipes pointer, outliner group/glyph lists updated, §13 gap now
      only "rule edits outside undo" + game-mode shell, §14 row extended.

## Out of scope (future, design kept in mind)
- Phase 4: trigger authoring UI (outliner section / zone gizmos), "game mode"
  run-shell for Steam, distance-panned 3D audio, `node.clicked` / `key` events.
  (UI + preview now DELIVERED above; what remains: in-world zone dragging,
  rule edits in undo history, the run-mode shell, spatial audio.)

## Change log
- 2026-12-23 — Phase 2 glue landed as a MainWindow **mixin in `app/game.py`**
  (`TriggersMixin`) instead of direct code in `window.py`: the window's
  DEBT cap (560) left no room, and the repo convention is focused mixins.
- 2026-12-23 — Gate fallout handled by splits (see "Architecture fallout"):
  `app/viewport_scene.py` (scene persistence out of `viewport_actions.py`)
  and `app/window_edit.py` (popup undo-scoping out of `window.py`).
- 2026-12-23 — Zone rules use `on.exit: true` (fire leaving a completed
  visit) instead of the sketched `on.enter` flag — better fits the
  ambience in/out pairing and keeps one state machine.
- 2026-12-23 — The viewport reports BOTH close reasons on
  `on_overlay_closed(reason)`/`on_overlay_event`; "finished only" is enforced
  in the app glue (`app/game.py`) so window bookkeeping keeps its hook.
- 2026-12-23 — Extra guards found while testing: `_video_matches` rejects
  video-filtered rules against payloads without a video (empty substring
  matched everything before); `ActionsMixin._tick` uninstalls a raising
  `on_camera_poll` instead of spamming every frame.
- 2026-12-23 (Phase 4) — Live-fire bugs the UI tests caught and fixed: the
  dialog stored RAW rules straight into the engine (KeyError
  `'elevation_deg'` mid-poll) → `_store_rules` now sanitises through
  `norm_triggers` first, and `_step_zone` reads facing keys defensively;
  the poll kill-switch tolerates <5 consecutive failures before detaching;
  `QListWidget.findData` doesn't exist in PySide6 → manual uid scan in
  `reload()`; a new zone's stub action moved from `sfx ""` (dropped by the
  sanitiser → the rule vanished from the engine) to the legal
  `ambient ""` stop-stub.

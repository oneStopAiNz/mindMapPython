# Scene trigger conditions + click events + runtime GAME MODE toggle

Decided with the user (2026-12-25):
- Conditions test **rule-fired state + entity attribute comparisons** (all must
  hold at the fire moment; a blocked fire consumes nothing).
- **All triggers are armed only in GAME MODE**; the mode is switchable at
  runtime from the UI even when the app was launched WITHOUT `--game`
  (`--game`/`DEPLOY_GAME_MODE` boots stay one-way viewer builds).
- A **zone click counts when the camera is OUTSIDE the box** — the box face is
  an invisible button; the nearest entry wins against object picks.
- Conditions get **form rows** in the Scene Triggers dialog.
- Entering GAME MODE feeds `scene.loaded` (mode flip = press-start).

## A. Schema (`game/triggers.py` + new `game/conditions.py`)

1. New events: `EVENTS += ("click.object", "click.zone")`.
   - `click.object` payload `{"kind","target","name"}` (topic/asset picks).
   - `click.zone` payload `{"zone","name"}` (box face clicked from outside).
   - Subject filter `on.target` on click rules: uid exact / name exact /
     case-insensitive substring / `"*"` or absent = any (mirrors `on.video`).
2. Rule-level `"when": [ ... ]` conditions (ALL hold at fire time):
   ```json
   {"cond":"rule_fired","rule":"intro","want":true}
   {"cond":"attr","target":"drgn","attr":"visible","op":"==","value":true}
   {"cond":"attr","target":"cave","attr":"brightness","op":">=","value":0.5}
   ```
   - ops `== != < <= > >=`; colors compare as hex; missing target/attr or a
     failed comparison ⇒ false, never raises (TOTAL sanitiser discipline).
   - Blocked fire = suppressed WITHOUT consuming `once`/cooldown; zone rules
     stay `armed` and retry each frame while the visit holds.
   - Engine takes an injected `observe(target, attr) -> value` callable
     (supplied by `app/game.py` via `find_entity`) so it stays Qt-free.
   - `norm_conds` + evaluation live in `game/conditions.py` (500-line gate).

## B. GAME MODE gate (`app/game.py` TriggersMixin)

- Engine arms only while `window.game_mode`: enter → `set_rules(vp.triggers)`
  + feed `scene.loaded`; leave → `set_rules([])` + stop ambient.
- `overlay.*` + click feeds gated the same way; F7 preview stays live as
  editor visualisation (neutral phases while cold).

## C. Runtime toggle (`app/gamemode.py`, reversible)

- `apply()` refactored into `enter(window)` + `leave(window)` + `toggle()`.
  Enter stashes a restore snapshot: menu-bar order + every action's shortcut
  (pre-strip), original `keymap.handlers` for LOCKED_ACTIONS, header
  visibility, dock visibility + toggleViewAction shortcuts, `vp.edit_locked /
  pure_select / gizmo.visible`.
- Surfaces: File ▸ **Game Mode** (checkable, survives pruning) + keymap **F6**
  (free chord, not locked). Only registered when boot was NOT
  `--game`/`DEPLOY_GAME_MODE`.
- Click plumbing: `viewport.mousePressEvent` left-pick block EXTRACTED into a
  `PickMixin` method (`viewport.py` sits exactly at the 500-line gate; the
  extraction shrinks it). The method feeds new `vp.on_scene_click(sel, zone)`;
  zone hit-testing = `_slabs` ray-vs-AABB over `ZonePreviewMixin._zone_boxes`,
  skip boxes containing the eye, nearest entry wins vs the object hit.

## D. Scene Triggers dialog (`app/trigger_ui.py` + `app/trigger_ui_conds.py`)

- Event dropdown gains the two click choices; video-filter row relabels to a
  subject filter for click events (edits `on.target`).
- Conditions form-rows widget in its own file (trigger_ui.py at 445 lines):
  type combo (rule fired / rule not fired / attribute) → rule dropdown or
  target + attribute combo (`apply_attr` whitelist) + op combo + value;
  add/remove; round-trips via `norm_triggers` on Apply.

## E. Tests + docs (pytest after every phase)

- `test_triggers.py`: cond sanitisation, fired/attr gating, blocked-fire
  doesn't consume once/cooldown, zone armed-retry, click events + target match.
- `test_game_mode.py`: enter/leave restores menus/handlers/locks; `--game`
  boot has no toggle; engine arm/disarm on mode flip.
- Click-glue tests (pick → feed → fire; camera inside box = no click.zone).
- `test_trigger_ui.py`: condition-row round-trip + rejection.
- `Functions.md` §6.20 (events/conditions/game gate), §6.22 (reversible
  toggle, F6/File menu), keys table, module map; `docs/gameActionExamples.md`
  recipes. Close with graphify update + session-mindmap.

## Order
P1 engine+conditions → P2 click plumbing + zone pick + gate → P3 reversible
gamemode + toggle → P4 dialog rows → P5 docs/tests polish.

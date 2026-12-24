# LOD Diagnostics — reading the numbers behind vanishing splat chunks

 Companion to the **LOD budget OSD** (`\` key), the block-box overlay
 (`` ` ``) and the LOD ring overlay (`*`). Written 2026-12-24 after the report
 *"sometimes chunks disappear altogether from the viewport"* — the panel exists
 to turn that symptom into numbers instead of guesses.

 Code: `src/mindmap/app/viewport_lod_osd.py` (`LodOsdMixin` — panel, recorder,
playback), `src/mindmap/app/lod_osd_text.py` (Qt-free snapshot + formatter),
`src/mindmap/app/lod_recorder.py` (`LodTrack` capture file),
`src/mindmap/app/lod_path.py` (replay path painter), fed by
`src/mindmap/app/viewport_splat_refine.py`, `viewport_splat_bundle.py`,
`viewport_splat_lod.py`, `viewport_splat_atlas.py` and
`assets/sog_lod_rings.py`. Tests: `tests/unit/test_lod_osd.py`.
Feature summary: `Functions.md` §7.1a + §11.

---

## 1. What each overlay answers

| Key | Overlay | Question it answers |
|---|---|---|
| `` ` `` | Block boxes (`viewport_diag.py`) | **Where** are the blocks, and which ones does the refine pass consider nearest? |
| `*` | LOD rings (`viewport_lod_rings.py`) | **Which level** is each visible block wanted at, and where do the ring boundaries sit? |
| `\` | **Budget OSD + capture recorder** (this doc) | **Why** is a block drawing what it is drawing — budget, pipeline occupancy, failure flags — and, since 2026-12-24, a saved camera + telemetry **recording** you can replay (§9) |
| status bar | `refining N/M chunks` (`refine_status.py`) | Minimal always-on version of one OSD number |

All three are runtime-only: nothing persists to `scene.json`, nothing enters
the HTML export. The OSD additionally lands in `F9` snapshot grabs (it is
painted at the very end of the post chain, before the present blit).

## 2. How a chunk gets on screen (so the numbers make sense)

Every paint, for every visible splat bundle (`_bundle_refine`):

1. **Budget** — the adaptive governor multiplier `_splat_budget_scale`
   (View ▸ Splat detail → Adaptive 60/120 fps target) scales the configured
   budget: `eff = max(100_000, splat.lod_budget × scale)`.
2. **Level choice** — `fit_ramp_q` finds the ramp offset `q` whose blended
   total fits `eff`. Blocks wanting a change get `(wanted level, blend
   partner)`. If even the *coarsest* ramp exceeds `eff`, the fit reports
   **over-budget** and the coarsest mix is taken anyway.
3. **Decode** — missing records go on the thread pool (max 6 in flight,
   4 new submits per paint, nearest/screen-centre first). A record that fails
   to decode lands in `st.failed` and is **never re-requested** this session.
4. **Place & upload** — decoded payloads are pivot-shifted into `st.chunks`
   and streamed to the GPU (atlas slots in draw mode, per-record textures
   otherwise) under a shared per-frame upload budget.
5. **Switch** — a block changes level only once the new record is ready; the
   old one cross-fades (`fade`) and the coarser blend partner may draw beside
   it (`blend`).
6. **Eviction** — CPU payloads over `splat.lod_cpu_cache_gb` are dropped
   LRU-first (they re-decode on demand); GPU records untouched for 60 paints
   are pruned (`pruned`); the atlas ages out stalled ranges.

A chunk **disappears** when step 3 or 4 breaks while step 5 already dropped
the old record, when the whole bundle node is hidden/errored, or when
visibility culling removes blocks that the padded-cull fix (§7.1a) can still
legitimately drop at the far edges. The OSD flags name each case.

## 3. The panel, line by line

```
LOD OSD  frame 8123   mode=adaptive60  gate=1.32px  cap=none
budget cfg 16.00M x gov 0.54 -> eff 8.64M  (floor 100k)
[scene] vis 118/140 blocks  drawn 7.91M = 92% of eff  want 8.02M  q 1.35
   placed 96  inflight 3  prefetch 2  blend 5  fade 2  failed 0  stuck 1  cpu 1.30G
   want L [12 34 40 22 8 2 0]  drawn L [11 33 39 24 9 2 0]
TOTAL drawn 7.91M / eff 8.64M = 92% of the ramp budget
atlas 2.14M/4.00M slots (53%)  resident 24  holes 0  tight 0  vram-clamps 0  live 1.8G
gpu  kept 1.12M  switches 2/97  pruned 12  ambiguous 0  upload 83%
nodes splat 2  hidden 0  error 0  pending 0  queued 0  decoding 0
assets loaded 12  quarantined 0  healed 0  jobs pending 0  lod-cpu 3.40G/8.00G
flags: stuck:1
```

### Header / budget lines

| Field | Source | Reading it |
|---|---|---|
| `frame` | `Viewport._frame_no` | Frozen frame number ⇒ the paint keep-alive died (refinement only advances on paints). |
| `mode`, `gate` | `splat_detail_mode`, live `splat_min_px` | `full/balanced/fast` = fixed gate; `adaptive60/120` engage the budget governor. |
| `cap` | View ▸ Max Splat LOD | Finest level the loader may use; `none` = full ramp. A cap makes *coarse everywhere* expected, not a bug. |
| `budget cfg … x gov … -> eff …` | `splat.lod_budget` × `_splat_budget_scale` | **The consumption denominator.** `gov < 0.6` = the governor is squeezing detail to hold the fps target (amber); pinned at `0.05` = floor (red). Fixed detail modes leave `gov 1.00`. |

### Per-bundle block (one per open `lod-meta.json`)

| Field | Source | Reading it |
|---|---|---|
| `vis n/N blocks` | `st.visible` | A sudden `vis 0/N` = whole bundle culled — camera outside every padded box, or the node went invisible (`h`). |
| `drawn X = P% of eff` | `st.counts` at `st.drawn` (+ blend partners) | The number the user asked for: **how much of the budget is consumed right now.** ≥85 % amber, and if `TOTAL` ≥100 % the ramp can no longer honour it. |
| `want Y` | same at `st.prev` (the ramp's last selection) | `want > drawn` = blocks still upgrading; `want < drawn` mid-motion is normal (the mix freezes while moving — P5-minimal). |
| `q` | `st.ramp_q` | Ramp offset: 0 ≈ per-distance choice, growing = budget coarsening pushed over the whole ramp. `q ≈ levels+4` with `over` = the clamp. |
| `pin N.N` | `st.pin_slack` | Near-pin slack in force (only shown when > 0): how many levels the budget forces the PINNED foreground blocks to give. Big `pin` + a blurry foreground = the budget cannot afford near detail for what the eye is inside — raise `splat.lod_budget`, leave an adaptive mode, or accept the coarsening (the alternative was the old absolute pin: a mix no budget could shrink). |
| `placed` | `len(st.chunks)` | Records decoded & pivoted on the CPU. Compare against blocks × active levels. |
| `inflight` | `len(st.futures)` | Decodes on the thread pool (≤10). Stuck non-zero with a dead `frame` counter = pool starvation. |
| `prefetch` | `st.prefetch + st.blend_prefetch` | Placed but not yet resident on the GPU — an upload-budget queue. |
| `blend` / `fade` | `st.blend` / `st.fade` | Boundary cross-fades (they draw *both* records — counted in `drawn`). |
| `failed` | `len(st.failed)` | **Red: decode failures are permanent for the session** — those exact blocks keep their old level or, if evicted, show nothing. Fix: check the file exists / re-add the asset / reload the scene. |
| `stuck` | wanted ∧ ∉ chunks ∪ futures ∪ failed ∧ ∉ prefetch | **Red: a wanted record nobody is loading or loading-failed** — the strongest vanishing-chunk signal; usually starved submits (`inflight` pinned at 10 while this grows). |
| `cpu` | `sum(st.cpu_bytes)` | Against `splat.lod_cpu_cache_gb`; thrashing (evict → re-decode loops) inflates `inflight` and stalls upgrades. |
| `want L [..] drawn L [..]` | histograms over visible blocks | Two rows of one number per level L0→Lmax. `drawn` far finer than `want` = switches pending; all coarse = budget/cap pressure; a level present in `want` but never reaching `drawn` = that ring of chunks is the one going missing. |
| `stage-A %` / `ERROR` | `st.progress()` / `st.error` | Coarse-fallback load incomplete — the bundle cannot refine at all yet; errors carry the reason string. |

### Global tail lines

| Field | Reading it |
|---|---|
| `atlas used/cap (P%) resident holes tight vram-clamps live` | Draw-mode capacity in splat slots. **`holes n` is red**: visible bundle blocks whose record is not in the atlas right now — literally the pixels-missing counter. `tight` = intake throttled (blend partners refused); `vram-clamps` = the budget was shrunk to free VRAM the driver reported; `live` = bytes marked live in the atlas range table. |
| `gpu kept … switches n/N pruned … ambiguous … upload P%` | `kept` = GPU survivors read back from the indirect draw (adaptive modes only, every 8th paint). `switches` = blocks changing level this sample / total. `pruned` = GPU records freed (re-entry restarts their upload). `upload P%` = the last partially-streamed record — a sub-100 % that stays for a long time is a record that will not draw until finished. |
| `nodes splat … hidden … error … pending … queued … decoding …` | Scene-side truth: `hidden` (the `h` key) and `error` (quarantined splat) nodes paint **nothing** however healthy the LOD pipeline is. |
| `assets loaded … quarantined … healed … jobs pending … lod-cpu` | GLB + splat job totals; `quarantined` counts hold reasons in the console (`[asset] …`). |
| `flags:` | The verdict line — see next section. |

## 4. Flag reference

| Flag | Tone | Meaning | Usual remedy |
|---|---|---|---|
| `over-budget` | red | `fit_ramp_q` could not fit even the coarsest ramp into the effective budget | raise `splat.lod_budget`, uncap detail, move farther away, or accept coarsening — nothing is *missing*, everything is at the floor of the ramp |
| `decode-failed:n` | red | n chunk files failed to decode; never re-requested | fix/restore the bundle folder, re-add the asset or reload the scene |
| `stuck:n` | red | n wanted records neither placed, queued nor failed | usually transient while submits are starved (see `inflight`); persistent = pipeline starvation → check atlas pressure + cpu thrash |
| `atlas-holes` | red | visible blocks whose records are absent from the atlas | look at `tight`/`pruned`; raise `splat.gpu_cache_gb` or lower detail mode |
| `atlas-tight` | amber | intake throttled; blend partners refused | same |
| `hidden-node` | amber | a splat node is hidden by `h` | show it (outliner row + `h`) |
| `node-error` / `bundle-error` | red | node quarantined / bundle open failed | console `[asset]`/`[bundle]` reason; `splat.lod_bundles` off imports lod-meta.json as a plain model (quarantined) |
| `stage-A:%` | amber | coarse fallback still loading | wait, or check disk/queue (`queued`, `decoding`) |
| budget line red | red | governor at `SPLAT_BUDGET_FLOOR` (5 %) | switch off the adaptive mode or accept the coarser mix |

`flags: none` does **not** prove nothing flickers — it proves the *loading*
story is consistent: budget fits, every wanted record is placed, queued, or
blending in.

## 5. Decision guide for "a chunk is gone"

1. `\` on. Read the **bundle line** nearest the hole.
2. `vis` lost → camera culling (turn a bit; `` ` `` shows which boxes survive).
3. `want` shows the level but `drawn` never reaches it → look at
   `failed` (permanent), `inflight`/`prefetch` (still working), `stuck`
   (nobody working), `upload` (streaming), `pruned` (aged out mid-stream).
4. `TOTAL ≥ 100 %` or `over-budget` → the ramp is clamped: everything legal
   is coarse; the "missing detail" is budget, not geometry loss.
4a. `pin N.N` visible → the budget is binding ON THE FOREGROUND (the eye is
   inside blocks whose detail exceeds the budget): pinned blocks gave `N.N`
   levels and near geometry reads soft. Not a bug — raise `splat.lod_budget`,
   leave an adaptive mode, or accept it (without slack the budget simply
   could not be met at any frame rate — the pre-2026-12-24 stuck-at-7.6M
   walk-through).
5. `atlas-holes` > 0 → residency problem, not loading: `gpu_cache_gb`,
   VRAM clamps, eviction storms.
6. `hidden`/`error` nodes → scene state, not LOD at all.
7. Snapshot the evidence: with the OSD on, press `F9` — the grab carries the
   panel beside the hole.

## 6. Configuration

All keys live in `config/mindmap.json` (repo root; a frozen build reads the
copy beside the exe; `MINDMAP_CONFIG=path.json` points elsewhere). Values are
read at startup — **restart the app after editing**; an invalid value raises
`ValueError` at boot for most keys (a typo is never silently ignored).

```json
{
  "splat": {
    "osd_font_px": 13
  }
}
```

* **`splat.osd_font_px`** — integer **6..48**, default **13**: the OSD panel's
  font em in CSS pixels. The panel is baked at `devicePixelRatio`, so on a 2×
  display 13 renders at 26 device pixels — crisp at any scale. Raising it
  scales the whole panel (padding, line height, background) since the box is
  measured from the font metrics. The OSD is forgiving here: an out-of-range
  or non-integer value prints `[lod-osd] splat.osd_font_px must be an integer
  from 6 to 48, got …` on first use and falls back to 13 rather than
  affecting the app. (Note the config *validator* is strict — the message is
  the same one the boot-time config gate raises for other keys; only the OSD
  catches it.)
* `splat.lod_budget` — the `cfg` in the budget line (100 k..20 M, default 6 M).
* `splat.lod_cpu_cache_gb` — the `lod-cpu` denominator (0.25..32, default 2).
* `splat.gpu_cache_gb` — VRAM budget behind `atlas` capacity/clamping.
* `splat.lod_bundles` — must be `true` for `lod-meta.json` scenes at all.
* `splat.lod_behind_penalty` — coarsens off-view blocks (feeds `want`).

Runtime, no restart: **View ▸ Splat detail** (adaptive modes drive the `gov`
multiplier you watch on the budget line) and **View ▸ Max Splat LOD** (`cap`).

## 7. Automation / scripting

* `viewport.lod_osd_text()` returns the whole panel as plain text (no Qt
  fonts needed beyond the bake) — handy for probes like
  `testing/LodDiagnostics/probe_lag.py`; assert on substrings such as
  `"-> eff 3.00M"`, `"failed 0"`, `"flags: none"`.
* `viewport.toggle_lod_osd()` is the `\` action; `keymap.dispatch("\\")`
  reaches it (tests/unit/test_viewport_diag.py pins the binding).
* The per-frame stats themselves (`lod_*`, `atlas_*`, `splat_kept`,
  `splat_budget_scale`) are also collected by `--perf` runs
  (`viewport_postfx.py`) and `scripts/bench_splat_fps.py`.

## 9. Recording and playback — turn a sighting into evidence

The OSD doubles as a **flight recorder**: press `\` and, from that moment, every
paint (throttled to 30 Hz) stores

- the orbit-camera pose `[azimuth, elevation, distance, target xyz]` and the eye
  position — *how you viewed the scene*,
- the full telemetry snapshot behind the panel (`eff` budget, gov scale, per-bundle
  vis/drawn/want/q/placed/inflight/failed/stuck/…, atlas, gpu, nodes, assets), and
- whenever the flags string **changes**, a `{t, flags}` event on the timeline.

**Toggling the OSD off auto-saves** everything to
`lodRecordings/lodcap_<UTC>_<scene>.json` — no dialog, nothing to remember; the
status line reports the filename, sample count, duration and event count. The
folder sits beside the repo root (or the exe in a packaged build);
`MINDMAP_LOD_REC_DIR` relocates it. The cap is 20 000 samples (~11 min); a cut
capture records `"truncated": true`. Captures are pure evidence: the folder is
git-ignored, and nothing is ever written to `scene.json`. Share the JSON —
`lod_recorder.LodTrack.load(path)` + `lines_for_snap` re-render every frame of
it anywhere.

### Playing a capture back

| Input | Behaviour |
|---|---|
| `.` | Start replay of the newest capture (the in-memory one first, else the newest file). A 16 ms pump walks the camera along the **interpolated** recorded path at recording pace. Press again to **pause**, again to **resume**; pressing `.` at the recorded end restarts from 0. |
| `,` | Pause and step ~1 second back (30 samples). |
| mouse wheel | While playing: scrub ±1 s per notch (the zoom wheel is consumed only during playback). |
| `\` off | Ends playback, **restores your camera** to where it was before `.`, and saves the recording that was live before the replay. |

While a replay runs, the panel header reads `PLAYBACK 214/640 t +7.1s` and every
number below it is the **recorded** snapshot at the playhead — the same
`lines_for_snap` formatter, so the recorded evidence renders identically to the
original screen. Meanwhile, in the world (`app/lod_path.py`, drawn through the
diag paint hook): the cyan **eye polyline**, a yellow box at the current playhead
sample, and a **red box wherever the flags changed** — orbit back to a red box,
freeze with `,`/wheel, and read the panel to see what the ramp did as the chunk
vanished.

Recording is *not* sampling the wall clock of your GPU stalls — it records the
paint sequence itself (`frame` per sample), so a laggy session shows up as a
frame-number jump, which is its own diagnostic.

### Replaying a capture straight from the CLI

    mindmapapp scene.json --play-lod lodRecordings\lodcap_20261223_225517_mindMapPython.json --warmup 10

* `--play-lod REC` boots the GUI, opens `scene.json` (or the default map when
  no scene is given) and, once the scene is fully live, starts the replay of
  that exact capture — the same camera pump, panel (`PLAYBACK i/N t +s`) and
  eye-path overlay as `.`, wired through the programmatic
  `viewport.start_lod_playback(track)` entry. `REC` may be a lodcap JSON path
  or a folder (newest readable capture inside, `lod_recorder.load_capture`).
  Afterwards all `.`/`,`/wheel/`\` controls work as usual.
* `--warmup SEC` (requires `--play-lod`) holds the view still that many seconds
  after the scene load before the first frame is walked: the LOD ramp and the
  atlas/caches get time to settle, so playback starts from a warmed scene
  instead of racing the load — the numbers you then see are ramp behaviour, not
  load noise. `0` (default) plays as soon as the scene lands.
* The capture is read **before** the window opens; an unreadable file prints
  `[lod-play] cannot load …` and exits with code 6. Nothing is recorded during
  a CLI playback, and the auto-save on `\` off writes no file (the live capture
  was never armed). `--play-lod` is a GUI-boot flag: combining it with
  `--check`/`--export-html` is a usage error.

### Capture file layout (schema v1)

```jsonc
{ "meta": { "kind": "mindmap.lod-capture", "version": 1, "scene": "scene",
            "viewport": [w, h, dpr],
            "config": { "lod_budget": 16000000, "lod_cpu_bytes": …,
                        "detail_mode": "adaptive60", "lod_cap": null, "atlas": "auto" },
            "samples": 640, "duration_ms": 21043, "truncated": false },
  "flag_events": [ { "t": 0, "flags": "" }, { "t": 7102, "flags": "stuck:1" }, … ],
  "track": [ { "t": 0, "frame": 8123, "cam": [az, el, d, tx, ty, tz],
               "eye": [x, y, z], "snap": { …every panel number… } }, … ] }
```

## 10. Implementation notes

* The panel is baked **outside** paint with QPainter (`osd_image`) and only
  uploaded/drawn from `_paint_lod_osd` in the post chain — no GL object is
  ever created from an event handler (the D24 discipline).
* Re-bake happens at 4 Hz *only when the text, device pixel ratio, or font
  size actually changed* (`_lod_osd_key`); the same quad then re-renders free.
* A paint-side failure disables the OSD with a console line instead of
  crashing `paintGL` (same hardening as the snapshot overlay).
* `st.budget`, `st.over_budget` and `st.pin_slack` are recorded by
  `_bundle_refine` at every ramp fit so the OSD reports the *actual* fit
  verdict rather than re-deriving it from the current scale (`pin_slack` > 0
  means the budget forced the near pins to give levels — see the `pin N.N`
  field above; it rides along in every capture snapshot).
* Recording piggybacks on the OSD's post-chain paint hook (`_lod_rec_sample`) —
  paint-driven, 30 Hz throttle, muted while playback owns the camera; a failing
  snapshot prints a console note and drops the track rather than killing the
  panel.
* Playback re-applies the interpolated pose every 16 ms, so dragging during a
  replay fights the track (pause with `.` first); the pre-replay pose is
  restored when playback ends. Auto-save is best-effort: an unwritable
  `lodRecordings/` reports through the status line and loses only the file.

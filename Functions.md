# MindMapApp — Complete Functionality Report

A pure-native Python (PySide6 + moderngl) re-implementation of the 3D spatial
mind-map from `https://1stopai.co.nz/sandbox2`, extended well beyond the web
original (the parity constraint was lifted by decision **D25**, 2026-12-04).
The app renders a black "digital city" void with fog, a glowing grid floor, a
random skyline of filler cubes, and a mind-map made of **topics** (colored boxes
with extruded 3D text labels) connected by **yellow curved links with arrow
cones**, plus **GLB 3D-model assets and Gaussian splat captures** you can
import and annotate.

Primary sources: `docs/parity-spec.md` (historical recovery record),
`src/mindmap/app/` (the interactive shell), `src/mindmap/spec_constants.py`
(all tuning values).

---

## 1. Running the application

```powershell
.venv\Scripts\python -m mindmap.app.main                          # interactive GUI (default boot map)
.venv\Scripts\python -m mindmap.app.main scene.json              # open a scene file at launch
.venv\Scripts\python -m mindmap.app.main --check                  # headless self-test (deps, bundled data, contract values)
.venv\Scripts\python -m mindmap.app.main --screenshot out.png     # wait for asset loads (GLB+splat) to drain, capture, exit (CI smoke)
.venv\Scripts\python -m mindmap.app.main --assets DIR             # queue every *.glb/*.ply/*.splat in DIR (grid layout)
.venv\Scripts\python -m mindmap.app.main tmp\scene200.json --perf 150   # render N frames, print perf stats, exit
.venv\Scripts\python -m mindmap.app.main monkeyPaw.json --export-html viewer.html  # headless HTML viewer export, then exit
.venv\Scripts\python -m mindmap.app.main heavySplatsLOD.json --export-html out.html --split --lod 4  # bake bundle LOD 4 (0=finest) into a split viewer
.venv\Scripts\python -m mindmap.app.main heavySplatsLOD.json --lod 6   # GUI boot: pin View ▸ Max Splat LOD to L6 (coarsest only) before the scene loads
.venv\Scripts\python -m mindmap.app.main heavySplatsLOD.json --play-lod lodRecordings\lodcap_20261223_225517_mindMapPython.json --warmup 10  # open the scene, let it settle 10 s, then replay that LOD capture (§7.1a)
.venv\Scripts\python -m mindmap.app.main scene.json --game           # GAME MODE viewer boot — edits locked, banner hidden, permanent (§6.22; a normal boot switches at runtime with F6)
```
(`src/mindmap/app/main.py`)

User configuration file: `config/mindmap.json` (read at startup; restart the app
after editing). `splat.sh_degree` (0–3, default 3) picks how many spherical-harmonic
bands are uploaded to the GPU for Gaussian splats: 3 = full detail (unchanged),
2/1 = fewer view-dependent bands, 0 = DC colour only. Lower degrees shrink the
splat texture and skip the higher bands in the shaders. An invalid value stops
startup with a clear error. `splat.gpu_cache_gb` (0.5–64, default 4) is the VRAM budget
for resident Gaussian splat records (LRU eviction past it); the GLB asset cache keeps its
own fixed 4 GB. Every one of these budgets is a *wish*: all eager allocations (the two
caches at GL init, the global atlas at first paint — §7.1a) are clamped to the video
memory the driver actually reports free (`render/glinfo.py`, NVX counters; the atlas
keeps a wider 768 MiB margin than the caches because it is the biggest single block).
An oversized pair — e.g. budget 16 M + cache 10 GB on a 6 GB card — therefore shrinks
the resident pool and degrades detail instead of paging the GPU into a driver-reset
crash mid-navigation (the 2026-12-19 TDR incident; the refused capacity is visible as
the perf stat `atlas_vram_clamped`, 0 = no clamp). `splat.lod_budget` (100000–20000000,
default 6000000) is the drawn-splat
budget for LOD bundles (§7.1a) — a **ceiling**, enforced even when the near-pinned
foreground alone would exceed it (the ramp relaxes its pins by the minimum slack that
fits, `fit_ramp_budget`); it is read at startup and takes effect once LOD selection
lands. `splat.lod_behind_penalty` (1–10, default **5**) multiplies the selection distance
of blocks that are behind the view plane AND out of view, so hidden detail the viewer is
not looking at loads coarser and refines when it rotates into view; visible foreground is
never penalised (2026-12-24 — a hard plane test had coarsened peripheral foreground).
Culling still uses the padded boxes (no edge pops) and `1` restores the old behaviour.
`splat.osd_font_px` (integer 6–48, default **13**) sizes the LOD budget OSD panel's font
(`\` key) — CSS pixels, baked at devicePixelRatio so the panel scales crisply with the
whole box (padding, line height) from the font metrics; full field guide in
`docs/lodDiagnostics.md`.
`splat.stochastic` (`true`/`false`, default **false**) enables the experimental P6
stochastic renderer (§7.1b); `splat.stochastic_samples` (4–256, default 64) is its
rest accumulation cap. Both are opt-in — the sorted path stays the reference.
`splat.lod_density` (0.05–16, default 1.0) was the target splats per projected screen
pixel for the old density-based LOD choice; neither the ring ramp nor its replacement
(§7.1a) reads it — the ramp calibrates each block by its own splat size instead. `splat.lod_bundles` (`true`/`false`, default
`false`) turns on SOG LOD bundles (`lod-meta.json`, §7.1a); `config/mindmap.json` in this
repo sets it to `true`. `splat.atlas` (`"auto"|"off"|"draw"|"check"`, default
`"auto"`) picks the global splat atlas mode (§7.1a): `"auto"` = `"draw"` when
bundles are on — one shared texture set, one dense survivor sort and one
attribute-baked draw for all bundle chunks, no per-record copies — `"check"`
mirrors + verifies while the classic path draws, `"off"` is the classic path.
`MINDMAP_CONFIG=path.json` loads a different file. The **`ui.*` keys**
(`ui.theme` `dark|light`, `ui.accent` `#rrggbb`, `ui.font_family`, `ui.font_px`
9–48) configure the whole application chrome — one stylesheet, every surface —
full field guide in §2 "Electron-style theming"; they apply at boot and through
**Help ▸ Reload Theme** without a restart. **Frozen (packaged) builds**
read `config/mindmap.json` **beside the exe / beside `MindMapApp.app`** instead
of any repo layout — the build scripts ship the repo's copy there (2026-12-22;
before that a packaged exe silently ran on defaults, which kept `lod_bundles`
off and broke LOD splat scenes).
CI/automation boot environment variables: `MINDMAP_GIZMO=translate|rotate|scale`,
`MINDMAP_SAO=0|1`, `MINDMAP_GLITCH=<uid>`, `MINDMAP_LIGHTOFF=all|uid,uid`,
`MINDMAP_ADDGLB=a.glb;b.glb`, `MINDMAP_ASSET_LABEL=text`, `MINDMAP_SELECTASSET=i`,
`MINDMAP_IMAGES_DIR=folder` (relocates the image-attachment library; default
`assets/images` beside the GLB assets folder),
`MINDMAP_EXPORT=out.html` (GUI boot exports the LIVE viewport to a
self-sustaining HTML viewer after load, prints `[export-html]`, then exits —
the env hooks above are reflected in the exported file exactly as in the
window),
`MINDMAP_VIDEO_IMPORT=video.mp4[;out.json][;subtitles.vtt]` (GUI boot runs the full
video → mind-map distill at startup, then opens the generated scene — slot 3 or
`MINDMAP_SUBTITLES=path` supplies a caption file instead of transcribing;
captions beside the video are auto-detected either way — see §6.14),
`MINDMAP_NUM_CTX=<tokens>` (distiller chat calls: pin Ollama's context budget
per request; unset = use the server's own default — the app never overrides a
server configured with a larger window, §6.14),
`MINDMAP_FS_NATIVE=1` (F12 fullscreen uses the legacy native
`showFullScreen()` path instead of the default borderless window),
`MINDMAP_FS_QT=1` (forces the Qt-flags borderless backend, which recreates the
platform window — A/B knob), `MINDMAP_FS_INSET=0` (make the F12 mode cover
every pixel again — the default leaves a 1px bottom row free so the driver's
geometric fullscreen detection never fires), `MINDMAP_FS_MPO=0` (skip the
per-window `DWMWA_MPO_PREFERENCE=NEVER` attribute — see §2, the Windows
HDR/colour-flip fix), `MINDMAP_SPLAT_ATLAS=off|check|draw` (overrides the
`splat.atlas` config for one run; legacy value `1` means `check` — §7.1a),
`MINDMAP_SPLAT_DETAIL=full|balanced|fast|adaptive60|adaptive120` (sets View ▸ Splat
detail at boot — the adaptive modes engage the LOD-budget governor on bundle scenes,
holding the survivor target so the frame rate stays up; §7.1),
`MINDMAP_SPLAT_STOCH=1` (boot the EXPERIMENTAL stochastic splat renderer — P6,
`render/splatstoch.py`; sort-free opaque depth-tested quads with probabilistic alpha
coverage + temporal accumulation, opt-in, default OFF; §7.1b),
`MINDMAP_THEME=dark|light`, `MINDMAP_ACCENT=#rrggbb`, `MINDMAP_FONT_PX=9..48`,
`MINDMAP_FONT_FAMILY=<name>` (one-run overrides of the matching `ui.*` config
keys — the chrome theme, see §2 "Electron-style theming"; invalid values stop
startup with a clear error, same rule as every other config key),
`MINDMAP_SPLAT_TIMER=1` (opts INTO the GL_TIME_ELAPSED stage-timer queries —
the `splat_sort_gpu_ms`/`splat_draw_gpu_ms` stats — which are OFF by default
because open query pairs turn a recoverable desktop GPU hiccup into a process
abort; benches/harnesses set it themselves — §7.1a),
`MINDMAP_LOD_REC_DIR=<folder>` (where the `\` LOD OSD auto-saves its camera +
telemetry captures; default `lodRecordings/` beside the repo root or the exe —
§7.1a, `docs/lodDiagnostics.md`),
`MINDMAP_SNAPSHOT_FADE=<seconds>` (default 3.0 — the viewport→first-video-frame
fade duration **embedded into every F9 snapshot's metadata**; a loaded PNG's
own value always wins at playback; individual snapshots can be re-edited later
with **Snapshots ▸ Edit…**, §6.18),

`MINDMAP_NO_SOUND=1` (silent `AudioBus` — ambient/SFX trigger actions §6.20
no-op entirely; the CI default).

Local-AI environment variables (video distill, §6.14): `MINDMAP_OLLAMA_URL`
(chat/distill server, default `http://127.0.0.1:11434`), `MINDMAP_OLLAMA_TIMEOUT`
(seconds per request, default 600), `MINDMAP_FFMPEG=path` (override ffmpeg
discovery), and the ASR backend selectors `MINDMAP_ASR_BACKEND`
(`auto|ollama|openai-compat|faster-whisper`), `MINDMAP_ASR_URL` /
`MINDMAP_ASR_KEY` / `MINDMAP_ASR_MODEL` (OpenAI-compatible endpoint) and
`MINDMAP_FW_MODEL` / `MINDMAP_FW_DEVICE` / `MINDMAP_FW_COMPUTE`
(local faster-whisper). For the double-click video jump: `MINDMAP_PLAYER`
(path or command to a seekable player; else mpv → vlc → ffplay are discovered).

When a scene file is given on the command line, the default boot map is never
built; the file streams in through a floating **progress wheel** instead, and a
failed load falls back to the default map.

### Distribution build — MindMapApp.exe (and Linux / macOS binaries)

(`packaging/mindmapapp.spec` + `packaging/launcher.py`, build with
`.\scripts\build_exe.ps1` — 2026-12-12 addition; cross-platform specs + CI
pipeline — 2026-12-22, §1)

`build_exe.ps1` regenerates the app icon (`scripts\make_icon.py`), runs
PyInstaller **onefile** (`console=False`, versioned metadata, `packaging\version.txt`),
copies the `assets/` demo GLBs **next to the exe** (plain data, replaceable
without rebuilding), adds a short `README-DISTRIBUTION.txt` and zips everything
to `dist\MindMapApp-<version>-win64.zip`. `assets\splats` (multi-GB capture
corpus) and `assets\tmp` (scratch) are **never** staged or zipped — the repo
folder is the only copy — and a guard aborts the build if a splats copy ever
leaks into staging. **QtMultimedia is deliberately bundled** — the snapshot video
replay (§6.18) and game audio (§6.20) import it lazily, and excluding it made
the packaged exe freeze on F8 (2026-12-23; `--check` now verifies it); the
`multimedia` Qt plugins (FFmpeg backend) ride along via the PyInstaller
PySide6 hooks. Other unused Qt modules (WebEngine, Pdf, QML/Quick,
Network…) are excluded so the exe stays lean. `-SkipAssets` builds
without the demo models.

On another Windows 10/11 desktop the zip is all that is needed — no Python, no
venv — but the machine still needs a GPU driver with **OpenGL 3.3 Core** (the
floor; the app requests 4.3 Core and gets the best available, so splat
captures fall back to the CPU sorter below 4.3 — same requirement as running
from source). The exe accepts the identical CLI above
(`MindMapApp.exe scene.json`, `--check`, `--export-html`, …). Notes: the first
launch after copy is slower (onefile unpacks to `%TEMP%` each start), and
unsigned-exe warnings (SmartScreen / antivirus) are expected — see §13. In a
frozen build the image-attachment library defaults to `assets\images` **beside
the exe**, and File ▸ Load Scene starts in the home folder (no test corpus
next to the exe).

**Linux & macOS builds (2026-12-22, §1)** — the same spec is now platform-aware;
PyInstaller cannot cross-compile, so each OS builds on its own runner (or box):

| Target | Script | Output | Notes |
|---|---|---|---|
| Linux | `scripts/build_linux.sh` (`SKIP_ASSETS=1` to omit GLBs) | `dist/MindMapApp-<ver>-linux-<arch>.zip` | onefile binary + `assets/` beside it; needs glibc ≥ build host, the `xcb` Qt libs **plus `libva2 libva-drm2 libpulse0`** for video replay/game audio — all listed in the bundled README |
| macOS (Apple Silicon) | `scripts/build_mac.sh` | `dist/MindMapApp-<ver>-macos-<arch>.zip` | a real **`MindMapApp.app` bundle** (ad-hoc `codesign`), `assets/` beside the bundle; other Macs need right-click ▸ Open once |

The spec picks `.ico`+version metadata on Windows, the regenerated
`packaging/MindMapApp.png` (PyInstaller converts it to `.icns`) inside a
`BUNDLE(...)` on macOS, and plain onefile elsewhere; `make_icon.py` now writes
the png next to the ico. `mindmap.images.images_dir()` in a frozen macOS build
resolves to `assets/images` **beside the .app** (the exe itself lives in
`Contents/MacOS`). All CLI modes (`--check`, `--screenshot`, `--export-html`,
scene.json arg) work identically on every OS.

**CI pipeline — `.github/workflows/release.yml` (2026-12-22)** — the Actions ▸
"Run workflow" button (or pushing a `v*` tag) builds **all three OSes** (public
repo ⇒ GitHub-hosted runners, incl. macOS, cost nothing). Per leg: venv →
PyInstaller → `pytest -m "not gpu and not slow"` → frozen binary `--check` →
headless `--export-html` smoke → **UI-launch proof**: the frozen binary boots a
real Qt window and writes `--screenshot shot.png`, sanity-checked by
`scripts/verify_shot.py` (rejects missing/tiny/flat/black frames). On Linux the
screenshot runs under Xvfb (`QT_QPA_PLATFORM=xcb`, Mesa software GL); on macOS
in the runner's live WindowServer session. The Linux leg additionally installs
**`libva2 libva-drm2 libpulse0`** and runs a **"Qt runtime deps (linux)"** gate
right after the venv (added 2026-12-25 after run #8, tag `v0.1.1`): Qt's bundled
FFmpeg links those three, so without them `import PySide6.QtMultimedia` raises
`ImportError: libva-drm.so.2 …` and takes the audio/video-overlay tests **and**
the frozen `--check` down with it; the gate now names the unresolved soname
instead of leaving a test cascade to explain it. The Windows leg skips the screenshot
step (runners have no OpenGL-3.3 GPU) — check visually on a real desktop. `zip +
shot.png + export.html` upload as artifacts; a tag additionally publishes a
GitHub Release with the three zips and screenshots. Tick **ship_assets** in the
dispatch form to bundle the demo GLBs into the zips (off by default; a CI zip
carries the five **committed** corpus GLBs — the extra local demo models and
`assets/images/` are deliberately never pushed, so they ship only from
builds made on this machine). Re-publishing a fixed Linux build means a **new
tag** (or a moved one): a tag push always replays the workflow exactly as
committed on that tag, so *Re-run failed jobs* cannot pick up a workflow fix
made afterwards on `main`. Full setup/pending/troubleshooting handbook:
**`docs/CI.md`**.

**Game-mode shipping — `DEPLOY_GAME_MODE` (2026-12-25, §6.22)** — a packaged
viewer build needs no launch flags: flip `DEPLOY_GAME_MODE = True` in
`src/mindmap/deploy.py` **before running the build**, and every exe/app boots
in GAME MODE (banner hidden, only File ▸ Load Scene… / Exit, edits locked). It
is a plain compiled-in constant — deliberately not an env var or config key,
since the compile/deploy environment is not controllable. `--game` still forces
the mode on any build (including the editor one), and a flag-less editor build
is unaffected when the constant stays `False`. Since 2026-12-26 the mode is
NOT confined to such boots: a normal (flag-less) editor launch can flip into
GAME MODE and back at runtime via **F6** / File ▸ Game Mode (§6.22) — a
switch the permanent `--game` build deliberately does not offer.

**On-demand remote desktop — `scripts/verify_runpod.ps1` (2026-12-22)** — when
you want to *click* the Linux build rather than trust a screenshot: flashes a
cheap RunPod Secure GPU pod (default RTX A5000, ~$0.27/h, billed per second),
installs Xvfb + x11vnc + noVNC, downloads the latest release zip (or
`-AppUrl <zip>`), boots the app under a real NVIDIA GL context, and prints a
browser **desktop URL** (`https://<pod>-6080.proxy.runpod.net/vnc.html` +
password) plus an evidence folder URL (`boot.png`, `check.log`). `stop -PodId
<id>` terminates it; nothing persists (no volume). Needs `RUNPOD_API_KEY` and
a few dollars of credit. The proxy URLs are public-but-obscure — VNC is
passworded, the evidence folder is not — and idle proxy connections drop after
~100 s (just reconnect). First all-green run 2026-12-22: UI-launch frames from
CI live in `docs/captures/2026-12-22_ci_linux_xvfb.png` and
`docs/captures/2026-12-22_ci_macos_m1.png`.

---

## 2. Window & UI surfaces

(`src/mindmap/app/window.py`, `menubar.py`, `dialogs.py`, `slides.py`, `loading.py`, `scenenav.py`, `scenefile.py`, `header.py`, `fit.py`)

- **Title bar**: "MindMap Example", default size 1280×760; all window chrome is
  painted by the config-driven theme (see "Electron-style theming" below).
- **Header quick-action strip** (top of window):
  | Button | What it does |
  |---|---|
  | ‹ Back / ⌂ / Forward › (pill buttons, left end) | Walk the linked scene-file history (§6.11). They replaced the old "MindMap Example" title label — the native window title still shows it. Back/Forward disabled when there is nothing on that side; ⌂ disabled while already home. Tooltips name the target file |
  | SHADOW TOGGLE | Turns the SAO ambient-occlusion post-process on/off |
  | ADD TOPIC | Opens the Add-Topic modal |
  | ADD 3D | Multi-file picker to import GLB models and Gaussian splat captures (`.glb` `.ply` `.splat`) |
  | IMPORT VIDEO | Turn a video/audio file into a brand-new mind map — reusing a matching `.vtt`/`.srt` caption file when present, otherwise transcribing with a local model (§6.14) |
  | IMAGES | Opens the standalone Image Gallery window (§6.12); if the current topic/asset selection owns images, the gallery opens pre-filtered to it |
  | SAVE | Save scene → `scene.json` file dialog |
  | LOAD | Load scene → file dialog (opens to the web corpus folder) |
  | OUTLINER | Toggles the Scene Outliner window (§2, "Scene Outliner") |
  | ATTRIBUTES | Toggles the Attribute Editor dock (§2, "Attribute Editor") |

  In **GAME MODE** (`--game` / `DEPLOY_GAME_MODE`, or the runtime **F6**
  switch, §6.22) the whole banner is hidden — a permanent `--game` boot never
  shows it again, not even through the F12 fullscreen round-trip (fullscreen
  only restores chrome that was visible on entry); a runtime flip back to the
  editor restores it.
- **Native menu bar** (replaces the web app's blue floating-button rail, D25):
  - **File**: Save Scene… `Ctrl+S` · **Update Scene** `Ctrl+U` (overwrite the current file, archiving the old copy in `.versions/`, §10) · Load Scene… `Ctrl+O` · Go Back `Alt+Left` / Scene Home `Alt+Home` / Go Forward `Alt+Right` (§6.11) · Add 3D Assets… `Ctrl+I` (GLB + splats, §7) · **Import Video → Mind Map…** `Ctrl+Shift+V` (§6.14) · **Save Viewport Snapshot…** `F9` / **Load Snapshot + Play Video…** `F8` (§6.18) · **Load Image Plane…** (§6.19) · **Export HTML Viewer…** `Ctrl+Shift+H` (§6.13) · **Game Mode** `F6` (checkable player/editor switch — only on a normal boot, §6.22) · Exit `Ctrl+Q`
  - **Edit**: Undo `Ctrl+Z` · Redo `Ctrl+Shift+Z` · Add Topic… `Ctrl+T` · Duplicate `Ctrl+D` · Delete · **Lock Selected** `Ctrl+K` (selection lock — topics/GLB/splats/zones skip viewport clicks but stay outliner-selectable, §6.23) · **Frame Selection** `Ctrl+F` (`f`, §8) · Focus Selection (legacy, no key — §13) · **Re-Arrange Map** `Ctrl+R` (by video time) / **scene order** `Ctrl+Shift+R` (§6.15) · **Re-Arrange Map Tuning…** (spring-knob popup, §6.15) · **Image Plane…** (plane manager — opacity / visibility / replace / remove, §6.19) · **Scene Triggers…** (rule authoring dialog + live zone preview + condition rows + click rules, §6.20/§6.20b) · Edit Text · Topic Color · **Attach Images…** `Ctrl+Shift+I` (`i`) (§6.12) · **Sub-Scene (open/create)** `Ctrl+Shift+O` (§6.10) · **Jump to Video Point** `Ctrl+Shift+B` (`v`) (§6.14)
  - **Camera** (added 2026-12-26 — the clipping dialog moved here from Edit and Black Fog from View; everything on this menu **persists with the scene**, §6.16/§9): **Camera Clipping Planes…** (modeless near/far + focal-length sliders, §6.16) · **Black Fog** `Ctrl+B` (checkable depth-fog gate, §9) · **Fog Settings…** (modeless fog colour / density / falloff / opacity / min-max distance shaping, §9)
  - **Snapshots**: **Edit…** (added 2026-12-24) — popup that changes the **fade-in / fade-out** of a snapshot's video overlay: pick a snapshot PNG, set both durations, OK rewrites them into the PNG's metadata; a checkbox can also remember the pair as the values embedded by future `F9` captures (§6.18)
  - **Transform**: Translate/Rotate/Scale gizmo · **Pure Select (hide gizmo)** `q` (checkable, 2026-12-19) · Local/World space toggle `Ctrl+Shift+Q` · Gizmo Bigger `Ctrl++` · Gizmo Smaller `Ctrl+-` · Gizmo Size Reset `Ctrl+0`

  - **View** (checkable, kept in sync with keyboard state): Camera Home `Ctrl+H` · **Fullscreen Viewport** `F12` (§2) · Show Link Helpers `Ctrl+L` · Select/Edit Mode `Ctrl+E` · Screen-Space Panning `Ctrl+Shift+S` · **Free Zoom** (§8) · Shadow Toggle (SAO) `Ctrl+A` · **Splat Detail ▸ Full / Balanced / Fast / Adaptive 60 / Adaptive 120** radio (§7.1) · **Max Splat LOD ▸ No cap / L1…L6** radio — finest level loaded (§7.1a; the boot CLI `--lod N` preselects it, §1) · **Image Gallery…** `Ctrl+Shift+G` (§6.12) · **Scene Outliner** `Ctrl+G` (the checkmark mirrors the window state — closing it from its own title bar unticks it too) · **Attribute Editor** `Ctrl+M` (§2 — same checkmark-mirroring toggle-view action)
  - **Help**: Mouse && Shortcuts… — a controls sheet **generated live from the keymap**, so it can never drift from actual bindings; it is a scrollable dialog (screenshots: it stays fully on-screen even at the 48px font ceiling, §2 screen-fit). · **Theme Editor…** — the live theme dialog (see "Electron-style theming"): mode/accent/font controls that restyle the whole running app as you touch them, with explicit **Save to config** / **Revert** (added 2026-12-26). · **Reload Theme (config)** — re-reads `config/mindmap.json` (`ui.*`) and restyles every open window in place (added 2026-12-26, see "Electron-style theming").
- **Electron-style theming — one stylesheet, every surface (2026-12-26)**
  (`app/theme.py` + `app/theme_qss.py` + `app/ui_surfaces.py`):
  the old scattered QSS strings (HEADER_QSS, NAV_QSS, PANEL_BG, BTN_QSS,
  OUTLINER_QSS, ATTR_EDITOR_QSS, GALLERY_QSS) are retired into **ONE
  application-wide stylesheet** built from a single palette, so the shell,
  every dialog, pop-up and dock share the same theme by construction:
  - **Config** (`ui` section of `config/mindmap.json`): `ui.theme`
    `"dark"|"light"` (default dark), `ui.accent` any `#rrggbb` (default
    `#2f7bff`), `ui.font_family` (default Segoe UI; empty = platform default)
    and `ui.font_px` **9–48** (default 13) — the font knob: every text size,
    control height and padding in the sheet scales off it, and the app font is
    set from it too, so raising `font_px` grows the whole UI proportionally.
    The sliding overlay panels (colour/text/tone) re-scale their sizes and
    slide endpoints with it too (`PANEL_DESIGN` in `app/slides.py`; live on
    every theme reload), so even the 48px ceiling never clips a panel.
    Invalid values abort startup with a clear message; env
    `MINDMAP_THEME/MINDMAP_ACCENT/MINDMAP_FONT_PX/MINDMAP_FONT_FAMILY`
    override for one run (§1). Apply edits live via
    **Help ▸ Theme Editor…** (the no-file-edits-needed dialog: dark/light
    radios, accent preset chips + custom `QColorDialog` swatch, font-family
    combo and a 9–48 px size slider — every change restyles the ENTIRE running
    app immediately, the dialog itself included; nothing reaches the config
    file until **Save to config**, closing unsaved **reverts**, and a corrupt
    config file is refused, never clobbered) or
    **Help ▸ Reload Theme (config)** after a manual edit — no restart.
  - **Look**: rounded 6px controls, hairline borders, soft accent washes on
    hover with solid accent selection, overlay-style thin scrollbars, padded
    rounded menus, flat toolbar buttons in the header, and accent-tinted
    sliders/spins/checks — an Electron/VS-Code feel in both modes. The accent
    drives selection, focus rings, hover ink, nav pills and the progress-ring
    gradient; `on-accent` text auto-flips to dark ink on a bright accent.
  - **Screen-fit (2026-12-26 overflow fix, `app/fit.py`)**: at large
    `font_px` nothing may grow past the display. A qApp event filter
    (installed by `theme.apply`) fits every QDialog on Show: too-tall/wide
    dialogs re-host their layout once into an internal, invisibly-painted
    `QScrollArea` (same palette colour as the dialog, never `transparent` —
    see §13) and open capped to the screen (the Help sheet, Trigger and
    Video-import editors…); `QMessageBox`/`QInputDialog` can't be re-hosted
    (Qt's custom layouts drop the moved items), so their tall label is
    height-capped and the box size/move-clamped instead — the Help controls
    sheet became a proper scrollable `QTextBrowser` dialog for exactly this
    reason. The sliding panels clamp to the viewport (`PANEL_DESIGN` scale +
    clamp, `app/slides.py`), the progress-wheel card scales and clamps inside
    it (`loading.py`), floated dock spawns clamp to the screen, and the
    gallery opts into clamp-only via `_fitClamp` (it manages fullscreen
    chrome itself). Menus, tooltips and the viewport are untouched.
  - **Header toolbar overflow (`app/header.py`, 2026-12-26)**: the header's
    twelve buttons (nav pills + quick actions) live in a horizontal-only
    `QScrollArea` (`#headerScroll`). At a high `ui.font_px` the old
    straight-in-a-box layout stacked the whole window's MINIMUM width past
    the screen (Windows `QWindowsWindow::setGeometry: Unable to set geometry
    … minimum size` on a 1920 display), and opening the outliner + attribute
    editor made it worse. Now a wide window looks identical (stretch pins the
    actions right; the app sheet themes them through the scroller), a
    cramped one gets the slim themed horizontal scrollbar inside the strip,
    and the shell's minimum stays screen-safe. The dock footer / selection-
    name labels use an ignorable horizontal policy so long text clips rather
    than shoving the dock (and window) minimum wide too.
  - **Manifest** (`app/ui_surfaces.py`): the authoritative table of all
    pop-ups, dialogs, dockable widgets, overlay panels and chrome (34 entries:
    ColorPanel/TextPanel/TonePanel sliding cards, AddTopic/AssetImport/
    AttachImages/EntityMeta/Trigger/VideoImport/SnapshotFade dialogs,
    modeless Clipping/Fog-Settings/Re-Arrange-Tuning/ImagePlane dialogs, Outliner +
    Attribute Editor docks, the Gallery window, the progress wheel, menus,
    header pills, status bar, and the documented exemptions — native
    QFileDialog, the GL OSD, QColorDialog internals). Every entry names the
    stylesheet section that paints it;
    `tests/unit/test_theme_manifest.py` fails if a new QDialog/QDockWidget
    appears without a manifest row, and `tests/unit/test_theme.py` pins the
    palette/scaling/validation. Only two paints stay per-widget on purpose:
    the live colour swatches (fill = the chosen scene colour) and
    scene/GL colours (fog, topics) which are data, not chrome.
- **Status bar**: every action reports there (selections, edits, imports, undo state).
- **Fullscreen viewport mode (`F12`)** (`app/fullscreen.py`, 2026-12-14): F12
  — or **View ▸ Fullscreen Viewport** — fills the whole display with the GL
  viewport alone: the menu bar, header quick-action strip, status bar and the
  Scene Outliner / Attribute Editor docks are hidden for the duration (whatever was open is recorded
  and restored on exit; a maximized window returns to maximized). **Esc** (or
  F12 again) leaves it. `F12`/`Esc` are the only keymap rows exempt from the
  "suppressed while a popup is open" guard, so fullscreen is always
  escapable — with focus inside the text popup, Esc closes the popup first
  and the next Esc exits fullscreen. Scene state and the sliding popups are
  untouched (the panels are viewport children and ride along).
  **Borderless, detection-proofed** (colour-flip fix, 2026-12-15): the mode is
  a frameless, always-on-top window in Qt's NORMAL window state covering the
  monitor **minus one bottom pixel row**. `showFullScreen()` is deliberately
  not used: three separate triggers can make a GPU/DWM stack renegotiate the
  HDMI signal and flip an HDR-capable TV's colour mode — (1) the native
  fullscreen window state, (2) the platform-window *recreation* that
  `setWindowFlags()` performs on a visible window (this one survived the
  first fix and is why it initially appeared not to work), and (3) the
  driver's *geometric* fullscreen detection (top-most window covering the
  monitor exactly → MPO hardware-overlay promotion → signal re-handshake).
  The default Windows backend defeats all three: same HWND with
  `WS_CAPTION`/`WS_THICKFRAME` stripped via `SetWindowLongW` (no recreation),
  `SetWindowPos` to the monitor rect **minus a 1px inset**, and a
  `DWMWA_MPO_PREFERENCE = NEVER` window attribute around the mode (best
  effort on older Windows builds). Exit restores style + `GetWindowPlacement`
  (normal rect or maximized — since 2026-12-22 the win32 path records the
  maximized state BEFORE its `showNormal()`; before that it read placement
  afterwards and silently dropped maximized, which the F9 snapshot/replay dance
  exposed as "window reset to its default size"). Bonus: the Qt-side
  `QWindowsWindow::setGeometry: Unable to set geometry … margins` warning
  came from the recreation path's frame negotiation and cannot occur here.
  Note: an automatic "switch HDR back" safety net is not possible on affected
  machines — this box's `QueryDisplayConfig` fails with ERROR_INVALID_PARAMETER
  even from clean C# P/Invoke, so the app cannot read/write per-target HDR
  state; manual recovery is **Win+A → HDR tile** if a flip ever still lands.
  Knobs: `MINDMAP_FS_INSET=0` (full coverage — re-arms detection, only if the
  1px sliver bothers you), `MINDMAP_FS_MPO=0` (skip the DWM attribute),
  `MINDMAP_FS_QT=1` (Qt-flags borderless; used on non-Windows/offscreen),
  `MINDMAP_FS_NATIVE=1` (legacy native fullscreen).
- **Sliding overlay panels** (over the viewport, slide-in animation like the web popups):
  - **ColorPanel** — Light / Text / Box rows + Apply/Cancel (§6.4); the Box
    row is hidden for GLB / splat assets — they grade via the **Tone popup** `b` (§6.4b).
  - **TextPanel** — label editor with transform sliders (§6.6).
- **ProgressOverlay**: floating animated wheel during scene loads **and the
  video → map distill** (§6.14), with staged labels ("Decoding scene data" →
  "Building N topics" → "Restoring skyline" → "Queueing N 3D assets" →
  "Scene built"; video import: "Loading subtitles" **or** "Extracting audio" →
  "Transcribing" → "Distilling topics" → "Laying out the map" →
  "Writing scene.json").
  After the topics are built the wheel tracks the **3D asset files** (GLB and
  splat): the title reads "Loading splat assets" (or "Loading 3D assets" when
  the scene mixes kinds), the summary line reads "N of M loaded · K left" (plus
  "· F failed"), and the card lists each file with its own bar and status —
  `NN%` while a splat decodes (byte progress), `queued`, `done`, or `failed`.
  Pending files lead the list; up to 5 rows show, then "+N more". The ring
  follows the overall fraction. Only a load that makes no progress for 90 s is
  abandoned; a slow big capture keeps the wheel up until it finishes.
  The wheel now really animates through an open: the build never runs a
  multi-second step, and the 3D **text labels stream in over the following
  frames** after "Scene ready" (≈1 label per paint, §10 LOAD) instead of being
  built for every topic inside one blocking paintGL — opening a 110-topic
  scene used to freeze the whole UI for ~40 s there, twice. Frame grabs
  (`--screenshot`, perf shots) still build every label in one go, so captured
  images never miss text.
- **Drag & drop**: drop `.glb`/`.ply`/`.splat` files anywhere on the window to import them (§7); drop a **video/audio** file (mp4/mkv/mov/webm/…, wav/mp3/…) to start the Video → Mind Map import (§6.14); drop **image** files (png/jpg/jpeg/gif/bmp/webp/tif) to attach them to the selected topic/asset with tags (§6.12).
- **Image Gallery** (`app/gallery.py`) — the standalone picture viewer; full
  description in §6.12. Opened via the IMAGES header button or
  **View ▸ Image Gallery…** `Ctrl+Shift+G`; it is a separate top-level window
  (like the floated outliner), so it can be dragged onto a second screen and
  maximized; the gallery keys are local to that window and never reach the
  viewport keymap.
- **Scene Outliner** (`app/outliner.py`) — a slim element tree of the open scene:
  - Open via the **OUTLINER** header button or **View ▸ Scene Outliner `Ctrl+G`**.
    The first open **spawns it as its own window** beside the main window's top
    right. Drag its title bar back over the main window to **dock** it into the
    right side (resizable via the splitter); drag it out again to re-float.
    While floating the frame carries minimize + maximize buttons, so the
    outliner can be **maximized into a dedicated outline screen**.
  - **Five columns — `[tree] | Icon | Label | Type | Time`** (visible header,
    alternating rows, every section user-resizable; drag any header edge and
    the last column absorbs leftover width). Column 0 is the native tree
    branch column (expand arrows, indentation). The **Icon column** paints a
    fixed-width glyph line — perfectly aligned at any nesting depth — via an
    item delegate (`outline_view.py`) that draws the 16px pixmap directly:
    **blue dot** = topic, **teal ring** = owns a sub-scene portal (`o`, §6.10),
    **green wire cube** = GLB asset, **purple diamond** = Gaussian splat,
    **grey bars** = skyline cluster, **small square** = one skyline cube,
    **amber framed picture** = imagePlane (§6.19), **cyan dashed
    box** = a scene trigger zone (§6.20); an entity hidden with `h` (§6.21)
    shows the same glyph **faded under a diagonal slash** — the Icon column
    alone tells visible from hidden, at any nesting depth. The
    Type column spells the same out (`Topic` / `Sub-scene` / `GLB` / `Splat` /
    `Skyline` / `Cube` / `Image Plane` / `Zone`); the Time column carries a seekable video-distill
    topic's orange `▶ mm:ss` (§6.14).
  - **Rows that have children ride a shaded background band** — group headers,
    topics with linked children, and populated skyline clusters read as
    containers even while collapsed.
  - Groups: **TOPICS** — nested along the link direction (parent → children),
    so linked topics break down as child rows under their parent's root item,
    exactly like the mind map actually is; hidden topics ride the same
    `· hidden` suffix + muted styling as assets (§6.21), and a Ctrl+K
    `· locked` suffix marks the selection-locked rows §6.23 without muting
    them (they stay selectable);
    **3D ASSETS** — one row per model (GLB or splat capture), with `· loading` / `· failed` /
    `· hidden` / `· locked` state suffixes; **CAMERA** — the scene's single imagePlane (a
    framed-picture row named by its PNG, muted while hidden; §6.19) rides under
    it as the camera's child; **TRIGGERS** — one `Zone` row per zone rule
    (§6.20; italic while disabled, `· locked` when Ctrl+K-locked (§6.23 — the flag rides
the plain rule dict), tooltip shows uid / bbox / dwell — selecting
    the row attaches the transform gizmo so `w`/`r` move and resize the box
    live), and a
    cluster lists its cubes lazily when expanded (a 1500-cube skyline costs
    nothing until opened).
  - **Row naming rule:** the text assigned to the entity wins — the topic /
    asset `message` ("Characters", "Cemetery Plot"); entities with no assigned
    text fall back to *type + scene ordinal*: `Topic 3`, `Asset 2`, `Cube 117`.
  - Two-way selection: **click a row** = the same select path a 3D pick uses
    (gizmo + outline attach identically), **double-click / Enter** flies the
    camera to it, and any viewport selection highlights the row (a collapsed
    cluster highlights the cluster instead). The tree tracks renames, adds,
    deletes, imports, loads, sub-scene portals, splat/GLB kind changes and
    undo/redo through a 300 ms scene-signature
    poll that only runs while the window is visible.
  - **Keyboard-safe focus:** clicking a row leaves focus in the tree, but the
    tree hands every keypress to the app first — the viewport shortcuts
    (`w/e/r/q/s/f/l/c/t/m/h/o/d`, `Delete`, `[` `]`, `PageDown`/`PageUp`) fire while
    the outliner is focused, docked **or** floating (Ctrl-chords in a floating
    window are matched against the menu bar directly, since Qt scopes
    `WindowShortcut` actions to their own window). Keys the app doesn't claim
    stay with the tree: arrows navigate, Right expands a skyline cluster,
    Enter/Space activates.
- **Attribute Editor** (`app/attr_editor.py`, added 2026-12-24) — a dockable
  inspector for the **selected node**, opened via the **ATTRIBUTES** header
  button, **View ▸ Attribute Editor `Ctrl+M`**, or the same first-open
  float/dock dance as the outliner (shared creation/toggle glue now lives in
  `app/docks.py` for both docks; the editor inherits the outliner's
  `OutlinerDock` frame behaviour — min/max buttons floating, title-bar
  docking, spawn-beside-window on first open).
  - **Scroll area of attribute groups** — deliberately `QScrollArea`-based so
    future sections (colours, light, text, notes…) stack under the existing
    ones instead of crowding the panel. v1 shows **TRANSFORMS**: Position
    (X/Y/Z), Rotation (X/Y/Z **in degrees** — the scene stores radians) and
    Scale (X/Y/Z), plus a header naming the selection (assigned text wins, the
    outliner rule) and its kind.
  - Mirrors whatever the **gizmo is attached to**, so topics, GLB/splat
    assets, skyline cubes, zone boxes and link arrows all report through the
    same `pos/rot/scale` protocol (`render/sceneops.py` adapters). Rows the
    target's adapter **discards** are insensitive: rot/scale for link arrows,
    rot for zones (§6.20).
  - **Two-way and undo-safe:** typing/stepping a field writes live to the
    scene and repaints; the whole focus session is **one undo step** (an
    edit scope opens on focus-in/first step via `app/history.py`, so arrow
    spam collapses like a gizmo drag). A 150 ms poll mirrors gizmo drags,
    selection changes, undo restores and scene loads back into the fields —
    never stomping a field you are typing in. Wheel-scroll over a spinbox
    scrolls the panel instead of changing values.
  - **Never steals the viewport's keyboard** (viewport-first focus, 2026-12-24):
    the dock **opens without activating** (`WA_ShowWithoutActivating`) so
    toggling it mid-session leaves the 3D view focused; labels, the scroll
    area and the panel chrome are **un-focusable** and fields are
    click-to-edit. While a field IS focused, bare **letters** (`w/e/r/q/s/…`)
    and **Ctrl-chords** route to the app first — the exact keyboard-safe
    chain the outliner tree uses (`outline_view._trigger_menu_chord` +
    MainWindow forwarding) — so every shortcut keeps firing from inside the
    editor; digits, arrows, `+/-`, Backspace and Delete stay with the field.
    **Enter commits and releases focus** back so the next bare key is already
    the viewport's. Scrolling over a field scrolls the panel (wheel ignored).
  - **Dark through and through:** the QScrollArea's *content* widget needs its
    own stylesheet rule (`QWidget#attrBody`, dark `#14161a`) — `> QWidget`
    only reaches the scroll viewport, leaving the form backdrop native
    **white** (fixed 2026-12-24 after the "white panel" report). QSS gotcha
    recorded too: stylesheets take `/* */` comments only, not `#` lines.
  - Walk-mode input capture (`/`) treats its widgets like the outliner's:
    they never steal walker movement keys while a spin field is focused (§8).

---

## 3. Object types in the scene

| Type | What it is | Pickable? | Movable? | Delete? |
|---|---|---|---|---|
| **Topic** | Colored box + extruded beveled 3D text label + optional point light; hide/show with `h` (§6.21), selection lock with `Ctrl+K` (§6.23) | yes (ray→AABB; **no while hidden or locked**) | gizmo w/e/r | `Delete` (also removes its links); `d` duplicates |
| **Link** | Directed yellow CatmullRom curve (20 segments, +10 y mid-raise) with an arrow cone **snapped on the line at its midpoint** | yes — sphere raycast around the arrow (`Ctrl+L` must show it) | gizmo (translates the arrow; the curve re-bends to keep passing through it) | arrow selected → `Delete`; or delete an end topic; or undo (§5) |
| **Filler cube** | One of the 3×500 skyline towers (20×20 footprint, height 10–90, spec colors, unclamped) | yes | gizmo | `Delete`; `d` duplicates |
| **GLB asset** | Imported 3D model (textures, mipmaps, auto ground-seating) with optional light + text label; selection lock with `Ctrl+K` (§6.23) shares the same base flag as topics/splats/zones | yes (AABB; **no while locked**) | gizmo via transform adapter | `Delete`; `d` duplicates |
| **Image plane** | Maya-style PNG backdrop parented to the render camera (rotoscope alignment against an edited snapshot; §6.19) | **no — outliner row only** | no (camera-locked; opacity + visibility only) | `Delete` while its row is selected; undo restores |
| **Insertion marker** | XYZ axis helper, size 80, marks where the next topic/asset is placed; can float mid-air (`axis_marker_y` + `axis_marker_floats`) after a splat pivot — Add Topic then places AT the helper, height included | no | double-click ground to move (re-seats on the ground); Ctrl+click a splat (any mode) | — |
| **Ground** | Infinite grid plane (grid.jpg, repeat 2048×8192) | yes (as "no object") | — | — |

Lighting: two directional lights (pure blue + 0x002288, intensity 3), ambient
0x555555, a grey point light at (0,200,200), plus one point light per topic
(colored, intensity 10, offset +130y −50z). Fog: exponential², black, density
0.002. Default camera: fov 60, position (0,200,−400).

---

## 4. Selection

(`viewport.py` mouse handlers, `viewport_pick.py`)

- **Left-click** (edit mode ON): raycast pick — nearest hit among topics,
  filler cubes, ready assets and **link arrow anchors** (sphere around the
  curve anchor, radius `TOPIC.arrow_pick_radius` + distance slack) becomes the
  selection (the *active* pick); every selected object is highlighted with a
  Blender-style **stroke around its silhouette** — the selection is rendered
  solid into a 2-channel mask and the post chain strokes the mask's edge with
  a constant ~3 px border (§9) — and the transform gizmo attaches. Boxes
  (topics/cubes) and GLB assets share this one mechanism, so an asset's
  internal parts produce ONE clean border with no lines across the surface.
  Only **link arrows** still get the small yellow wire box (their tiny cones
  would read as a blob). Clicking empty ground deselects.
- **Splat overlap rule** (2026-12-20): a splat asset's pick box is only the
  coarse robust AABB around a point cloud, so pure nearest-hit made every
  topic/GLB asset **intersecting a splat cluster** unclickable — the box's
  front face always won. A splat box now only claims the click when it
  *fully occludes* the nearest other hit (that hit lies behind the box's
  exit plane). A topic embedded in the cluster — or a GLB asset inside it —
  selects normally; clicking the cluster where nothing else is hit still
  selects the splat, as does a cluster genuinely in front; GLB-vs-topic and
  the other nearest orderings are unchanged. Mirrored in the exported
  viewer (`mm-pick.js`).
- **Splat in front of a splat** (2026-12-25): a click selects the splat asset
  that is actually **visible under the cursor** (within 8 px), so an object
  capture floating inside an environment capture is selectable even with the
  eye inside the environment's box (before, the environment always won). If
  both show there, the smaller asset wins; clicking through a gap in a
  splat selects the topic/GLB seen behind it. Where no Gaussian is hit, a
  smaller box beats the bigger one it overlaps. To select the environment,
  click it anywhere outside the object. **Click the same spot again** (view
  unchanged) to step to the next splat asset underneath — the way to reach one
  buried in or hidden behind another capture. The exported viewer picks the
  front-most splat surface and has no click-again stepping.
- **Shift + left-click**: multi-select, buffered to the **last two** picks —
  this is the ingredient for link creation (§5). The shift-clicked pick ALSO
  becomes the active selection: the gizmo moves to it, its outline goes bright
  and the outliner row follows, while any other buffered pick keeps a dimmer
  outline (before 2026-12-09 a shift-click changed nothing in the viewport).
  Link arrows are ignored by `l` (it needs two topics).
- **Double-click object**: selects it and flies the camera to its bounding-box
  top-center (1500 ms tween, pose recorded). **Double-click a dragged link
  arrow instead**: releases its anchor back to the live midpoint (one undo
  step, §5).
- **Double-click ground**: moves the insertion marker there and flies the
  camera — the next Add Topic / GLB import places at the marker. This also
  re-seats a helper that a splat pivot had floated mid-air (`axis_marker_y`
  returns to the ground line).
- **Ctrl + left-click a splat (walk mode only)**: picks the ONE Gaussian face
  under the cursor instead of the splat asset's AABB — nearest ray-vs-centre
  hit across every visible splat capture and SOG bundle chunk (§7.1, §8). The
  insertion helper floats to that world point and the walk exit pivots there;
  the next **Add Topic** spawns *at* the floated helper (height included, §6.1).
  **Ctrl + double-click** additionally turns the walker to face the point *and*
  walks to it (any movement key or look-drag takes back control). Misses fall
  through to the normal selection above.
- **Locked entities** (§6.23): a topic / GLB asset / splat asset with
  `locked = true` is skipped by the whole ray-pick — single click, Shift
  multi-select and double-click all fall through to whatever is behind it, and
  a locked splat also leaves the splat-occlusion/click-cycle pool, so entities
  embedded in it stay reachable. The outliner row remains selectable (and is
  the re-unlock route: select the row, press `Ctrl+K` again).
- **Outliner rows** (§2): click = select through the same pick-apply path,
  double-click / Enter = select + **frame** (§8; since 2026-12-23 the row uses
  the exact fit-to-viewport move, not the old fixed-offset fly). The highlighted row always mirrors
  the current selection. **ImagePlane rows are the exception** (§6.19): they
  are the plane's ONLY selectable surface (viewport picks never see it);
  selecting it detaches the gizmo and double-click does not fly the camera.
- Selection state is captured/restored by undo/redo.

---

## 5. Creating and destroying links

(`viewport_actions.py: light_or_link()`, `delete_selected()`, `release_link_arrow()`,
`viewport_pick.py` arrow picking, `history.py`)

A **link is a directed edge** `{"a": parent, "b": child, "helper": …}` stored on
the topic list and rendered as a yellow curved line with an arrow cone. The
optional `helper` triple is the link's **anchor**: the world point the arrow
sits at *and* the control point the curve bends through — the arrow is the
line's functional midpoint, not decoration.

### Create

1. Make sure edit/select mode is on (`s`, if you turned it off).
2. **Shift+click the first topic** (this will be the link's start/parent).
3. **Shift+click the second topic** (the end/child — the arrow points here).
4. Press **`l`**.

Status bar confirms `link created <a> <-> <b>`. Rules:

- Both entries must be **topics**; picking two cubes/assets returns
  `link failed: not both topics` and nothing happens.
- Exactly one selected **topic** (or asset) instead makes `l` toggle its
  **point light** — the key is deliberately arity-based.
- The multi-select buffer holds only the last two picks, so `Shift+click A →
  Shift+click B → l` is the whole recipe (B ends up the *active* outline);
  selection is cleared after linking.
- Creating a link is one **undo step** — `Ctrl+Z` removes it again.

### The draggable arrow (anchor)

- **Unpinned (default)**: `helper` is absent/None — the curve uses the web
  control (chord midpoint + 10 y) and the arrow sits **on the curve** at its
  midpoint (chord + 5 y), so it visually follows its topics while you drag them.
- **Click the arrow** (edit mode): it becomes the selection — a yellow wire
  box appears around it and the gizmo attaches **on the line at the arrow**.
- **Drag any gizmo handle** (translate modes; works in `w`, and the plane
  squares): the anchor follows the cursor 1:1, the app converts it to the
  underlying curve control (`C = 2M − chord-mid`), the line re-bends so its
  **midpoint stays exactly under the arrow**, and the arrow turns **orange**
  (`TOPIC.arrow_pinned_color`) to show it is anchored. The whole gesture is
  one undo step. Arrow and curve are two views of one anchor: they never
  drift apart — if the topics afterwards move, the anchored arrow slides with
  the curve, keeping the same relationship to the line.
- **Double-click the orange arrow** releases it back to the auto midpoint
  (`release_link_arrow`, one undo step).
- Rotate/scale gizmo modes (`e`/`r`) on a selected arrow are inert no-ops —
  the arrow has no orientation of its own; it aims along the curve.

### Destroy

Links go away in four ways:

1. **Select the arrow and press `Delete`** (or Edit menu) — the whole link
   (curve + anchor) is removed in one undo step.
2. **Delete either end topic** — every link whose `a` or `b` matches the
   removed topic's uid is pruned at the same time (`delete_selected()` filters
   `self.links`), so no dangling arrows or curves are left.
3. **Undo** the creation (`Ctrl+Z`) — undo snapshots include the full link list
   (with pinned helpers) and restore an arrow selection too.
4. **Load a different scene**, which replaces `links` wholesale.

### Related link features

- **Show/hide arrow cones**: View → Show Link Helpers (`Ctrl+L`)
  (`toggle_link_helpers`) — hides all link helper arrows without touching the
  link data; hidden arrows are also **not pickable** (nothing invisible is
  grabbable).
- **Live follow**: dragging a topic with the gizmo rebuilds its link curves
  every frame (`_rebuild_dynamic` on each drag move); unpinned arrows follow,
  pinned ones hold.
- **Graph navigation**: `PageDown`/`PageUp` tour the selected topic's linked
  neighbours (fly-to each, wrapping) — see §8.
- **Persistence**: links save **only on the start topic** as
  `{parent, child, helperPosition}` — byte-compatible with the web app's
  `scene.json` (`io/scene_json.py`). A dragged (pinned) arrow's position is
  what `helperPosition` stores; a file whose link lacks the field decodes to
  the auto midpoint, and saving fills in the computed one.

---

## 6. Editing functionality

### 6.1 Add Topic

`ADD TOPIC` button / Edit menu / (web path) — modal with the original's exact
fields: Title, Color (default white here; web default #000000), "Add Light?"
checkbox (default on), Light Intensity slider 1–10 (**collected but unused** —
a faithfully replicated web quirk, spec §3.3). The topic spawns at
(0, 70, 0) with scale (50,100,50); x/z of 0 are replaced by the insertion
marker position (spec §7.5 quirk), so double-click ground first to aim.
When the helper is **floated mid-air** onto a splat face (walk-mode splat
pivot, §3) the height follows it too — the topic lands exactly where the axis
helper is (`place_at_marker`, sceneops) — and re-seating the marker on the
ground restores the default y = 70.

### 6.2 Delete

`Delete` key / Edit menu removes the current selection — **topics, GLB assets,
filler cubes and link arrows alike** (a link arrow selects its whole link, so
`Delete` on an orange/yellow arrow drops the curve + anchor). Deleting a topic
additionally prunes all its links. (On the web, topics were undeletable; this
app intentionally diverges — D15→D25.)

### 6.3 Duplicate

`d` / Edit→Duplicate duplicates **any selection**: a topic (fresh uid, offset
+160 x, colours/light/glitch/text transforms/subscene copied, **links not**
copied, tour index reset), a filler cube (copy stays in the same cluster), or
a GLB asset (offset +160 x, own uid, annotations copied). The gizmo moves to
the copy. (The original web design D15 made topics non-duplicable — lifted
here, matching the D25 delete divergence.)

### 6.4 Colors (ColorPanel, key `c`)

Sliding panel with three **independent** rows — **Light / Text / Box** — each
opening a color picker. Selecting a swatch live-previews the material in the
viewport; **Apply** writes per-component hex overrides
(`lightHexColorOverride` etc.) into the topic/asset's save data; **Cancel**
restores the exact pre-open state. Works for both topics and GLB assets.

**Asset mode** (2026-12-22): with a GLB **or splat** asset selected the panel
drops the Box row entirely — assets have no box to recolour — and shows just
the Light + Text colour rows (both still write their hex overrides, which the
viewer honours for the label + point light). Tone correction moved to its own
popup, §6.4b below.

Apply/Cancel/undo behave exactly like the colour rows, and since the overrides
already round-trip `scene.json`, the undo fingerprint and the HTML export bake,
nothing else changed (§6.13).

### 6.4b Tone (TonePanel, key `b`) — GLB + splat image corrections

A separate sliding popup (Edit ▸ **Asset Tone…** / `b`, `app/tone_popup.py`)
with **four independent sliders**, every one **neutral at 1.0** so scenes
saved before this feature render pixel-identically:

- **Brightness** 0.10×–4.00× — scales the diffuse colour.
- **Gamma** 0.50–2.00 — `pow(colour, 1/gamma)`; lifts shadows/highlights.
- **Contrast** 0.00–2.00 — pivoted at mid-grey `(c-0.5)k+0.5`.
- **Saturation** 0.00–2.00 — mix toward luma (0 = greyscale, >1 = punchy).

Only **assets** react (topics use the `c` colour popup). Live drag previews
by writing the entity's additive `"brightness"/"gamma"/"contrast"/"saturation"`
fields. Undo is scoped **per gesture**: grabbing a slider opens one edit
scope, releasing commits it as its own undo step (the scope closes again, so
`Ctrl+Z` works while the popup is open and a half-finished scrub never strands
the scope), **Apply** settles the current drag + persists + closes, and
**Cancel** reverts only the uncommitted gesture. All four keys sit in the
asset undo fingerprint. `b` with a topic/empty selection says so in the status
bar and touches nothing.

Where each value renders: **GLB** — brightness folds into the existing part
tint (`part_tint` → `u_color` × texture); gamma/contrast/saturation run in
`FRAG_TEX` over the lit colour via one `u_tone` vec4 (brightness is the `.x`,
already baked into `u_color`, so the tex fragment ignores `.x`). **Splats** —
the whole `u_tone` vec4 (brightness × colour, then contrast/gamma/saturation)
in `FRAG_SPLAT`, before fog; SOG bundle chunks mirror all four keys onto their
pseudo-nodes each frame (§7.1a), so LOD captures correct with their parent.
HTML export ships a per-asset `tone` [br,gamma,contrast,sat] quad that
`mm-shaders.js` `FRAG_TEX`/`FRAG_SPLAT` consume via the same uniform, so the
viewer matches the app (§6.13). In the atlas
draw (§7.1a) the tone is baked per splat, so every asset keeps its own.

### 6.5 Transform gizmo (keys `w` `e` `r` `q`)

- `w` translate, `e` rotate, `r` scale — enables + shows the gizmo on the
  selection (and leaves pure selection mode, `q`).
- **`q` — pure selection** (Maya-style select tool, 2026-12-19): hides the
  transform gizmo entirely — no draw, hover or drag affordance — while
  selection, the selection stroke and every other edit key stay live. `q`
  again, or pressing `w`/`e`/`r`, brings the gizmo back. The flag is
  `pure_select` (`app/viewport_gizmo.py::GizmoMixin.toggle_pure_select`);
  every gizmo-visibility recompute (initial setup, `s` select-mode toggle,
  re-picking in `viewport_pick.py`, scene loads) obeys it, and entering the
  mode mid-drag cancels that drag instead of leaving an invisible handle
  attached to the mouse.
- The web app's bare-`q` role (local⇄world space flip) lives on the menu bar
  now: **Transform ▸ Toggle Local/World Space**, `Ctrl+Shift+Q`.
- Constant screen-size arrows/cones/plane quads, rotation rings, scale cubes;
  hover highlight; analytic ray picking of handles; constrained drag.
- **Look (2026-12-22, thickness fixed 2026-12-24)**: the rotate rings draw
  **`LINE_WIDTH_ROTATE` logical pixels thick** (currently 10; it is a taste
  knob in `render/gizmo.py` — and it actually takes effect now; other gizmo
  lines stay 1 px), and the scale cubes (axis-end + center uniform box) are
  **solid shaded boxes** instead of wireframes — per-face brightness on flat
  colours fakes the 3D read (the gizmo program has no lighting).
  **Why it never worked before:** the pass used to set `p_basic.line_width`,
  but `glLineWidth` > 1 is ignored on the Windows/NVIDIA core profile this app
  runs — raising the constant visibly changed nothing. The rings now draw as
  **screen-space ribbons** (each segment becomes a constant-pixel two-triangle
  strip; `render/thickline.py`, the same driver-proof trick as the F7 zone
  boxes). The constant is in pixels now, so tweak it freely.
- Dragging a topic live-rebuilds its link curves and arrow cones; orbit is
  suppressed while dragging; each drag gesture = exactly one undo step.
- **Drag feel**: the move is measured from where you *grabbed* the handle
  (deltas, not absolute projections), axis drags solve closest-approach
  cursor-ray→axis, and plane drags ride a screen-facing plane at the gizmo
  depth — so nothing jumps to the cursor on the first twitch and no cursor
  position makes the numbers diverge anymore.
- Dragging a **link arrow** (translate modes) pins its anchor and re-bends the
  curve live; rotate/scale modes are guaranteed no-ops on arrows (§5).
- **Size**: the gizmo **auto-shrinks near the pivot** (2026-12-22): its
  world-unit floor (120) is capped at the camera distance (`SIZE_AUTO_CAP`),
  so once you are closer than the floor the gizmo shrinks in step with the
  view instead of engulfing it — far out nothing changes. On top of that
  `+`/`=` and `-`/`_` scale the whole gizmo ×1.25 per press (clamped
  **0.001–3.0**, default 0.4), `Ctrl+0` resets — geometry, pick tolerance and
  drag math all follow the factor, and the manual floor still lets you
  collapse it to a sliver at any distance. While **walk mode** is active these
  four keys belong to the walker (they step walk speed, §8);
  `Ctrl++`/`Ctrl+-` resize anyway.

### 6.6 Text labels (TextPanel, key `t`)

Sliding popup editing the selected topic's or asset's 3D label:

- Multi-line plain text; **Ctrl+Enter commits**, **Esc closes + reverts**.
- Transform sliders on top of the baked absolute: **font size** (50–300 % per
  sweep), **offset X/Y/Z**, **rotation X/Y/Z (deg)** — each shows the
  resulting absolute value live.
- **Apply** bakes the deltas into the stored transform and re-bases the
  sliders, so repeated applies grow past one sweep (font > 300 %).
- Committing text on a topic rebuilds the extruded beveled label geometry
  (helvetiker_bold, curveSegments 12, bevel thickness 2 / size 5).
- **Nothing/a filler is selected** when you commit: per the web's keyboard-add
  path (spec §7.8), a filler cube is consumed and a **new topic spawns** at
  its position +20y with a random color and a light.

### 6.7 Lights

Per-topic (and per-asset) point lights toggled by `l` with one node selected
(§5) — the light dims real lighting; state persists in `scene.json`
(`light.enabled`, the inverted-override quirk kept). `MINDMAP_LIGHTOFF` env for CI.

### 6.8 Animated "glitch" shader (key `m`)

Applies the ported three.js animated ShaderMaterial to the selected topic's
box + text: two orbiting rect-blob SDFs driven by `u_time += 0.01/frame`.
Persists with the topic (`glitch` flag), reverts with undo.

### 6.9 Undo / Redo

(`history.py` — full-scene snapshots of topics, links, filler cubes, asset
nodes + selection descriptor)

- `Ctrl+Z` / `Ctrl+Shift+Z` (menu Edit); menu items auto-enable/disable.
- Every scene-changing operation records one step: add/delete/duplicate,
  link creation, gizmo drags, text commits, color applies, asset import and
  annotation, glitch.
- Popup lifetimes are **scoped**: Cancel discards the scope, each Apply is its
  own step, an entire `t`-commit gesture (delete+create included) is one step.
- A loaded scene starts a fresh timeline; there is no auto-persistence, so
  undo never crosses a load.

### 6.10 Sub-scenes (key `o`)

(`app/subscene.py` — app addition, 2026-12-06)

Select a **topic** or a **GLB asset** (filler cubes and empty selection are
refused with a status message) and press `o` (or Edit ▸ Sub-Scene):

- **No sub-scene linked yet** → a popup asks for the new scene's name. The app
  then:
  1. creates a **folder named after the current scene** (its file stem) beside
     the scene file — e.g. `scene.json` → folder `scene/`,
  2. writes `<folder>/<Name>.json` with a **basic setup**: the grid ground
     (procedural — it paints in every scene) plus a **single skyline cube**
     centered on the origin and the home camera; no topics,
  3. stores the file path (relative to the scene folder, e.g.
     `scene/Cave.json`) as the entity's **`subscene` attribute**,
  4. **saves the current scene** (via its known path; a never-saved boot scene
     triggers a Save dialog first) with that link included,
  5. **opens the new scene** through the usual staged loader + progress wheel —
     the viewport now shows the sub-scene and it becomes the current scene.
- **Already linked** → no popup: the linked scene loads straight into the
  viewport. If the file is missing on disk it is re-seeded with the basic
  setup first ("(recreated)" in the status bar).
- Names are sanitized to filesystem-safe stems (separators/illegal chars →
  `_`, traversal neutralized); an existing target file is reused, never
  clobbered. Relative link paths mean scene + sub-scene folders can be moved
  together as a unit.
- Persistence is additive-only: topics gain an optional `"subscene"` key after
  `uid` (absent when unlinked, so the frozen web key order holds) and asset
  manifest entries carry `"subscene"`; the web app ignores both. The attribute
  is part of the undo fingerprint.
- **Outliner (§2):** a topic or asset that owns a sub-scene link shows the
  **teal ring icon** and Type `Sub-scene`; linking/removing a portal rebuilds
  the row through the scene-signature poll.

### 6.11 Scene back / home / forward (header pills, `Alt+Left` / `Alt+Home` / `Alt+Right`)

(`app/scenenav.py` — app addition, 2026-12-06; replaced the header title label)

Browser-style history over scene **files**, reachable from the three pills at
the header's left end (or File ▸ Go Back / Scene Home / Go Forward):

- Every completed scene switch records it: entering a sub-scene with `o`
  (§6.10), LOAD, or a CLI scene file push the scene you *left* onto the back
  stack and clear the forward stack. A never-saved boot scene and a reload of
  the same file record nothing.
- **‹ Back** pops the back stack (the file you came from — typically the parent
  scene) and pushes the current one onto forward; **Forward ›** does the
  reverse. Stack depth is capped (24). Both loads run through the usual staged
  loader + progress wheel, and drop any open popup edit first (same contract
  as LOAD).
- A failed Back/Forward load (missing/broken file) **restores the stacks
  exactly** — history is never eaten by a click that didn't land — and the
  status bar reports `scene nav: could not open …`.
- **⌂ Home** (the icon pill between them) returns to the session's **first
  anchored scene file** — the CLI argument, the first LOAD/sub-scene commit,
  or the *first SAVE* of a never-saved boot scene (so home is always the root
  of the `o` folder tree, never a sub-scene). The anchor is set once and
  sticks. Going home is a fresh **goto**: the scene you leave is recorded
  (Back steps back out of home) and forward clears. If the home file went
  missing on disk the click reports `home scene … is missing on disk` and
  loads nothing.
- Empty side / already home = disabled pill; the tooltip always names the
  target file (`Back to Cave.json`, `Home to scene.json`) or explains why
  there's nothing to go back to.
- `SceneNavHistory` is pure Python (Qt-free) — unit-tested in
  `tests/unit/test_scene_nav.py`.

### 6.12 Image attachments & the gallery viewer (key `i`, IMAGES button)

(`mindmap/images.py`, `app/images_ui.py`, `app/gallery.py`,
`app/gallery_tags.py`, `app/image_canvas.py` — app addition, 2026-12-10)

**Attaching.** Select a **topic** or **GLB asset** and press `i`
(or Edit ▸ Attach Images… `Ctrl+Shift+I`, or drag image files onto the
window): pick one or more pictures (png · jpg · jpeg · gif · bmp · webp ·
tif · tiff), and the **tag dialog** opens — a "Tags for all" line plus one tag
field per file (comma/semicolon separated; deduped case-insensitively). Each
chosen file is **copied** into the assets folder under `images/` under a fresh
uid, and its metadata is saved next to it with the **same uid stem**:

    assets/images/<uid>.png        the picture (original format kept)
    assets/images/<uid>.json       {"uid", "file", "title", "owner", "tags", "created"}

The sidecar's `owner` is the link: `{kind: topic|asset|library, uid, label}` —
the topic/asset uid the image was attached to, with a name snapshot. Nothing
is added to the topic/asset itself and `scene.json` stays otherwise untouched,
so attachments live independently of scene saves and stay shared across
scenes. Nothing is selected? The images still import — onto the gallery's
**Unsorted** shelf (owner kind `library`) instead of being refused.
`MINDMAP_IMAGES_DIR` relocates the folder; in a packaged exe build the default
is `assets\images` next to the exe (the repo layout does not exist there).

**Viewing.** The **Image Gallery** window (IMAGES header button /
View ▸ Image Gallery… `Ctrl+Shift+G` / opened automatically after an attach
if it was already up) is a full viewer over every `<uid>.json` in the folder:

| Control | What it does |
|---|---|
| Search box | tag text search — comma/space tokens, **AND**, substring, case-insensitive |
| Tag sidebar | every library tag + its image count; check tags to filter (checks AND onto the search) |
| Thumbnail strip | click or `←`/`→`/`Space` to flick through the filtered set (wraps) |
| Canvas | mouse **wheel zooms at the cursor**, **drag pans**, `+`/`-` step, `0`/Fit, `1` for 1:1 |
| `▶ Slideshow` / `P` | auto-advance with a selectable interval (1–10 s) |
| `⛶ Fullscreen` / `F` / double-click | borderless presentation (chrome rows hidden); `Esc` leaves |
| Caption | position, file title, **live owner** name (kind + missing detection), tags, pixel size |
| Tag editor | chips of the current image — **click a chip to remove** the tag; type + `Enter` to add (commas = several). Every edit writes straight back to that image's `<uid>.json` |
| Owner chip / filter | opened from a selection with images, the gallery starts filtered to that owner; click the chip to clear |
| Import… / `I` | add pictures to the library (dropping files on the gallery does the same) |
| Re-attach | relink the current image to whatever the viewport has selected now — fixes images orphaned by duplicates and imports from the Unsorted shelf |
| Delete / `Del` | remove picture + sidecar after a confirm |

Tag edits are persistent library state, not scene edits: they survive reloads,
apply wherever the entity appears, and are **not undoable** with `Ctrl+Z`.
When an owner was deleted or is absent from the current scene the caption
reads `… (missing)` — the images stay in the library and can be re-attached.

**Identity.** GLB asset entries in `scene.json` carry a stable `"uid"` (topics
always had one): `_new_asset_node` reuses it across save/load so image owner
links keep resolving. Files saved **before** the uid existed (typical of older
sub-scenes) get a uid *derived deterministically* from `(file, name,
occurrence)` at load, so an asset's identity — and therefore its attached
images — stays the same on every reload instead of being re-rolled to a fresh
random uuid. A freshly `ADD GLB`-imported placement instead gets its own
random uuid4 (distinct even when it shares a file/name with an existing
asset). `d` duplication still mints a fresh uid — and deliberately does **not**
copy image attachments; re-attach them from the gallery if you want the copy to
show them too.

### 6.13 HTML viewer export (File ▸ Export HTML Viewer… `Ctrl+Shift+H`)

(`src/mindmap/htmlexport/`, GUI glue `app/export_html.py`)

Packs the **current scene graph into ONE self-sustaining `.html`** — no
network, no side files, no libraries: the viewer JS, CSS, GLSL, every scene,
sub-scene, GLB model, Gaussian splat capture (SOG LOD bundles included as one
baked level), and texture is embedded. It is a
read & navigate format only: **no edit features** (no gizmo, popups, undo,
header buttons).

* **What travels 1:1:** the whole `o` sub-scene graph (linked files loaded
  recursively from disk, cycles capped; a missing link is seeded with the
  same basic setup the app would create and tagged "(recreated)" in the
  viewer); topics with their Light/Text/Box colours, point lights (24-cap,
  app order), extruded 3D text (Python-baked helvetiker meshes), glitch
  flags — entities hidden with `h` (§6.21) are ABSENT: invisible topics and
  assets/splats produce no box, label or light in the viewer; links with
  curves + arrow cones (orange when pinned); the 3×500
  skyline; every GLB parsed through the app's own `assets.glb` pipeline —
  geometry deduped by SHA1, textures re-encoded PNG-in-base64, D22 seating
  and D23 legacy-lift healing applied so models land exactly where the app
  shows them, each entry carrying its baked box-tint × brightness `tint` and its
   tone quad `tone` = [brightness, gamma, contrast, saturation] (both viewer
   fragments drive `u_tone` from it, §6.4b); **splats baked in the app's exact GPU texture layout**
  (RGBA32F core / RGBA16F shape + SH from `render/splatpack.py`, deduped by
  SHA1, seated/healed identically, world AABBs included for picking, labels
  and lights); **SOG LOD bundles (`lod-meta.json`) bake as one static splat** —
  the level the app always draws first (Stage A, the COARSEST by default;
  `--lod N` picks a finer one, 0 = finest) merged through the same
  `assets.sog_lod` decoder and placed from the same deterministic level-0
  percentile sample, so the bundle seats exactly as in the viewport. SH is
  deliberately dropped for bundles (the 16-texel SH stream is ~⅔ of their
  bytes and only buys view-dependent shimmer in a static viewer); the heavy
  bundle lands at ≈ 30 MB html. In-browser LOD refinement stays impossible by
  design — the viewer never fetches, and all seven levels would embed ~1.5 GB.
  (2026-12-20: bundles used to be quarantined here as "not exported to HTML
  yet".) Per-scene cameras + the insertion marker.
* **Viewport state at export time** is baked in: SAO on/off, link-helper
  visibility, screen-space panning, and (CLI mode) every `MINDMAP_*` env
  hook plus `--assets` — a file exported from a booted scene looks like
  that scene, including headless `--export-html` runs.
* **Gallery attachments ride along (§6.12):** the exporter scans the same
  image library the gallery uses (`MINDMAP_IMAGES_DIR`, default
  `assets/images`) and embeds every picture whose sidecar `owner.uid` names
  an exported topic/asset — original bytes kept (tiff converted to PNG),
  identical files deduped to one blob. In the viewer, selecting an entity
  with pictures shows a **thumbnail strip**; press **`i`** (or click a
  thumbnail) for the lightbox with the gallery canvas controls: wheel zoom
  at the cursor, drag pan, `←`/`→` browse, `+`/`-` step, `0` fit, `1` 1:1,
  `Esc` closes.
* **Viewer controls** (documented in an in-page help card, `H` hides it):
  left-drag pan (world or camera plane per the exported panning flag),
  middle-drag up/down, right-drag orbit (damping-free, same clamps:
  distance 100–800, polar ≤ 90°, target-Y band), wheel dolly, click select
  (+shift, last-two buffer) with the Blender-style silhouette stroke,
  double-click object = fly (1500 ms tween), **`f`** = focus selection
  (1000 ms, Exponential.InOut, settle +100y −200z — the viewer still runs the
  legacy fly the app deprecated on 2026-12-23, §13), **`o`** = open the
  selected topic/asset's embedded sub-scene, **`Esc`/`Backspace`** = back
  toward the parent scene (from a sub-scene it exits it; at the root it
  reports "already at scene home"), `Alt+Left/Home/Right` = full embedded
  scene history (browser-chord fallbacks provided because Alt+Left is
  often swallowed by the browser). All camera/tween values come from
  `spec_constants` through the payload `style` dict (single source of
  truth; a parity test pins the shader constants).
 * **Walk mode + splat pivot in the viewer** (2026-12-20): the app's
   first-person mode ships as a JS twin (`static/mm-walk.js`, a 1:1 port of
   `app/walk.py` — same WALK_PIVOT/LOOK_SENS/tau/speed constants, exponential
   look + velocity glide, sprint ×3, Q/E rise/sink, `Esc` or `/` exits and
   leaves the camera exactly where it stands). **`/`** toggles it; while
   walking, right-drag looks (browser pointer-lock when granted, plain
   movement deltas otherwise), the wheel and `+`/`-` tune the walk speed
   instead of dollying/resizing, and the movement letters are shadowed —
   everything else (select, `f`/`o`/`i`, sub-scene nav) stays live, and a
   camera tween started from them simply disarms the walker next tick.
   **`Ctrl+click`** ray-tests individual Gaussians (the `viewport_splat_pick`
   scan ported to `static/mm-splat.js`: volume-equivalent sigma radius,
   alpha floor 0.25, front-shell centring, thin-axis face normal, culled on
   the payload's HARD bbox which the export now ships as `bboxMin/bboxMax`):
   the hit point becomes the pivot the orbit re-anchors on at walk exit.
   **`Ctrl+double-click`** additionally walks TO it — including the
   rise/sink-and-square-up path on a wall-like normal (≥ 8 units off the
   eye's height, stop anchor 12 units out on the face). Viewer deviations
   (§13): `Ctrl+double-click` outside walk mode auto-enters walk so the
   gesture is reachable in one chord, and the insertion helper never floats
   (the viewer has no edit state) — the pivot alone drives the exit.
* **Rendering parity:** hand-ported WebGL2 twin of the moderngl pipeline —
  ground grid, fog, 4-light rig + per-entity point lights, Lambert/text/tex
  passes, the three.js-faithful SAO chain (same params, blur weights from
  the Python `render/sao.py`), and the selection mask + stroke post passes.
  **Splats:** `static/mm-splat.js` uploads the baked texel streams verbatim,
  runs the same far-first bucket sort as `render/splatsort.py` (CPU,
  re-sorted only while the camera moves — the browser has no compute sorter),
  and draws through a token-for-token GLSL ES 3.00 port of `VERT_SPLAT`/
  `FRAG_SPLAT` (covariance, SH bands 0–3, alpha cut, adaptive quad cap, exp2
  fog). The scene RT carries the same second coverage attachment, so the SAO
  composite fades occlusion over splats exactly like the app; a selected
  splat strokes its oriented AABB box and picks/`f`/`o` behave like the app.
* **Where it lands:** GUI asks for a path (defaults `<scene-stem>.html`
  beside the scene, unsaved boot scene exports the LIVE state; queued GLBs
  and splats are pumped first so no model is skipped). CLI runs fully
  headless: `mindmapapp scene.json --export-html out.html [--split] [--lod N]`
  (`--lod` bundle level 0 = finest … default = each
  bundle's coarsest, clamped to what the bundle holds; used **without**
  `--export-html` the same `--lod N` (0..6) instead pins the GUI boot's
  View ▸ Max Splat LOD cap before the scene loads — §7.1a). Large graphs are
  large (the monkeyPaw set ≈ 250 MB html; one 395 k-splat capture adds
  ≈ 66 MB of raw texel bytes ≈ a 67 MB inline file): `--split` writes a
  `<name>.bin` gzipped sidecar instead — keep the pair together and open it
  over a tiny local HTTP server (double-clicking a split export hits `file://`
  fetch restrictions; the single file double-clicks fine). For very large
  captures, the external PlayCanvas CLI preprocesses them
  (`splat-transform --filter-nan -d N in.ply lite.ply` — decimate/filter
  before import or export; not an app dependency) to keep both the viewport
  and the file responsive.
* Report lines list scenes/topics/assets (with splat counts)/LOD bundles
  (baked level + splat count in the progress log)/parts/pictures and
  quarantined assets; unresolvable or Draco GLBs (and malformed plys or
  bundle chunks) are quarantined silently-for-viewer exactly like the app; a
  bundle index whose LOD level is out of range clamps to the coarsest with a
  log line.

### 6.14 Import Video → Mind Map (File ▸ `Ctrl+Shift+V` · "IMPORT VIDEO" button · drop a video)

(`src/mindmap/ai/`, GUI glue `app/videoimport.py`; added 2026-12-14)

Turns a **long-form video (or any audio file) into a brand-new mind map** using
only a **local Ollama-family model** — nothing leaves the machine. Three ways in:
the File-menu item (`Ctrl+Shift+V`), the header **IMPORT VIDEO** button, or by
dragging a `.mp4/.mkv/.mov/.webm/.avi/…` (or `.wav/.mp3/…`) onto the window. A
settings dialog lets you pick the transcribe + distill models (auto-detected from
the server, defaulting to auto-detect) and the output folders — and it **spots a
subtitle file beside the video and skips transcription entirely** when it does.

* **Subtitle shortcut (`.vtt` / `.srt`, `src/mindmap/ai/subtitles.py`).**
  Downloads of lectures usually arrive with the real captions; those already ARE
  a timestamped transcript, so whisper is pure waste. When the pipeline starts,
  subtitle sources are checked in this order:
  1. **Picked in the dialog** (tick *skip transcription — load subtitles
     instead*; the field is pre-filled when a caption file is detected, and
     you can browse to any `.vtt`/`.srt` even in another folder) — this even
     outranks a stale whisper transcript cache from an earlier run;
  2. the cached transcript (unchanged fast re-run behaviour);
  3. **auto-detected** beside the video: exact `<video-stem>.vtt/.srt` first,
     then a stem prefix, then a lone subtitle file in the folder (YouTube
     names don't match the file name — `lectureJepa.mp4` shipping as
     `Yann LeCun … [id].en-hash.vtt` is fine); with several unrelated files
     the importer refuses to guess a language and transcribes instead;
  4. real transcription (below).
  Parsed cues reuse everything downstream unchanged — cache file
  (`model = "subtitles: <file>"`), distill windows, per-topic `▶ mm:ss`
  timestamps, double-click seek. ffmpeg and the ASR server are **never
  touched**, so an off-line machine with captions still distills. Unticking
  the box forces real transcription even when captions exist; a ticked box
  with an unreadable file falls back to transcription with a status note.

* **Pipeline** (runs in a background QThread; the existing floating progress
  wheel shows each stage; the result opens through the normal staged loader, so
  it behaves exactly like Load):
  1. **Extract audio** with system `ffmpeg` → 16 kHz mono wav (`MINDMAP_FFMPEG`
     overrides discovery; a wav already in that shape passes through untouched).
  2. **Transcribe** with a whisper model, in ~25 s windows with a 2 s overlap;
     overlapping words are de-duplicated. The transcript is cached to
     `<video-stem>.transcript.json` beside the scene — **re-running skips
     straight back to distill** (tick "re-extract" to force a fresh pass).
     Steps 1–2 are skipped entirely when subtitles carry the transcript (§above).
  3. **Distill** with a chat model in five focused passes — *map* (per-window
     candidate topics, assertion-style titles each carrying a one-line note) →
     *digest* (every candidate deduped into a numbered, timestamped list so the
     **whole lecture** reaches the architect, not just its first 12 000 chars)
     → *outline* (4–7 chronological **modules** as a JSON skeleton of topic
     numbers — the compressed, modular version of the video) → *detail* (the
     section tree inside that skeleton: module → concepts-with-notes →
     claims/examples-with-notes; deliberately almost no relations) → *links +
     notes* (two tiny focused follow-ups: typed cross-section links — up to 30
     — until the sections form one connected argument, and a plain one-liner
     for every node still lacking a note, so every box reads standalone). The
     chat request always sends **`think: false`** to Ollama so hybrid-thinking
     models (qwen3 / qwen3.5, deepseek-r1) answer directly instead of spending
     the token budget on reasoning and truncating the JSON; servers that reject
     the field are retried without it. Local models emit broken JSON constantly,
     so all output goes through a salvage parser (fence-stripping,
     **truncation repair** — a reply cut off at the `num_predict` wall is
     closed back to its last complete element so the sections already written
     survive, balanced-brace scan, trailing-comma repair — repaired
     wholes are preferred over interior fragments) and a validator that
     **clamps sizes, refuses invented node ids and drops unusable parts**
     rather than failing the run. The passes budget their OUTPUT generously
     (map 1400, outline 2000, detail 5000 tokens) — which needs the server
     to actually see the whole INPUT: Ollama's historic silent default was
     4096 `num_ctx`, so raise it server-side (`OLLAMA_CONTEXT_LENGTH`) or
     pin it per request with `MINDMAP_NUM_CTX` (§6.14; the app never lowers
     a configured server default). Every extra pass may fail alone: outline/links/notes
     degrade to ‘keep what we had’, and if the *detail* pass yields nothing
     usable (common with ≤1.5B models) the importer assembles the map
     deterministically **from the module outline** — or, without one, straight
     from the surviving map-pass topics, collected **round-robin across the
     windows** so even that last resort samples the whole lecture instead of
     its first third — a long video always yields a scene,
     never silent nothing. The refinement costs four extra chat calls (roughly
     +30–90 s on a 4B model). Prefer a **larger chat model** (3–8B) for richer
     hierarchy and cross-links — this machine’s pick on a 6 GB card is
     **`ollama pull qwen3.5:4b`**, which auto-detection prefers (the
     `qwen3` token in `ollama.pick_chat` matches it first).
  4. **Build** the map with the session-mindmap skill's topic-craft rules
     (ported to `ai/topicbox.py` from the skill's `build_thoughtmap.py`): the
     root is the subject; every message is the title + note **word-wrapped**
     into stacked short lines and the box is sized to **fully backdrop its
     text**, label anchored at the box-face centre with a contrast colour
     (near-white on dark boxes, orange on the pale root); section wedges take
     **leaf-proportional angular spans** and rings widen with the map's total
     weight; the fan is then relaxed until **no two topic/prop footprints
     overlap** (re-Arrange's own collision engine runs at import time); lights
     are granted shallowest-first with the lit block stored as the file head,
     and the camera frames the final extent. Deterministic and seeded so
     re-distilling gives the same layout. **Edit ▸ Re-Arrange Map**
     (`Ctrl+R`, §6.15) stays available to re-spring or hand-tune afterwards.
     Every node also arrives with its **knowledge fields pre-filled** (§6.17):
     the summary/explanation lines as `notes`, the section's relation kinds as
     `tags`, and the root documenting the **source video + transcript +
     caption file** it was distilled from.
* **Typed relations as connector topics.** The app's link record has no label
  field, so a reason/causality/consequence/attribute edge becomes **its own
  small coloured topic** (e.g. `causes`, `because`, `leads to`,
  `contrasts with`, `exemplifies`, `has attribute`) linked `A → connector → B`.
  This rides the existing arrow machinery untouched — arrows are draggable,
  gizmo-able, undoable, and the whole thing stays web-compatible (no new scene
  keys). Each relation kind has a reserved accent colour so causality reads
  differently from the branch palette.
* **Output location:** a new folder **`analysis/`** beside the video (or beside
  the current scene if one is open) holds `<subject>.json` + the transcript
  cache, where **`<subject>` is the distilled name lower-cased and joined by
  underscores** (`Marine Ecosystem Restoration` →
  `marine_ecosystem_restoration.json`).
* **Timestamps + double-click to jump.** Every section/subsection/point topic is
  matched back to the transcript (by keyword overlap, `ai/timecode.py` — the chat
  model is not trusted for times) and gets an additive per-topic `"time"`
  (seconds); the scene stores the source file under an additive top-level
  `"video"` (relative to the scene, absolute fallback). **Double-clicking a
  stamped topic flies the camera AND opens the video at that moment**; pressing
  **`v`** (or Edit ▸ *Jump to Video Point* `Ctrl+Shift+B`) seeks without moving
  the camera. The seek uses the first available CLI-seekable player
  (`MINDMAP_PLAYER` → mpv → vlc → ffplay, discovered on PATH and in common
  install dirs); with none found it opens the file with the OS default handler
  and reports the `mm:ss` to seek by hand. **Discoverability:** a seekable topic gets an **orange** `▶ mm:ss` stamp in the **Time column** of its **Scene Outliner** row (§2) and a `seekable video topic [mm:ss] — double-click to play` status hint on hover. Unstamped topics (and the root) behave
  exactly as before — pure fly-to.
* **Asset stubs + prompts (§7):** each section prop also writes a placeholder
  GLB and a `<slug>.prompt.txt` **right beside it** in `analysis/assets/`, so
  you can generate the real model later and drop it on top of the same
  filename with zero scene edits.
* **Point-light budget:** the viewport carries ~24 lights, so root/sections/
  subsections get them first and points/connectors never do.
* **Headless / CI:** `MINDMAP_VIDEO_IMPORT=video.mp4;out.json[;subtitles.vtt]`
  runs the whole flow at GUI boot then opens the scene (`MINDMAP_SUBTITLES=path`
  is the env-only spelling of the third slot); `mindmap.ai.pipeline.run(video,
  subtitles=…, …)` is the Qt-free entry the tests drive directly.

**Transcription backends (pluggable, `src/mindmap/ai/asr.py`).** Ollama is not a
reliable ASR host in 2026 (the official whisper entry was retired and stock
Ollama can't run the community weights), so the importer lets you choose the
transcriber in the dialog, and every backend returns the same timestamped
segments the distiller consumes:

* **faster-whisper** *(recommended, fully local)* — runs Whisper **large-v3 /
  turbo / distil** on your GPU or CPU via CTranslate2, ~4× faster than the
  original with VAD + real segment timestamps. Optional dependency:
  `pip install faster-whisper`; `MINDMAP_FW_MODEL` / `MINDMAP_FW_DEVICE=auto|cuda|cpu`.
* **OpenAI-compatible server / API** — any host that speaks
  `POST /v1/audio/transcriptions` (OpenAI `whisper-1`/`gpt-4o-transcribe`, **Groq**
  `whisper-large-v3-turbo`, Deepgram/AssemblyAI-compat, or a local
  **speaches / LocalAI / xOllama / faster-whisper-api** server). Pure stdlib; set
  the URL, optional key and model in the dialog or `MINDMAP_ASR_URL` /
  `MINDMAP_ASR_KEY` / `MINDMAP_ASR_MODEL`.
* **Ollama whisper** *(kept as the zero-config default)* — still tried via
  `/api/generate` when an actually-runnable audio model is present.
* **auto** — picks the strongest that exists: OpenAI-compat URL → installed
  faster-whisper → Ollama.

The **distill (chat) step always runs on your local Ollama chat model**, so only
the speech→text hop varies. Verified end-to-end on this machine: a synthesized
lecture narration → faster-whisper (CUDA) transcript → `gemma3:1b` distill → a
loaded scene. Auto-detection (`ollama.pick_chat`) prefers the qwen3 family, so
`ollama pull qwen3.5:4b` (fits a 6 GB RTX 2060, ~3.4 GB) becomes the default
distiller and markedly improves hierarchy and cross-link quality over ≤3B
models. Better local accuracy than plain Whisper is available via the
WhisperX / **NVIDIA Parakeet·Canary** families too — expose one through any
OpenAI-compatible endpoint and it works with zero code change. See §13.

### 6.15 Re-Arrange Map (Edit ▸ `Ctrl+R` · `Ctrl+Shift+R`)

(`src/mindmap/render/relayout.py` pure + Qt-free, `src/mindmap/app/viewport_relayout.py` glue; added 2026-12-14)

One command **re-lays-out the whole map** so topic **bounding boxes never
overlap**, and re-organises neighbourhoods **by source-video time order** —
the fresh video distill now runs this same collision engine *at import time*
(§6.14 step 4), so Re-Arrange is for re-springing, changing tuning, or
hand-built maps rather than fixing an overlapping arrival.
Works on any scene, not just video maps.

* **What counts as a bounding box:** each topic's ground footprint is
  `max(box width, estimated 3D label width)` × box depth + padding, swept by
  the box's Y-spin. Label width uses the real `helvetiker_bold` metrics
  (`TypeFace.metrics`, via `face_label_width`) once the font is loaded, else a
  per-character heuristic; long note walls are capped so one topic can't
  shatter the layout. Props use their loaded AABB when the pump finished,
  otherwise their transform scale.
* **Time order = narration order:** siblings around every parent are sorted by
  their **effective time** — own `time` when stamped, else the earliest time in
  the subtree, else unstamped (sorted last, in creation order). The seed lays
  topics out along that order, and the **link list is re-sorted to
  match**, so the `PageDown`/`PageUp` child tour walks the map in the order
  topics were introduced in the video. Unstamped scenes (boot map, hand-made
  trees) keep their existing order — the sort is stable.
* **Timestamp-agnostic on request:** *Re-Arrange Map — scene order*
  (`Ctrl+Shift+R`) runs the identical de-overlap machinery with `use_time`
  off: sibling order, link order and the PageDown tour stay exactly as the
  scene stored them (only positions change) — for when the map's own ordering
  is intentional and it just needs breathing room.
* **The algorithm** (deterministic: the same scene always re-lays-out
  identically; since 2026-12-19 the graph work rides on **networkx**, now a
  declared app dependency): the scene's existing `links` become a networkx
  graph — a `DiGraph` spanning forest (first-parent adoption, so chords and
  cycles can strand nothing) yields roots, sibling order and visit ranks, and
  timestamps roll up over networkx post-order. The seed is a
  **`spring_layout` force-directed arrangement** (Fruchterman–Reingold, fixed
  RNG seed) run per connected component of the **full** link graph, started
  from a fixed spiral in visit order: unlike the old hand-rolled radial
  wedges, **relation connectors and user chords now pull linked topics
  together**, since they are edges the layout actually sees. Each component is
  scaled so an average link spans one footprint plus the gap, extra
  components fan around the main root, and the root itself keeps its spot;
  then **iterative AABB push-apart** — earlier-introduced
  topics hold their ground, later ones get pushed, the root is pinned;
  **compaction rounds** pull the spread back toward the root (as tight as the
  no-overlap rule allows, keeping the map within practical touring range)
  while the push-apart repairs the
  new contacts; a final **exponential scale-out** is a guaranteed fallback —
  pair distances grow while footprints don't, so a zero-overlap state is
  mathematically reachable.
* **Section placeholder props ride along** (§6.14): tree2scene paints a
  section and its GLB stub the same colour hue, so each prop is re-seated on
  its section's bearing, radially outside the topic extent, and kept clear of
  every topic box. Props with no hue match (manual imports, splats) are
  **left exactly where they are**.
* **XZ only.** Heights, box sizes, colours, lights, text transforms, link
  *sets*, `spawn` (the web entrance animation position) and the `scene.json`
  schema are untouched; a topic's stored `text_position` (if any) travels with
  its box so saved/HTML-exported labels stay seated. Moved assets get their
  culling/pick AABB recomputed and the manifest folded, and all arrows rebuild
  from the new positions — and **since 2026-12-20 Re-Arrange *releases* every
  arrow anchor** to the auto chord midpoint between parent and child: saved
  scenes pin a concrete `helperPosition` on every link (the codec
  materialises it at save), so the old keep-dragged-anchors rule left arrows
  stranded at stale control points — bizarre after a full re-placement. One
  `Ctrl+Z` restores the pinned spots.
* **One undo step:** positions, link order, asset transforms and arrow anchors
  restore as a single `Ctrl+Z`; an empty scene is a recorded no-op. The
  camera **stays put** (since 2026-12-20: no tween-home after re-arranging —
  it was jarring; Camera Home `Ctrl+H` still flies there on request) and the
  status bar reports how much moved.
* **Menu + shortcut:** Edit ▸ *Re-Arrange Map* `Ctrl+R` (by video time) and
  *Re-Arrange Map — scene order* `Ctrl+Shift+R` (menu-bar Ctrl-chords per D25
  — bare `r` still arms the scale gizmo).
* **Tuning popup (Edit ▸ Re-Arrange Map Tuning…, added 2026-12-20):** a
  modeless five-slider dialog (`app/relayout_tuning.py`, knobs defined once
  in `render/spring_tuning.py`) —
  *Seed* re-rolls the force-directed embedding (`Shuffle` button; 1 = the
  code default), *Iterations* sets the Fruchterman–Reingold pass count
  (10–200, more untangles tighter), *Link slack* scales how far linked
  topics start apart, *Cluster fan* spaces disconnected sub-maps from the
  main root, and *Clearance* is the world-unit padding kept between every
  pair of bounding boxes. Slider ticks only update the tuning dict;
  **releasing** a slider re-runs the whole Re-Arrange Map with the shown
  values — so each gesture visibly reshapes the map and stays one `Ctrl+Z`
  step (an "auto-arrange on release" checkbox skips the re-run for very
  large maps; Ctrl+R/Ctrl+Shift+R then apply the values instead). A *by
  video time / scene order* combo picks the tour mode for in-dialog runs.
  Tuning is a render-side setting that is never an undo step; unlike the
  camera_view record (§6.16/§9, saved with the scene since 2026-12-26) it
  stays out of `scene.json` — each launch starts from the code defaults, and
  `Reset` returns to them. The zero-overlap and
  narration guarantees hold at every knob position.

### 6.16 Camera clipping planes + focal length (Camera ▸ Camera Clipping Planes…)

The render camera's frustum near/far planes — which control how close geometry
can get before it is sliced away and how far the depth range reaches — and the
projection's **focal length** are adjustable **live** through a small modeless
dialog (`app/clipping.py`, under the Camera menu since 2026-12-26).

* **Sliders, not spinboxes:** *Near plane* 0.1–100.0 (0.1 steps), *Far plane*
  100–10000 world units, and *Focal length* 8–140 mm on a 24 mm-tall virtual
  sensor (`render/camera.py` converts to the vertical FOV the projection
  uses; the label shows both, e.g. `20.8 mm · 60°`). Every slider tick
  rewrites `OrbitCamera.near` / `.far` / `.fov`, so the viewport re-clips
  **while you drag** — and because the dialog is modeless, you can orbit,
  dolly and double-click-fly between moves to inspect the new frustum from
  any pose. Value labels sit beside each slider; the status bar reports the
  effective values.
* **Reset button** restores the spec defaults (near 1.0 · far 1000.0 ·
  focal 60° ≈ 20.8 mm, `spec_constants.CAMERA`). **Close** merely hides the
  dialog; reopening (same instance) re-syncs the sliders to the camera's
  current state — a programmatic `viewport.set_clipping()` or a scene load
  is reflected too.
* **What follows the planes and the focal length:** the projection in
  `paintGL` (`viewport_paint.py`), the pick ray (`viewport_pick.py` — so
  selection always matches what is rendered), the splat focal-pixel maths
  (`viewport_splats.py`/`viewport_splat_pick.py`/`viewport_splat_refine.py`),
  frame-to-fit (`viewport_frame.py`) and the SAO post chain's
  `uNear`/`uFar` depth-reconstruction uniforms plus its depth cut-off
  (`viewport_postfx.py`).
* **Sanity clamps:** `OrbitCamera.set_clipping` keeps near inside
  0.01–100 and far inside 100–20000, and a pair with near ≥ far pulls the
  near plane down to half the far plane; `set_fov` clamps to 5°–150°. The
  dialog's ranges make the guards unreachable through the UI.
* **Persistent since 2026-12-26:** the three values save into `scene.json`'s
  additive `camera_view` record (§10) and LOAD restores them — a scene
  without the key resets the camera to the spec defaults, so pre-feature
  files behave exactly as before. They are still **never an undo step**
  (render settings, like fog below), and `F9` snapshots embed/restore them
  individually (§6.18). The exported HTML viewer (§6.13) still ships the
  spec values (§13).

### 6.17 Notes · Tags · Documents (key `k` · Edit ▸ *Notes · Tags · Documents…*)

(added 2026-12-21 — `io/entity_meta.py` shapes, `SceneEntity` methods,
`app/entity_panel.py` UI)

Every scene entity — **topics, GLB assets and splats alike** (they all inherit
`SceneEntity`, so one architecture serves the three) — can carry three
structured knowledge fields:

* **`notes`** — a **list of plain strings**: one explanation line per entry.
  This is where a node's summary/why-lives: e.g. a video-distilled section
  keeps its one-line gist here, a point keeps its supporting sentence, and a
  prop stub keeps its full **text-to-3D prompt** as a note (regenerate the
  real model later straight from the asset). Up to 24 lines × 240 chars;
  blank/duplicate lines are dropped.
* **`tags`** — keyword list (≤32, case-insensitive dedupe, first spelling
  wins; a leading `#` is stripped). A distilled map auto-tags each section —
  and its whole wedge — with the **relation kinds it participates in**
  (`causes`, `contrasts_with`, …), so the interlinking of the lecture reads
  off the node even with the arrows hidden.
* **`documents`** — references, each `{"name", "file"}` or
  `{"name", "url"}`; `file` paths are **scene-relative posix** (same rule as
  assets and the `"video"` key) so a whole lecture folder moves as a unit.
  **No inline long-form text** — that is what notes are for. The root of a
  video-distilled map auto-collects the source documents: **the video, the
  transcript cache and the caption file** it was distilled from.

* **Editing (`k`)** takes the selected entity — a topic, or a GLB/splat asset
  picked in the viewport or outliner (assets fixed 2026-12-24: `k` used to
  report "select a topic, asset or splat first" for them) — and opens the meta
  panel: add note lines (Enter to append, double-click a row to fix it,
  Remove to delete), type tags comma-separated (quote multi-word tags), and
  attach files (native picker) or URLs (paste dialog). **Apply** writes all
  three lists through `Viewport.set_entity_meta` — one **undo step** for the
  whole gesture (`record_edit` + the history fingerprints now include these
  keys), for topics *and* asset/splat records (an asset edit also refreshes
  the asset manifest so a save keeps it). The 3D box text is unchanged — the
  label still shows title + explanation exactly as before.
* **Seeing them:** hovering a node with knowledge fields adds a status-bar
  badge (`2 notes · #jepa #world-models · 1 doc`; also reports the seekable
  video time when stamped, §6.14). The **HTML viewer** (§6.13) carries all
  three fields in its payload and shows the same badge in the selection
  status.
* **Persistence:** three more additive `scene.json` keys —
  `"notes": [str]`, `"tags": [str]`, `"documents": [{name, file|url}]` —
  written after `uid` **only when non-empty**, so the frozen web topic key
  order and every old scene's bytes are untouched; the web loader ignores
  them. Malformed/foreign values decode to clean lists (caps applied), empty
  lists drop the key again. `graphify query "entity notes tags documents"`
  finds the stack: normalisers `io/entity_meta.py`, methods on the base
  `entities.py`, codec `io/scene_json.py`, asset whitelist
  `assets/manifest.py::_annotation` + `viewport_assets.py::nodes_to_manifest`,
  viewport ops `app/viewport_meta.py::MetaMixin`, panel
  `app/entity_panel.py`, binding `app/keymap.py` (`k`).

---

### 6.18 Viewport snapshot + in-viewport video playback (`F9` save · `F8` load+play)

(`app/snapshot.py` + `app/video_overlay.py` + `app/overlay_session.py`, added
2026-12-22 — the video-diffusion round trip)

**Capture (`F9`, or File ▸ Save Viewport Snapshot…)** briefly enters the F12
fullscreen viewport (§2), saves the next painted frame at the monitor's full
device resolution as `snapshot.png` (save dialog, default name; collisions
grow `-2`, `-3`, …) and restores exactly the window state that was visible
before. The PNG is an ordinary picture for every tool — what makes it a
round-trip token is a `tEXt` chunk under the keyword **`MindMapCamera`**:
JSON with the complete render state at capture time — `position` + `target`
(the same shape scene.json's camera uses), `distance` / `elevation_deg` /
`azimuth_deg`, `fov` (the live focal length since 2026-12-26, §6.16), the
`near`/`far` clip planes (§6.16), the `free_zoom` +
`screen_space_panning` flags, `fog` / `shadow`, `width` / `height` /
`device_pixel_ratio`, `scene` + `video` references, an ISO `saved` stamp and
the **`fade_seconds`** + **`fade_out_seconds`** the later replay should use
(the entry dissolve and the exit dissolve; default 3.0,
`MINDMAP_SNAPSHOT_FADE` overrides the entry one at capture, §1; the exit one
mirrors the entry value unless edited apart — see "Editing the fades" below).
CLI smoke captures (`--screenshot`, golden harness) keep writing plain PNGs.



**The loop:** feed `snapshot.png` into any image→video diffusion model — it
reads the pixels and ignores the chunk.

**Playback (`F8`, or File ▸ Load Snapshot + Play Video…)** (shortcut added
2026-12-23; the dialog always asks which PNG to load) runs the replay in the
**same F12 fullscreen the capture used** (a windowed viewport has a different
projection aspect, which is why a plain restore never looked like the saved
view). Precisely:

1. clip planes, focal length (fov, restored since 2026-12-26), screen-pan,
   fog and SAO return as captured, and the mode
   enters F12 (the replay waits until the viewport really covers the monitor,
   the same settle rule as capture);
   **band-yank guard**: the free-zoom band is assigned *directly* (never via
   `set_free_zoom`, which re-clamps — the 2026-12-22 "camera moves away first"
   bug: a close-in splat capture at distance 4 with the flag off yanked the
   live camera to the spec 100 before the walk even began), and the band is
   widened to free whenever the stored distance is outside 100..800 so the
   captured pose is both reachable and stable afterwards;
2. finds the generated clip **beside the PNG with the same stem**
   (`snapshot.mp4` — `.mov`/`.mkv`/`.webm`/`.m4v`/`.avi` also match), else
   asks with a file picker;
3. two gates arm the dissolve, running **concurrently**:
   * **the camera WALKS to the stored pose** — a 1.15 s glide eased with the
     app's exponential.InOut, stepped by the overlay's own 16 ms pump with
     capped dt (it deliberately does NOT ride the shared tween system, whose
     irregular dt collapsed the move into one visible jump), writing distance
     directly so in-splat poses at d<100 land exactly. Azimuth is compared
     **modulo 2π** (orbiting accumulates unwrapped radians while the metadata
     stores the atan2 branch, so a repeat load with an unmoved camera starts
     instantly, zero motion, instead of sweeping a full turn); and
   * the player primes its **frame 0** — `play()` MUTED on LoadedMedia, with
     the `pause()` issued from the first delivered frame's callback (a
     same-tick `play()`+`pause()` is optimised away by the FFmpeg backend and
     delivered nothing — the fade then always started via the timeout, which
     read as a missing fade; 2026-12-22 fix);
   **the PNG's pixels are deliberately never rendered — it is a selector and
   holder for the camera pose/rotation only.** Once both gates land the
   viewport **fades into the video's frame 0 over `fade_seconds`**
   (smoothstep; a diffusion clip starts on the snapshot frame, so the
   dissolve is seamless; overlay-tick deltas are capped at 100 ms so a lag
   spike can never skip the ramp forward); no frame after 2.5 s → the fade
   starts anyway. PNGs that embedded `fade_seconds` ≤ 0.05 (captured during
   the menu-bool bug era) are floored to the documented 3 s default on
   replay. When the fade completes, unmuted `play()` rolls the clip;
4. the video **FILLS the viewport edge-to-edge** (no letterbox — replay
   geometry matches the capture by construction): QtMultimedia frames
   (`QMediaPlayer` + `QAudioOutput` + `QVideoSink`, audio plays) convert to
   RGBA and upload inside the paint pass to a full-viewport quad composited
   onto the final buffer right before the present blit;
5. the clip plays **exactly once**; media end then fades back to the live
   viewport over **`fade_out_seconds`** (added 2026-12-24: its own duration —
   PNGs that never set it mirror the entry fade, and 0 means an instant cut;
   see "Editing the fades" below) and **the replay fullscreen STAYS** (changed 2026-12-23: it used
   to leave the fullscreen and restore the pre-load window state
   **including the maximized flag** (§2) — `F12` exits manually now), camera
   parked at the snapshot pose (`Ctrl+H` home).
   **Esc or a click** fades out at any time (cancelling a still-running walk).
   A clip that fails to decode fades straight back with a status note. If no
   video exists **and** the picker is cancelled, only the camera walks — no
   overlay, no fullscreen. If the media runtime cannot even be armed (a missing
   `PySide6.QtMultimedia` raised in the frozen exe — the 2026-12-23 **freeze**
   report: the half-armed overlay stayed "loading" forever and its input
   guards swallowed every viewport mouse event with nothing pumping the
   machine), the replay now **degrades instead of locking up**: the status
   line reads `snapshot video unavailable: …`, no overlay guards are armed,
   and the camera still walks to the stored pose.
6. the overlay lifecycle also broadcasts **game events** (§6.20):
   `overlay.started {video}` when the fade completes and the clip rolls, and
   `overlay.closed {reason, video}` at teardown — `reason` `"finished"` on
   natural media end vs `"aborted"` for Esc/click/decode-error. Scene
   trigger rules react to **finished** replays only (locked design decision,
   2026-12-23); the abort distinction comes from `OverlayState.natural_end`.

Playback decodes with Qt's bundled FFmpeg backend on this machine, so
`[av1_mf]/[hevc_mf] could not find any MFT` chatter and the `Input #0 …`
stream dump in the console are the backend probing codecs — harmless, not
errors.

**Editing the fades (`Snapshots ▸ Edit…`, added 2026-12-24)** — because a
loaded PNG's own metadata always wins at playback, retuning a replay means
retuning the file. The menu opens a file picker for a snapshot PNG, then a
popup with two spin boxes — **Fade-in** (viewport → video frame 0, 0.05..120 s,
matching the replay floor) and **Fade-out** (video → live viewport, 0..120 s,
where **0 cuts back instantly**) — prefilled with whatever that PNG embeds.
OK rewrites the `MindMapCamera` chunk **in place** (`snapshot.embed_fades`:
the pixels and every other metadata key survive; the PNG is re-encoded as
RGBA8, the same layout F9 writes); Cancel leaves the file untouched. A ticked
*"Also use these as the defaults for future F9 snapshots"* additionally stores
the pair on the window, so the next captures embed it — the UI counterpart of
the `MINDMAP_SNAPSHOT_FADE` env knob, which remains the env-level default
under it. Legacy PNGs without `fade_out_seconds` keep the old single-value
behaviour (exit mirrors entry). `Snapshots ▸ Edit…` on a PNG that carries no
metadata reports it in the status bar and changes nothing.

Tests: `tests/unit/test_snapshot.py` (metadata round-trip, restore ordering,
animate-vs-snap pose handling, **band-widen no-yank regression**, capture
state machine, sibling detection, camera-only fallback, **replay-close keeps
fullscreen**),
`tests/unit/test_video_overlay.py` (two-gate loading/fade machine, smooth
eased-glide + exact-landing regression, azimuth 2π-wrap, frame-0 priming +
timeout fallback, fake-injected player, the copied-frame use-after-free
regression, overlay lifecycle, **finished-vs-aborted close reasons**) and
`tests/unit/test_snapshot_fades.py` (**independent fade-out clock**, embedded
`fade_out_seconds` round-trip + in-place PNG rewrite, remembered capture
defaults, the headless half of the edit action).


---

### 6.20 Scene triggers — events, zones & ambient sound (`mindmap/game/` + `app/game.py`, 2026-12-23; §6.20b clicks + condition gates, 2026-12-25)

The game-mode layer: **rules stored in the scene file** watch the overlay
lifecycle (§6.18) and the camera, and run actions — restyle nodes after a
video played, chain the next snapshot, wake ambience when the player walks
into a region. The scene.json codec carries them as the additive top-level
**`triggers`** key (§10): the web app ignores it, old scenes decode unchanged,
and the key is only written when rules exist (byte-stable saves otherwise).

**Rule shape** (everything optional except `on.event` + ≥1 valid `do` action;
`mindmap/game/triggers.py::norm_triggers` sanitises — malformed rules or
actions are DROPPED, never fatal, same discipline as `norm_plane`):

```json
{"uid": "intro", "name": "wake the dragon after the clip", "enabled": true,
 "on": {"event": "overlay.closed", "video": "intro.mp4"},
 "when": [{"cond": "rule_fired", "rule": "t-unlock", "want": true}],
 "do": [
   {"action": "set_attr", "target": "drgn", "attr": "color", "value": "#ff2200"},
   {"action": "load_snapshot", "path": "shots/beast.png"},
   {"action": "ambient", "file": "assets/audio/cave.ogg", "volume": 0.5, "fade_ms": 1500},
   {"action": "sfx", "file": "assets/audio/roar.ogg", "volume": 1.0}],
 "once": false, "cooldown_ms": 3000}
```

> **Armed only in GAME MODE (2026-12-26):** the engine plays its rules only
> while the window is in GAME MODE (runtime **F6** / File ▸ Game Mode, §6.22);
> in the editor `viewport.triggers` still edits live, but the engine stays
> cold (the zone boxes preview shows neutral phases). Flipping INTO game mode
> arms the rules and feeds `scene.loaded` too — the flip doubles as
> press-start; flipping back disarms and fades the ambient out.

- **Events** (`on.event`):
  * `overlay.closed` — a replay ended **naturally** (Esc/click aborts are
    filtered out by the window glue, per the locked decision; decode errors
    count as aborted). Payload carries the clip path.
  * `overlay.started` — the fade completed and the clip rolled.
  * `scene.loaded` — fires once per scene open (intro ambience, dress-up).
  * `zone` — camera-volume rule, evaluated per frame (§8 pump): see below.
  * `click.object` — **2026-12-25 (§6.20b)**: a GAME-MODE left-click picked a
    topic or GLB/splat asset (hidden/locked entities fall through the ray as
    always). Payload: `{"kind", "target" (uid), "name"}`.
  * `click.zone` — **2026-12-25 (§6.20b)**: a click landed on a trigger-zone
    **box face with the camera OUTSIDE the box** — the box acts as an
    invisible button (nearest-entry wins against objects; the click also
    selects the zone as usual). Payload: `{"zone" (uid), "name"}`. A rule
    matches its OWN box (it carries its own `bbox`) or any box via the
    `on.target` filter (a pure listener has no bbox); norm_triggers drops a
    click.zone rule with neither.
- **Subject filter** `on.video` (overlay events): basename match
  (case-insensitive substring, `"*"` = any clip) — so a scene can react to
  one specific playback. `on.target` (click events, 2026-12-25): same
  leniency against the picked uid / label / zone uid.
- **Zone rules** (`"event": "zone"`): `on.bbox = {"min": [x,y,z], "max": …}`
  world AABB tested against the **camera position**; optional
  `on.facing = {"azimuth_deg": 90, "tolerance_deg": 25, "elevation_deg": 0}`
  constrains WHERE THE CAMERA LOOKS — azimuth 0 = toward −Z, CCW-positive,
  compared as the angle between the forward vector (camera→target) and the
  desired direction, so the ±180° seam can't misfire; `elevation_deg` absent
  means horizontal-only (pitch ignored). `on.dwell_ms` = how long the test
  must hold continuously (losing facing before it lands restarts the clock);
  the rule then fires once per visit and re-arms when the camera LEAVES the
  box. `on.exit: true` flips the fire edge: it triggers on leaving a
  completed visit — pair them for "ambience in / ambience out".
- **Conditions** (`when: [...]`, 2026-12-25, §6.20b): every entry must hold at
  the **fire moment** or the fire is suppressed **without consuming anything**
  — `once` stays unused, no cooldown timestamp, and an enter-zone rule stays
  **armed**, retrying each frame while the visit holds (its preview box turns
  violet = `wait`). Two kinds (`mindmap/game/conditions.py`, sanitised TOTAL):
  * `{"cond": "rule_fired", "rule": "<uid>", "want": true}` — sequencing
    gates over the engine's per-rule firing state (`want: false` = "must not
    have fired yet"); uids of removed rules simply read "not fired".
  * `{"cond": "attr", "target": "<uid|label>", "attr": "visible", "op": "==",
    "value": true}` — live entity state through the app-side observer:
    targets resolve like `set_attr`'s (uid → label/name), ops `== != < <= >
    >=`; colours compare canonically in any spelling (`#f00`, `#ff0000`,
    `[1,0,0]` all match); un-stored keys answer their render defaults
    (`visible: true`, `brightness: 1` …); unknown entity/attr, a raising
    observer or a nonsensical comparison ⇒ just false — never fatal.
- **Loop guards**: `once` (max one fire per scene session) and `cooldown_ms`
  (min gap) — a rule that loads a snapshot whose end feeds the next rule is
  safe by construction. Rules reset their state on every scene load.
- **Actions** (dispatch registry owned by MainWindow; unknown names and
  raising actions only land in the status bar — a game must not crash on
  data):
  * `set_attr` — one undoable (`Ctrl+Z`) edit of a topic/asset/splat node:
    `target` resolves by **uid first, then exact label text / asset name**;
    attrs: `color` (base colour, component overrides cleared), `text_color`,
    `light_color` (single overrides, codec contract `#rrggbb`/rgb01),
    `message`, `pos`, `rot`, `scale`, `light_off`, `light_intensity`,
    `text_size`, `glitch`; assets additionally `visible`, `has_light`,
    `brightness`/`gamma`/`contrast`/`saturation`. Changes render live, persist
    through SAVE and refresh the outliner.
  * `load_snapshot` — replays a PNG (metadata selector + sibling video,
    §6.18) **without a dialog**; path scene-dir-relative like assets.
  * `ambient` — looping track on the one ambient channel (`file: ""` = stop);
    swaps **crossfade** with a QtMultimedia volume ramp (`fade_ms`).
  * `sfx` — one-shot from a pool of 4 recycled voices (oldest stolen when
    full). Missing files log + no-op.
- **Wiring**: `app/game.py::TriggersMixin` (composed into MainWindow) owns the
  `TriggerEngine` + `app/audio.py::AudioBus`; the viewport stays engine-
  agnostic behind three callbacks — `vp.on_overlay_event(name, payload)` fired
  by the overlay pump (`app/video_overlay.py`), `vp.on_camera_poll(now_ms)`
  from the 16 ms `_tick` (early-out via `poll_wanted()` when no zone rules
  exist) and, since 2026-12-25, `vp.on_scene_click(name, payload)` fired by
  the extracted left-click pipeline (`PickMixin.select_with_click`,
  `viewport.py` being at its line cap); the engine's `when`-gates read scene
  state through `TriggersMixin._game_observe`. Rules re-arm and ambient
  hard-stops on every scene load; nothing runs while a scene stream is still
  building — nor outside GAME MODE (§6.22 runtime switch).
- **Audio kill switch**: `MINDMAP_NO_SOUND=1` (§1) constructs a silent bus —
  every call no-ops; the CI default.
- **Copy-paste recipes** live in `docs/gameActionExamples.md` (whole-rule
  examples: post-video node wake-up, zone ambience in/out pairs, look-gated
  snapshot chains).
- **Editing rules without JSON (2026-12-23, same day):** see the Authoring
  dialog + Zone preview bullets below.

---

**Authoring & zone editing**

- **Authoring dialog (Edit ▸ Scene Triggers…; `app/trigger_ui.py`):** a modeless manager — rule list (add zone / add event / **add button** (2026-12-25: a click.zone rule whose OWN box is the clickable region, parked on the camera) / duplicate / delete), a form for the CONDITION (event + video/subject filter,
  enabled/once/cooldown, zone center+size, facing cone, dwell, exit) and,
  since 2026-12-25, **condition form rows** for the `when` gates
  (`trigger_ui_conds.py`: `rule fired` / `rule NOT fired` with a rule
  dropdown, or `attribute` with target + attribute + op + value; Apply
  refuses incomplete rows) and a **validated JSON editor for the actions** (the action set stays open-ended;
  unknown action names are listed and rejected with the valid set, broken JSON
  says why, and nothing half-applied reaches the engine). Two capture buttons
  read the LIVE camera: **From camera** parks the zone box on the current
  position, **From view** captures where you're looking (azimuth + pitch) into
  the facing cone — aim, click, done. Apply writes `viewport.triggers` +
  re-arms the running engine immediately — **but since 2026-12-26 the engine
  only plays in GAME MODE**: author in the editor, press **F6** to play the
  rules live (the flip feeds `scene.loaded` — press-start), F6 back to keep
  editing;
  persistence is the ordinary SAVE / `Ctrl+U`. Rule edits are NOT an undo
  step (§13).
- **Zone preview boxes (`F7`; `ZonePreviewMixin` in `app/viewport_diag.py`):**
  every zone rule draws a depth-tested wireframe box ~10 px THICK — a small
  screen-space fat-line ribbon shader (`_ZONE_VERT`: each edge ships both
  endpoints + a side flag, the perpendicular is computed aspect-corrected and
  applied as a constant-PIXEL NDC offset; `glLineWidth > 1` is a silent no-op
  on NVIDIA, hence the triangles) — colour is the live engine phase from
  `TriggerEngine.zone_vis()` (cyan armed · amber dwell-accumulating ·
  green visit-complete · **violet wait = visit done but a `when` gate blocks
  it** · red cooldown · grey disabled · magenta for the rule
  currently selected), pushed from the per-frame camera poll so walking
  the zone in `/` mode animates the state in real time. Boxes show whenever
  the dialog is open (even with F7 off); the dialog's spinboxes repaint the
  box live while dragging values. Since 2026-12-25 the boxes list includes
  click.zone rules that carry their own button box; in GAME MODE every such
  box is also an invisible pick target (§6.20b), while engine phases stay
  cold in the editor since 2026-12-26 (phase colours come alive in GAME MODE).
- **Zones are scene objects you can grab (2026-12-23):** the **Outliner**
  gained a **Triggers** group — one dashed-cyan `Zone` row per zone rule
  (tooltip: uid, bbox extents, dwell; italic when disabled). Clicking the row
  selects the zone (`_sel kind "zone"`), the box turns magenta, and the
  **transform gizmo attaches**: `w` drags the box center, `r`-scale resizes
  it about the center (`ZoneAdapter` in `render/sceneops.py` maps gizmo
  pos/scale onto the bbox, clamps a 0.2 minimum extent, drops rotation —
  zones are axis-aligned), `f`/double-click flies to it, and **Delete**
  removes the rule (the live engine re-arms via `on_triggers_changed`, the
  open dialog follows). Bbox edits write the SAME lists the engine rules
  alias, so a drag retargets the rule instantly — no re-arm, dwell states
  keep running. The dialog re-reads its spinboxes whenever it regains focus,
  so gizmo drags never leave stale numbers. Undo still does NOT cover rule
  edits (§13).

Tests: `tests/unit/test_triggers.py` (schema total-sanitisation, event
matching + video filter, once/cooldown, error isolation, zone dwell/re-arm/
facing-wrap/exit edges, **click events + `on.target` subject filters, `when`
condition sanitisation/gating/no-consumption, zone `wait`-phase retry, and
the window-side click report + invisible-button pick** — codec round-trip +
legacy inertness, window glue incl.
undoable set_attr and aborted-overlay silence, `zone_vis` phases),
`tests/unit/test_audio.py` (fake-player ramps, crossfade swap, pool
recycling/steal, mute) and `tests/unit/test_trigger_ui.py` (dialog:
capture-from-camera/apply/reject paths, duplicate/delete, selection→preview
focus, F7 wiring, single-instance + scene-reload tracking; **Add-button,
listener-target switch, condition-row round-trip + rejection, and the
game-mode-only arming round-trip**; `ZoneAdapter`
center/size mapping + in-place aliasing to the live engine, outliner Triggers
rows + select bridge, Delete-key removal with engine re-arm, undo-restore of
a zone selection, and a REAL-GL proof that the fat-line shader compiles and
rasterises ~10 px edges — skipped where no GL context exists).

---

### 6.19 Image planes — Maya-style `imagePlane` entity (File / Edit ▸ …, 2026-12-23)

The rotoscope workflow: an F9 snapshot is edited with an image model
(nano banana) and reloaded so GLB assets can be **lined up against the
edited pixels** while the camera sits at the snapshot pose. The scene carries
**ONE** image plane — an `imagePlane` entity conceptually parented to the
render camera.

- **File ▸ Load Image Plane…** picks the PNG (any PNG/JPG/BMP/WEBP — edited
  files work because **no embedded metadata is required**). The pixels become
  a camera-locked backdrop at 50 % opacity; the outliner row + status name it
  by the **PNG file name** (e.g. `snapshot.png`). If the PNG still carries the
  `MindMapCamera` tEXt chunk (an un-edited F9 capture), the full snapshot
  state is honoured first: `apply_meta` (clip planes, fog/shadow flags, free-
  zoom band) and the camera **WALKS to the exact capture pose** — the same
  eased glide the video replay uses.
- **What "fits exactly how the video overlay would play" means:** the plane is
  the *same* screen-locked full-bleed quad the snapshot replay composites —
  shared `VERT_OVERLAY`/`FRAG_OVERLAY` (flip-V, `SRC_ALPHA` blend, depth off),
  painted from the post chain in `viewport_postfx.py` **right before** the
  video-overlay hook. So the plane's pixels land identically to the replayed
  video at any window size/aspect, fog/SAO/glitch cannot touch it, and an F9
  grab or the replay includes/covers it exactly like the overlay (the video,
  when playing, paints ON TOP of the plane).
- **Parented to the camera, not selectable in the viewport:** the pass is
  glued to the camera framing forever (orbit/dolly/pan slide the WORLD under
  it, the image stays), which is how Maya's parented imagePlane reads through
  its own camera. The record lives outside `asset_nodes`, so ray-picking,
  the gizmo, duplicate and fly-to ignore it by construction. Its **only**
  selectable surface is its outliner row — the **CAMERA** group (amber
  framed-picture glyph, Type `Image Plane`, tooltip = file · opacity · pixel
  size), nested as the camera's child. Selecting the row detaches the gizmo;
  double-click does NOT fly.
- **Opacity (adjustable) + visibility:** **Edit ▸ Image Plane…** opens the
  manager dialog — *Show plane* checkbox + a live **Opacity slider (0–100 %)**
  + **Replace PNG…** + **Remove plane**. Edits preview straight into the live
  record inside ONE undo scope (tone-popup gesture pattern): OK commits a
  single undo step, Cancel/Esc reverts uncommitted values. With no plane
  loaded the same menu entry jumps straight to loading one. `Delete` on the
  selected row removes the plane (status `removed image plane '…'`; undo
  restores it with its original uid).
- **Persistence:** the scene saves the additive `"image_plane"` key (§10;
  `{uid, file, name, opacity, visible, w, h}` + the §6.17 knowledge fields,
  `io/scene_json.norm_plane` keeps readers total). `file` follows the
  scene-relative-path convention (stored relative to the scene folder when
  inside it, absolute otherwise; resolution falls back to the scene dir like
  assets). Undo/redo snapshot the plane (add / opacity / visibility / delete
  are each one step, and loading a scene replaces the plane instead).
  `k` (§6.17) works on the plane row too.
- **GL lifecycle (D24):** pixels decode only in paint (`snapshot.load_rgba` →
  one RGBA texture cached per uid); hiding the row skips the draw; a uid
  change releases the old texture right there in paint; a vanished/broken file
  warns ONCE per uid instead of spamming every frame. Re-loading the same
  scene keeps the uid → the texture stays warm; **loading a new PNG always
  makes a fresh uid**, so replaced pixels always reload.

Tests: `tests/unit/test_image_plane.py` (codec totals/clamps + legacy-key
inertness, scene-relative path store + resolve, single-plane replace with
fresh uid, undo/redo one-step-per-gesture incl. selection restore, paint-hook
parity: draws once per uid / hidden & alpha-0 skip / texture release on
replace / warn-once dead file, gizmo-detached selection, real-Viewport
save→load round-trip) plus the CAMERA-group rows in
`tests/unit/test_outliner.py`.

---

### 6.21 Visibility — hide / show (key `h`, 2026-12-23)

(`entities.py` `read_visible`/`write_visible` + `SceneEntity.visible()` /
`set_visible()` / `toggle_visible()`, `app/viewport_actions.py::toggle_visibility`,
`app/keymap.py`, `app/outline_data.py`, `io/scene_json.py`, `htmlexport/build.py`)

- **One shared base-entity attribute.** `visible` lives on `SceneEntity`, so
  topics, GLB assets **and** splat records behave identically with no per-kind
  wiring (the asset manifest's Phase-12 `visible` key IS the flag — GLB and
  splat nodes already stored it, the `h` key simply lifted it onto the base and
  gave topics the same behaviour).
- **`h` toggles the selection**: every topic/GLB/splat among the shift-pick
  buffer **plus** the active selection changes together (one undoable step).
  No selection → status `h: select a topic, GLB or splat first`. Because the
  press routes through the same keymap chain, it also answers **while the
  outliner tree holds focus** — that is the re-show route: a hidden entity is
  gone from ray-picking, but clicking its outliner row re-selects it and `h`
  again brings it back (status `h: <name> -> shown`).
- **Hidden means:** no box, no text label, **no point light** (the shared
  24-light pool skips it), un-pickable by ray, skipped by the splat bundle/LOD
  overlays like any invisible asset. Deliberate quirk: **link arrows/curves to
  a hidden topic keep drawing** (the relationship stays in the map), and the
  selection silhouette still strokes a hidden-but-selected entity so you can
  see what you're about to re-show.
- **Outliner icon (§2):** a hidden row keeps its family glyph **faded under a
  diagonal slash** (dot · portal ring · wire cube · purple diamond · framed
  picture — the kind stays readable), rides the italic muted styling and gains
  the `· hidden` label suffix topics share with assets now; the row tooltip
  hints `select the row and press h to re-show`. The 300 ms scene-signature
  poll includes topic + asset visibility, so the icon flips without a rebuild
  nudge.
- **Persistence:** the codec writes an additive topic `"visible": false` key
  **only while hidden** (§10) — untouched scenes stay byte-stable, a missing
  key means visible, and the old web app ignores the key harmlessly. Asset
  manifest entries keep their existing `visible` field. Undo/redo restores the
  flag like any other edit (`history.py::_TOPIC_FP`).
- **HTML export:** hidden topics drop out of the built scene exactly like
  hidden assets already did (`htmlexport/build.py`) — absent boxes, labels and
  lights in the viewer; their link curves still bake, mirroring the app.
- **Duplicate (`d`)** copies the flag (a hidden topic duplicates hidden).

Tests: `tests/unit/test_visibility.py` (shared base-entity API on all three
kinds, codec round-trip + byte stability + legacy-key inertness, the toggle
action incl. buffer/active/manifest sync, undo one-step, pick/light/label pool
gating, outliner suffix + slashed glyph + signature, export drop, the full
`h` keymap chain through a live window).

---

### 6.22 Game mode — the read-only viewer + runtime player switch (`--game` / `DEPLOY_GAME_MODE` / F6, 2026-12-25, toggle 2026-12-26)

(`app/gamemode.py`, `src/mindmap/deploy.py`, `MainWindow(game_mode=True)`)

Two declaration paths, deliberately **not** env-based (the compile/deploy
environment is not controllable):

- **CLI**: `mindmapapp scene.json --game` (same on `MindMapApp.exe --game`);
  a flagged GUI boot prints `[game] booting in GAME MODE …` first.
- **Deploy global**: flip `DEPLOY_GAME_MODE = True` in
  `src/mindmap/deploy.py` **before building the exe** — the constant compiles
  into the binary, so every shipped copy boots as a viewer. The flag always
  wins; with the flag absent and the constant `False` the app is the normal
  editor.

What changes (everything else behaves exactly as in the editor):

- **The banner is gone**: the header quick-action strip is hidden for good —
  F12 fullscreen only restores chrome that was visible on entry (§2).
- **Menu bar pruned**: Edit / Snapshots / Transform / View / Help vanish with
  every one of their Ctrl/Alt shortcuts, and **File keeps only Load Scene…
  (`Ctrl+O`), Exit (`Ctrl+Q`)** — plus the **Game Mode** switch where it
  exists; dropped actions' shortcuts are cleared
  explicitly so no orphaned chord can still fire.
- **Edits locked** (`Viewport.edit_locked`, default False):
  - bare edit keys (`w e r q +/- d Delete s l c b t k m h o i` and the
    `F9`/`F8` snapshot save/load) answer with
    `game mode: edits are locked (…)` in the status bar and touch nothing;
  - the gizmo starts in pure-select and its **drag path is hard-gated** in
    `mousePressEvent`, so no click can move/rotate/scale anything;
  - double-click link-arrow release is inert (`release_link_arrow` refuses
    while locked);
  - file drag & drop onto the window is refused outright — no asset imports,
    image attaches or video distills;
  - the outliner / attribute-editor docks lose their last route in
    (`Ctrl+G` / `Ctrl+M` shortcuts cleared, header buttons and View menu gone).
- **What stays live**: click + Shift+click selection, **Ctrl+single-click splat
  pivots** (§8/§12), fly-to + `f` frame, poses `[`/`]`, child tours, camera
  orbit/pan/dolly, **walk mode** (`/`), `F12` fullscreen, `F7` trigger preview,
  the diagnostics/LOD overlays (`` ` `` `*` `\` `.` `,`), `v` video jump, the
  scene trigger engine + audio (§6.20) — which since 2026-12-26 **only plays
  in this mode** — and **File ▸ Load Scene…**.
- **Runtime switch (2026-12-26, normal editor boots only):**
  **File ▸ Game Mode** (checkable) or **`F6`** flips the SAME shell between
  editor and player. `enter()` snapshots everything it is about to overwrite —
  menu tree order + every QAction shortcut, the real keymap handlers, banner /
  dock visibility, `edit_locked` / `pure_select` / gizmo state — then applies
  the locks above; `leave()` restores the snapshot exactly (removed menus
  return with their Ctrl-chords, docks re-show only if they were open) and
  disarms the engine. `app/game.py::_game_mode_changed` is the seam: entering
  arms `viewport.triggers` and feeds `scene.loaded` (intro ambience = the
  mode flip), leaving disarms + fades the ambient out, and `vp.game_zones`
  switches the trigger boxes into clickable invisible buttons (§6.20b) only
  while playing. A `--game` / `DEPLOY_GAME_MODE` boot registers **no switch**
  (`window.game_boot`) — shipped viewers stay permanent, and F6 answers with
  the explanation instead.
- One-way only for the flagged boot: an editor-launched window may switch
  back and forth as often as it likes.

Tests: `tests/unit/test_game_mode.py` (flag/deploy resolution, CLI wiring,
banner + menu prune + dead shortcuts, locked edit keys vs. live navigation,
drop refusal, dock-shortcut clearing, **the F6/File toggle round-trip
(menus + handlers restored), the permanent --game refusal, and the
game-mode-only engine arming**).

---

### 6.23 Selection lock — Lock Selected (`Ctrl+K`, 2026-12-25)

(`entities.py` `read_locked`/`write_locked` + `SceneEntity.locked()` /
`set_locked()` / `toggle_locked()`, `app/viewport_actions.py::toggle_locked`,
`app/menubar.py` (Edit ▸ Lock Selected, `Ctrl+K`), `app/viewport_pick.py`,
`app/outline_data.py`, `io/scene_json.py`, `game/triggers.py`,
`assets/manifest.py`, `htmlexport/build.py` + `static/mm-pick.js`)

- **One shared base-entity attribute.** `locked` is a plain bool on
  `SceneEntity`, so **topics, GLB assets and splat records** inherit it with no
  per-kind wiring (duplicate `d` copies it, like `visible`). **Trigger zones**
  are plain rule dicts, not SceneEntity subclasses — they share the exact same
  key through the `read_locked`/`write_locked` mapping helpers, so the feature
  behaves identically there too.
- **Locked means one thing: the viewport ray-pick skips it.** Clicks,
  Shift multi-select and double-click fly-throughs pass over a locked
  topic/GLB/splat as if it weren't there. A locked **splat also leaves the
  splat-occlusion and click-cycle pools**, so entities embedded inside the
  capture stay clickable (the same mechanism that keeps an environment capture
  from swallowing its contents). Everything else is untouched: painting,
  labels, point lights, LOD overlays, culling and the HTML export keep the
  entity.
- **The outliner row stays fully selectable** — deliberately, that is the
  re-unlock route: click the row (the pick-apply path bypasses the ray filter),
  press `Ctrl+K` again, done. Locked rows carry a **`· locked` label suffix +
  tooltip hint** (topics, assets and zones alike) but stay un-muted — unlike a
  hidden row, a locked row's entity is right there in the viewport. The
  300 ms scene-signature poll includes the flag, so the suffix flips without a
  rebuild nudge.
- **`Ctrl+K` / Edit ▸ Lock Selected** (added 2026-12-25). Per the D25 rule bare
  keys belong to `app/keymap.py` — `k` is already the Notes/Tags/Documents
  panel — so the chord rides the **menu QAction's shortcut** like every other
  `Ctrl+` edit (`window.keyPressEvent` forwards Ctrl-chords to Qt). The toggle
  takes the **shift-pick buffer plus the active selection** in one undoable
  step; a selected trigger zone rides along. No selection → status
  `Ctrl+K: select a topic, GLB, splat or zone first`. In GAME MODE the Edit
  menu (and with it the chord) is pruned, as for all edits (§6.22).
- **Persistence (additive, byte-stable):** the codec writes a topic
  `"locked": true` key **only while locked** (§10); a missing key means
  unlocked and the web ignores the flag. Asset manifest entries carry a plain
  `"locked"` bool through `manifest.normalize` + `nodes_to_manifest` (like
  `visible`), and `norm_triggers` keeps a locked **zone rule**'s flag — emitted
  only while locked, so rule bytes stay stable otherwise.
- **Undo/redo:** `locked` joined the topic + asset fingerprint fields
  (`history.py`), so locking/unlocking is one undo step. Quirk: trigger rules
  are outside the undo snapshot entirely (§6.20) — a zone lock is saved with
  the scene but not undone by `Ctrl+Z`.
- **HTML export parity:** locked topics/assets stay **in** the viewer (painted,
  sub-scene links intact) but carry the `locked` flag, and `mm-pick.js` skips
  them in both pick loops — click-through exactly like the app. Deliberate:
  the walk-mode **Ctrl+click splat pivot** (§8/§12) is a camera gesture, not a
  selection, so it still works on locked splats.

Tests: `tests/unit/test_locked.py` (shared base-entity API on all three kinds +
the plain-dict zone path, codec round-trip + byte stability + legacy-key
inertness, manifest + norm_triggers persistence, the toggle action incl.
buffer/active/zone/manifest sync, undo one-step, topic/GLB/splat pick skips +
the splat cycle pool, outliner suffix + signature + the locked-row-selectable
contract, export flag passthrough, and the window-level Ctrl+K QAction chain).

---

## 7. GLB assets & Gaussian splats

(`viewport_assets.py`, `viewport_asset_job.py`, `viewport_splats.py`, `assets/`, `AssetImportDialog`)

- **Import**: `ADD 3D` button (multi-select) · drag-and-drop `.glb`/`.ply`/`.splat`
  onto the window · `--assets DIR` CLI · `"assets"` manifest inside `scene.json` ·
  `MINDMAP_ADDGLB` env. Placed at the insertion marker.
- **Per-file import prompt**: attach a Light?, add a Text label (+text),
  Brightness slider 0.5×–2.5×. Cancel keeps defaults — import never blocks.
- **Pipeline**: trimesh/pygltflib parsing, mipmapped textures, automatic
  ground-seating (computed `seat_lift`, never mutating authored transforms —
  repeated save→load cycles keep assets exactly in place, D21), SHA1 geometry
  dedupe, VRAM-budgeted LRU GPU cache with cooldown + CPU-retained re-upload,
  per-frame camera-frustum culling (200-asset scene ≈16 ms/frame, 41 drawn /
  159 culled). Bad/Draco files — and un-replaced text-to-3D **stubs** (§7.2,
  `assets.glb.STUB_SHA1`) — are **quarantined**, reported in the status bar.
- **Threaded decode** (2026-12-22, `app/viewport_asset_job.py`): a GLB parse
  (~0.1 s per 12 MB model, plus a one-time ~1.6 s `import trimesh`) no longer
  runs inside `paintGL` — it runs on a 2-thread `QThreadPool`; each frame only
  *starts* jobs and *ingests* finished ones, so opening `monkeyPaw.json`
  (4 × 10-13 MB GLBs) streams the models in over ~2 s with the UI fully
  live (was a ~2 s hard freeze). First-draw GPU **uploads are frame-budgeted**
  too (`GLB_UPLOAD_BUDGET_MS = 50`): a freshly-ready model appears over the
  next few frames instead of one stuttering frame. `--screenshot`/grab frames
  upload everything at once, so captures never catch a half-uploaded asset;
  HTML export and CI drains (`_asset_pump(budget=N)`, N>2) keep the old
  synchronous start-all-and-wait semantics. The progress wheel now lists an
  in-flight GLB as `loading` (was `queued` until the whole decode finished).
- **Interactive** (D20): click-select (silhouette stroke, §4/§9), gizmo move/
  rotate/scale, double-click fly-to, `d` duplicate, `Delete` remove, `c`
  colors (the Box row hides on assets — image grading lives in the **Tone
  popup** `b`, §6.4b), `t` label, `l` light — everything a topic can do.
- Manifests persist additively inside `scene.json` under `"assets"` — the old
  web app ignores the key harmlessly, so files stay bidirectionally compatible.
  Each entry now also carries a stable additive `"uid"` (see §6.12): an asset
  keeps one identity across save/load, which is what image-attachment sidecars
  link to. `d` duplicates still mint a fresh uid (attachments are not copied).
- **Legacy self-heal** (D23): files saved by an early buggy build carrying a
  baked-in ground lift are detected and stripped on load ("auto-healed N
  legacy asset lift(s)" in the status bar).

### 7.1 Gaussian splat captures (`.ply` / `.splat`)

(`app/viewport_splats.py`, `assets/splat.py`, `render/splatsort.py`,
`render/splatpack.py` (texture layout, shared with the HTML export),
`render/splatgpu.py`, shaders `VERT_SPLAT`/`FRAG_SPLAT`; viewer twin:
`htmlexport/static/mm-splat.js` + the splat GLSL in `mm-shaders.js`)

- **What**: 3D Gaussian Splatting captures — photoreal point-cloud "photos"
  rendered as depth-sorted anisotropic gaussians (EWA splatting, SH bands
  0–3; the band count is `splat.sh_degree` in `config/mindmap.json`, default
  3 = full). Measured on `dragon.ply` (395k splats, GPU texture bytes incl.
  the attribute texture): degree 3 = 232 B/splat, 2 = 76 %, 1 = 59 %, 0 = 45 %
  of that. The HTML export always bakes full degree 3 (the config does not
  change exported files). Import the same way as GLBs (`ADD 3D`, drop, `--assets`,
  `MINDMAP_ADDGLB`); manifest entries are distinguished by
  `"kind": "splat"` (auto-detected from the `.ply`/`.splat` extension).
- **Formats**: standard 3DGS binary `.ply` (INRIA/Postshot layout, full or
  DC-only SH) and antimatter15 `.splat` (32 B records, or legacy 16 B ones
  rendered as isotropic spheres). PlayCanvas/SuperSplat exports are accepted
  too: their `opacity_linear` attribute (linear alpha, sometimes alongside
  `opacity`, sometimes above 1 after decimation/merging — used in preference
  and clamped) is honoured, so files from the PlayCanvas splat library load
  as-is. Y-down captures are auto-flipped upright
  and origin-normalized at decode (re-centred on the **median** splat centre,
   not the bbox mid); `f_rest` stays in the capture frame so
  view-dependent colour matches the source renderer. (`.ksplat`/`.spz`
  remain future options — every exporter toolchain round-trips through the
  two supported containers. PlayCanvas's *compressed* `.ply` variant —
  u16/u8-quantised attributes — is not yet recognised.)
- **Import auto-fit**: capture units are arbitrary (a tabletop scan and a
  piazza differ ~1000×), so a freshly imported splat replaces the 100.0 GLB
  entry default with a scale that fits the capture's **robust (p1–p99) extent**
  to `SPLAT_FIT_EXTENT` scene units (default 280, in `viewport_splats.py`),
  computed once when the payload finishes decoding. Grounding uses the same
  robust stats (p1 floor), so the few percent of stray "floater" splats common
  in store captures (piazzo spans 736 raw units but its dense mass is ~13)
  neither dwarf the subject nor float it thousands of units into the air. The
  node world AABB — framing (`f`, §8), fly-to, click-picking, selection outline,
  inter-capture draw order, culling) — derives from the same robust box, so
  "frame/fly to" lands on the visible subject, not on floater-inflated empty space. The result persists in
  `scene.json` via an additive `"auto_fitted": true` flag so later gizmo/
  authored scales are never silently refit; scenes saved before this feature
  (still at the untouched 100.0 default) are healed once on next load — the
  same spirit as the D23 legacy-lift strip above.
- **Entity parity**: splats are full asset entities — click-select, gizmo
  move/rotate/scale, `d` duplicate, `Delete`, titles (`t`), image
  attachments (§6.12), optional point lights (`l`), colours (`c`) and the
  **Tone popup** (`b` — brightness/gamma/contrast/saturation applied to the
  capture colours through the splat shader's `u_tone`, §6.4b), sub-scene
  links, and undo, all through the same `asset_nodes` machinery. Click-select
  obeys the §4 splat overlap rule: topics and GLB assets embedded in a
  cluster's AABB win over the cluster itself.
- **Single-splat face picking** (`app/viewport_splat_pick.py`, walk mode
  Ctrl+click, §8): beyond the AABB click-select, a dedicated ray-vs-centres
  scan resolves the ONE Gaussian under the cursor — every visible capture and
  SOG bundle chunk with resident CPU centres is chunk-scanned (1M rows) against
  its own world-transformed `center`/`scale`/`alpha` arrays and hard-bbox
  pre-rejected. Hit radius = 2× the splat's **volume-equivalent** world sigma
  (geometric mean of the semi-axes — not the largest axis, which let needle
  splats sphere-grab rays far from their centres), floored by a 4 px
  sub-pixel tolerance; a pick-only **alpha floor of 0.25** (well above the
  0.008 draw cut) keeps gossamer floaters from stealing the visible surface.
  Among the front shell — hits within 6 % of ray distance (or 8 px) of the
  very front — the splat whose CENTRE sits most under the ray wins, so the
  point lands under the cursor instead of on a grazing splat; the same
  front-shell + centring merge runs across payloads. The status line reports
  the chosen point's screen error in px, and `MINDMAP_SPLAT_PICK_DEBUG=1`
  logs it plus the splat index, depth and lateral distance to stderr. The
  returned point is the splat centre in
  WORLD space — not the asset root, which sits at the capture
  median by design.
- **Pipeline**: streamed decode with a per-frame budget — bytes **and** wall
  clock (`SPLAT_PUMP_BYTES` 6 MB, `SPLAT_PUMP_GRAIN` 1 MB steps,
  `SPLAT_PUMP_MS` 8 ms), so a gigabyte PLY streams at frame rate instead of
  eating the paint; ~0.3 s for a 395 k-splat capture. SHA1 dedupe, a
  VRAM-budgeted LRU cache of GPU texture packs (RGBA32F core / RGBA16F shape
  + SH, texel-fetch instanced quads — GL 3.3-safe), frustum culling per node,
  and a **GL 4.3 compute counting-sort (deterministic, two-level)** re-sorting 5M splats entirely
  on-device (no main-thread work; the permutation is written straight into
  the instance order VBO; the survivor count goes straight into an indirect
  draw command, so no readback is needed). The launcher requests a GL 4.3
  core context (`app/main.py`), so the compute sorter is active on any driver
  that provides it. On pre-4.3 drivers the viewport falls back to a CPU
  bucket sort, re-run only while the camera moves.
- **Per-frame visibility cull (splat plan M6)**: the counting sort's minmax
  pass doubles as a visibility prep. Each splat is tested against the camera —
  near plane, alpha cut, its own capped screen radius against the frustum with
  a radius-sized margin (`SPLAT_MARGIN`, generous enough for the quad corner
  reach, so nothing that paints is dropped) and a sub-pixel floor
  (`SPLAT_MIN_PX`) — and survivors are packed at the head of the order buffer
  in far-first order while the tail keeps the `CULL_SLOT` sentinel (-1), which
  `VERT_SPLAT` rejects with one integer compare *before* any texture fetch.
  Roughly half of a capture sits behind the viewer at any moment, so those
  instances stop costing anything; the same mask runs in the numpy sorter, so
  the CPU fallback gets it too (`splatsort.visible_mask`, also the GPU
  oracle). `asset_stats["splat_drawn"]` counts nodes drawn.
- **Instance compaction (F1, step 1)**: the scan dispatch writes the survivor
  total straight into the `instanceCount` of a per-node DrawArraysIndirect
  command (`buf_cmd`), and the draw is issued with `render_indirect`, so the
  GPU sizes the draw itself. There is no CPU readback and no stale cap: the
  draw uses exactly the survivors of the sort that produced the order. Slots
  past the survivor head are CULL_SLOT sentinels anyway. The CPU-sort path
  writes the same command with its exact `kept_count()`.
- **Sort hysteresis (step 1)**: a node is re-sorted only when the eye has
  turned more than 1° or moved more than 1% of its distance from the node
  (`splatsort.view_resort_needed`). Small orbit steps reuse the order. The
  cull is padded by 2° of screen slack (`pad_px`, both sorters), so splats
  that enter the frame during the reused interval are still kept. Measured
  with `scripts/bench_splat_fps.py splat_scene.json` on an RTX 2060 (GL 4.3,
  harness 1280×760): static 20.6 → 20.0 ms; orbit p50 35.7 → 24.1 ms, p95
  37.8 → 36.1 ms.
- **Attribute pre-pass + slim vertex program (F3) — ON in the app (GPU sorter
  path)**: the app draws splats with `VERT_SPLAT_ATTR` whenever the GPU sorter
  runs (`viewport_splats._paint_splats`, `slim = _gpu_sorter is not None`). The
  slim path bakes screen positions at sort time, so it re-sorts on **any**
  change to what it baked in: the view, the model matrix, the projection
  (`mvp`), the viewport size, the eye and the live `min_px` gate (`_slim_key`).
  It does not use the 1°/1% hysteresis gate, which would reuse a stale texture
  (the orbit shimmer/lag bug the fat path avoids). The fat path keeps the
  hysteresis and is used by the CPU sorter fallback. Measured on the RTX 2060
  at 5M (`scripts/bench_splat_fps.py splat_scene.json`, GPU 4-19% other load,
  not a clean reading): static ~33.7 → 17.0 ms (58-59 fps); orbit p50 ~58 →
  40.5 ms (24.6-24.8 fps), p95 42.2 ms. Orbit does not reach 60 fps yet: every
  camera move re-runs the exact 5M sort (~22 ms GPU) and the draw is ~17 ms.
  Original F3 design: with the compute sorter
  active, the prep dispatch also evaluates the whole per-splat pipeline —
  clip pos, 3D→2D covariance conic, eigen quad basis, **full SH-3
  view-dependent colour**, alpha, fog distance — once per splat in coalesced
  linear order, packing 4× RGBA32F per splat into a lazily-allocated attr
  texture (`render/splatattr.py`, +64 B/splat counted in `gpu_bytes`). The
  draw then uses the slim `VERT_SPLAT_ATTR`: four texelFetches and a corner
  offset per vertex — no per-vertex `inverse()`, no covariance maths, no SH
  sum, none of it repeated ×4 per quad — while `FRAG_SPLAT` is shared
  unchanged (pixels, the coverage attachment, fog and the HTML-export
  shader contract all hold; a GPU test renders one cloud through both
  programs and gates the difference). Pre-4.3 drivers and the exporter keep
  the fat vertex program verbatim. Attrs refresh with every re-sort, so a
  record's first paint after upload forces a sort before the slim path is
  trusted (`_attr_valid`, part of the staleness test).
- **View ▸ Splat detail (F2/F4)**: exclusive radio submenu — *Full detail*
  (0.35 px, the shipped look and the default), *Balanced (1 px)*, *Fast
  (2 px)*, *Adaptive 60 fps*, *Adaptive 120 fps*. The live gate
  `viewport.splat_min_px` feeds both sorters' cull (`u_min_px` on the GPU,
  `visible_mask(min_px=…)` on the CPU), so the survivor head — and with it
  the draw. Adaptive modes start at Full and steer toward a drawn-splat
  budget (2.4M for Adaptive 60 / 1.1M for Adaptive 120). **Which lever moves
  depends on the scene:** a LOD-bundle scene steers the effective **LOD budget**
  (`_splat_budget_scale`, floored at 1.5% of `splat.lod_budget`); a per-record-only
  scene steers the `splat_min_px` gate (clamped 0.35–4 px) as before. The
  controller reads survivor counts back from the GPU only in the adaptive modes,
  once every 8 paints (fixed modes never read back).
  **Ratchet, not spring (2026-12-24, flight-replay diagnosis):** the old
  symmetric ±25 %/×1.35 loop with zero cooldown outran the seconds-slow decode
  pipeline — the budget saw-toothed 0.8 M↔5 M splats at ~8 s, `stuck` spiked
  past 150 every swing, and the frame got worse than the frozen mix it replaced.
  Over-target now coarsens ×1.35 **immediately** (coarser switches ride warm
  records — no decodes), while every quality **raise is slow**: ×1.12 per step,
  one step per 12 survivor samples (~96 paints), gated by the survivor band
  (raise only under target/1.6) and **vetoed by real frame lag** — frame time
  is a veto, not a precondition: a scene with a heavy fixed floor (opaque GLBs,
  post chain) can never show headroom vs an 8.34 ms promise, and demanding it
  locked the budget at its floor (measured: 838 k all-L6 mix at 12.6 ms where
  a 0.79 M partial-detail mix ran 13.3 ms and looked far better). The bundle governor
  also reads a **paint-interval EMA** (`asset_stats.splat_frame_ms`): a scene can
  hold its survivor count yet miss the mode's frame budget (quad size, overdraw,
  post chain), and frame ms > max(22 ms, 1.5×target) coarsens on its own — the
  22 ms trust floor keeps a vsync cap (16.7 ms at 60 Hz) from reading as lag.
  **Learned pacing pin + gate fallback:** the floor is really the LOWEST
  frame-ms EMA the session has shown (stat `splat_ms_pin`) — lag = >1.35× that
  pin AND >1.5× the mode's promise, so a 60 Hz vsync pin never triggers while a
  120 Hz machine genuinely lagging at 13 ms does. When the budget governor is AT
  its floor yet the frame still misses, the adaptive mode walks the
  `splat_min_px` gate up too (`_splat_gate_fallback`, clamped 0.35–4 px, own
  ×1.35 step / 2-sample damp) — the web's performance recipe pairs its budget
  ladder WITH minPixelSize; the gate re-opens toward 0.35 px as soon as the
  budget has headroom again.
  The first controller's ±8%-every-frame chase made every
  gate step re-force a full-payload draw frame during drags (burst-lag;
  regression-tested). The budget labels are sizing targets for current hardware,
  not guarantees on older GPUs. Switching modes drops the per-node sort snapshots
  and resets the governor (including the frame-ms EMA) so the next paint
  re-converges; `asset_stats` gains
  `splat_kept` / `splat_frame_ms` (adaptive modes only) / `splat_min_px` / `splat_budget_scale`.
  **Stability while moving (2026-12-24, user flicker report):** the DRAWN mix
  re-fits only at the move/settle gates (a stable loaded set, no mid-drag
  oscillation; the governor budget is throttled to one refit per 0.6 s (2026-12-24
  flight replay: the old 0.25 s re-rolled ~100 blocks per gate and the decode pool
  could never catch up — persistent `stuck` mid-flight), not the
  earlier unthrottled mid-move bypass that flickered). While the drawn mix is
  frozen during motion, `_prefetch_foreground` requests the **fit's wanted
  level** for the few highest-priority visible blocks (bounded top-6) so the
  foreground loads in the background and switches in once the view settles —
  foreground no longer waits for settle to start loading, and prefetch no longer
  re-loads the heavy L0 records the governor just shed (it used to request the
  *finest present* level unconditionally). **Superseded decodes are cancelled**
  (`_cancel_superseded` in `app/viewport_splat_refine.py`): every refit frees the
  in-flight window (6 decodes) and the worker pool from records the new mix no
  longer wants (queued-only cancels; running decodes finish and land as ordinary
  evictable payloads). The drawn safety net — each block's Stage A coarse record
  and its currently drawn level — is never cancelled.
- **View ▸ Max Splat LOD**: exclusive submenu — *No cap (all levels)* (the default),
  *L1 — no L0 chunks* … *L6 — coarsest only* — sets the FINEST bundle level the LOD
  loader may use (`viewport.splat_lod_max_level`; `set_splat_lod_cap` in
  `app/viewport_splat_lod.py`, entries in `SPLAT_LOD_CAP_ITEMS`). Selecting Lk means
  nothing finer than Lk is ever selected, requested or drawn: the ramp — primary
  level, blend partner and ring boundaries alike — floors per block at its first
  PRESENT level ≥ k (`window_finest` in `assets/sog_lod_rings.py`), so adaptive chunk
  loading transitions between the lowest LOD (the coarsest fallback Stage A always
  loads) and the selected highest detail Lk. On the 7-level heavy bundle **L6 shows
  no high-res chunks at all**; L1 keeps everything except full-resolution L0 records.
  The near-pin gate is rebased on the floor, so a block at the cap is pinned there
  (budget pressure moves it no finer, and the ramp only coarsens past it on budget).
  Tightening the cap mid-session cancels queued decodes and drops unplaced records
  finer than it; blocks keep drawing their current record until a capped one is
  ready (no hole), and the stranded fine payloads drain through the LRU CPU eviction.
  A block with no present level within the window falls back to its own coarsest
  present level instead of vanishing. The CLI flag `mindmapapp scene.json --lod N`
  (0..6) applies this exact cap at boot — `gui()` calls `set_splat_lod_cap(N)`
  before any bundle can load (so the scene streams straight into the capped ramp,
  and later imports stay capped), ticks the matching submenu radio via
  `sync_splat_lod_cap` in `app/menubar.py`, and prints a `[lod]` line. 0 behaves
  like *No cap* (L0 restricts nothing). Out-of-range values abort at argparse
  ("--lod must be 0..6"); with `--export-html` the flag keeps its bake-level
  meaning instead (§6.13).
- **Dispatch barriers (M6 bug fix)**: the compute passes communicate through
  SSBOs, and shader writes to an SSBO are *not* coherent with the next
  dispatch unless the app calls `glMemoryBarrier`. Without it the scan read a
  half-written histogram and the scatter silently lost a third of the splats
  (reproduced: it passed on the first sort and degraded on the 2nd..nth).
  `splatsort_gpu._barrier` resolves the entry point the same way
  `render/splatgpu.py` resolves `glDepthMask` (wglGetProcAddress / libGL) and
  runs it between the four dispatches; drivers without it fall back to a sync.
- **Streamed VRAM upload (M6)**: a 5M capture is ~850 MB of textures. Packing
  and uploading that in one paint measured a **2.06 s frozen frame** on load.
  `SplatGpu` now allocates each texture on the slice that first writes it and
  uploads row-blocks within `SPLAT_UPLOAD_BYTES` / `SPLAT_UPLOAD_MS` (8 ms)
  per paint; the record reports `ready` only when every row landed, and a
  not-ready record draws nothing (so no half-cloud appears). The same 2.06 s
  hitch measured 317 ms after the change, spread over ~10 invisible frames.
- **Exact robust stats in one pass (M6)**: the payload's hard bbox plus the
  p1/p50/p99 markers come from a single `np.partition` per axis
  (`splat._bbox_and_percentiles`) instead of three full strided reductions —
  same numbers (verified against `np.percentile`), 473 ms → 136 ms on the
  last decode step of a 5M capture.
- Benchmark harness: `scripts/bench_splat_sort.py`
  (`splat_sort_ms` / `splat_draw_ms` perf keys; 5M synthetic on an RTX 2060:
  ~4 ms sort incl. the attr pre-pass / 15.2 ms draw / 353 ms CPU-fallback).
  End-to-end scene timing with the whole viewport pipeline:
  `scripts/bench_splat_fps.py`, which runs the real `Viewport` offscreen
  through `QWidget.grab()` — no window on the desktop.
  Measured there on an RTX 2060 at 1600×832 with the 5M `piazzo` capture plus
  a 395 k dragon in view — before F1/F3 → after (same-day baselines first):
  **static 25.97 → 19.99 ms (38.5 → 50.0 fps); orbit Full detail
  29.25 → 25.6 ms (34.2 → 39 fps), with an in-process interleaved A/B
  confirming old-fat-uncapped 28.7 → new 27.0; Balanced 24.2 (41 fps),
  Fast 17.3 (58 fps), Adaptive 120 14.6 ms (68 fps, gate settled at 2.3 px
  with ~1.0M survivors)**. The residual cost is the GPU's blend-raster
  throughput: at ~5.5 ns per drawn quad the pass is primitive-rate-bound,
  which is exactly why the detail dials (fewer quads) rather than the
  shaders are the fps levers on mid-range hardware.
  Oversized quads (e.g. a capture scaled far beyond its native size) are
  capped adaptively at 12.5% of viewport height, which suppresses the
  needle-fringe sparse export shells show when blown up.
- **Paint order (supersedes D-b)**: splats draw AFTER all opaque passes
  (ground, fillers, GLB assets, topics, links, text) and before the gizmo —
  depth-tested, alpha-blended, no depth write. A splat cloud therefore
  blends OVER models behind it, while a nearer model/text occludes the
  splats correctly (matches three.js transparent-object ordering). The scene
  render target carries a second color attachment recording accumulated splat
  coverage; the SAO composite fades occlusion out there, so ambient-occlusion
  shadows never streak across splat surfaces.
- **Selection visual**: splats have no mesh to silhouette, so the selection
  stroke traces their oriented AABB box instead of a snug hull (§13).
- **HTML export (§6.13)**: captures bake into the viewer export through the
  same `render/splatpack.py` texel layout the GPU upload uses; the embedded
  WebGL2 viewer sorts and draws them with a port of this pipeline (CPU
  bucket sort only — no compute sorter in a browser).

### 7.1a SOG LOD bundles (`lod-meta.json`) — phases 1–3, behind `splat.lod_bundles`

(`app/viewport_splat_bundle.py`, `app/viewport_splat_refine.py`, `assets/sog_lod_tree.py`,
`assets/sog_lod.py`, `assets/sog_lod_rings.py` (the ramp oracle;
`assets/sog_lod_select.py` is the old density oracle, still tested but unused in the
viewport); plan: `.opencode/plan/splatLODimplmentation.md`)

- **What**: a PlayCanvas / splat-transform LOD bundle — a folder with
  `lod-meta.json`, a spatial tree and 189 WebP chunk folders — loads as ONE
  splat asset. Turn it on with `"splat": {"lod_bundles": true}` in
  `config/mindmap.json` (restart after editing; off by default). Without it a bundle
  import is quarantined with the reason shown in the status line.
- **Chunk formats**: each chunk's `meta.json` may be SOG version 2 or 3 (splat-transform
  3.13+ writes v3 by default). v3 differs only in its encodings (exp-map rotations, the
  opacity curve, 24-bit SH labels), which the decoder reads. Opacity above 1 (a v3 feature)
  is clamped to 1 on import, like v2. Other versions are still quarantined as
  `only SOG meta versions 2 and 3 are supported`.
- **Importing from the UI**: **ADD 3D** now lists `lod-meta.json` (its own "SOG LOD
  bundle" filter, and in the all-3D filter), and dragging a `lod-meta.json` onto the
  window imports it through the same per-asset prompt as a `.glb`/`.ply`. The asset is
  recorded as a manifest entry `{"kind": "splat", "file": ".../lod-meta.json"}` (the
  entry is recognised as a splat by its file name). `MINDMAP_ADDGLB` also accepts it.
- **Blocks**: the tree's leaves are grouped in tree order into about 256 spatial
  blocks (`assets/sog_lod_blocks.py`; 248 on the heavy bundle, 6 leaves each). A
  block is the unit of GPU records and of LOD choice. Each leaf's slices sit in a
  different chunk file at every level, so a block's record is merged from several
  files.
- **Draw nodes**: every on-screen block paints through a cached per-chunk pseudo
  node (`viewport_splat_bundle._bundle_node`), never the asset node itself — so
  per-node styling must be MIRRORED onto those dicts each frame for the draw
  passes to see it: `cullable` and all four §6.4b **tone keys** ride this path
  (LOD chunks grade with their parent's sliders; 2026-12-22 fix,
  `test_chunk_pseudo_nodes_mirror_the_parent_brightness`).
- **Loading**: the COARSEST LOD level of every block is loaded first (Stage A; the
  heavy bundle: 838,717 splats, ~1.2 s CPU on 4 worker threads) — that coarsest
  record set is the fallback the whole scene is on screen with, and it stays that
  way no matter what **View ▸ Max Splat LOD** is set to (the cap restricts how FAR
  refinement goes the other way, never the fallback). The node is placed
  from a bounded **level-0** sample (262k splats, fixed seed) of the bundle's own
  means textures — not from the coarsest level — so its pivot (median), seat
  (1st-percentile floor) and fit (p1–p99 extent) match what the same capture produces
  as a `.ply`. The sample spans EVERY level-0 chunk: a bounded chunk subset was
  tried (2026-12-24) to speed the open, but it shifts the seat/fit percentiles
  (~5 world units of seat, ~20 % of fit on the heavy bundle) and misaligns GLBs
  authored against the full-sample placement — reverted; load speed comes from
  P4 worker pre-packing instead. (An earlier version placed from the COARSEST level; decimation thins
  the sparse tail that p1/p99 measure, so the bundle loaded ~3 % mis-scaled and
  floated ~10 world units vs the PLY. Placement falls back to the coarsest-level
  stats only if the level-0 means cannot be sampled.) Transform, gizmo, picking and
  auto-fit behave as for a `.ply`. The asset's row in the loading wheel shows the
  fraction decoded.
- **Level choice (Stage B, every paint): a splat-screen-size ramp with spatial blending.**
  Each visible block's continuous detail level is `need + q`, where `need` is the level whose
  average splat projects to about **1 screen pixel** for that block's distance and its own
  splat size (the median splat radius of its coarse record, `sog_lod_rings.level_need`; the
  eye inside a block means `need` 0), and `q` is one global offset bisectioned to the
  smallest value whose drawn total fits `splat.lod_budget` — applied through a **near-pin
  gate** (`q_gate`, `NEAR_KEEP`): blocks whose finest record already projects splats of
  ~1 px or larger (need ~ 0 — the foreground the viewer looks THROUGH) keep that level
  whatever the budget does, so far geometry can no longer pay for foreground blur (an
  ungated q lifted the eye-touching canopy blocks to L1 and their smears stayed smeared).
  **The pin is now budget-enforceable (`fit_ramp_budget`, 2026-12-24 flight-capture
  diagnosis):** the gate made the pin *absolute* — with the eye inside heavy blocks a
  bundle's near pins alone (17 L0 records ≈ 7.6 M splats on the heavy scene) could exceed
  every budget, so the adaptive governor bottomed out at its floor and the drawn count
  stayed multi-million no matter what: 120 fps was unreachable BY CONSTRUCTION. The fit
  now searches a **pin slack**: when even the fully-gated ramp misses the budget, the
  pinned blocks give `slack` levels each (`u = need + q·gate + slack·(1−gate)`, so only
  gated-off blocks pay and far blocks are untouched), the smallest slack that fits wins,
  and the slack releases back one rung per refit only when the fit leaves a 0.6×budget
  margin (no flip-flop under the governor's ×1.35 steps). The budget is a ceiling like
  the supersplat-viewer's — enforceable even on the foreground — while the pin still
  protects the foreground whenever the budget affords it. Perf stat `lod_pin_slack`
  (also shown as `pin N.N` on the OSD budget line); ring boundaries blank the collapsed
  inner levels.
  Decodes are budgeted by the same
  law, so the fit is continuous — no exponential width cliffs like the old ring model, where
  one small refit flung distant blocks from level 2 straight to the coarsest and the near
  cluster's full-resolution records starved every chunk behind them — the heavy scene's
  authored view had 101 of 126 visible blocks stuck at the coarsest level, the "chunks that
  never load"). In the last half of each level step (`BLEND_BAND`) the block **draws both
  records**, cross-faded by distance: the coarser one fades in as its weight `s` ramps 0→1,
  so the boundary sweeps past as a gradient between the 7 LODs instead of popping a chunk
  a full level at a time. The partner record is requested on the pool like any other (it is
  the cheaper, coarser one). `q` only re-fits when it moves by more than 0.15, so a still
  camera keeps its levels. The whole ramp **freezes while the camera moves**
  (P1.5b): levels re-select only after a 30° turn, a 25 % distance change, the view
  settling, or a cap/budget/pose change — mid-drag re-selection was interactive
  flicker (upstream `lodUpdateAngle` behaviour; blocks entering view meanwhile keep
  drawing their warmed records, so the freeze costs no holes). Perf stats:
  `lod_ramp_q` (the fitted offset), `lod_blending`
  (blocks drawing both records right now), `lod_ring_width` (radius of the outermost level
  boundary for a median block), `lod_hist`/`lod_drawn_hist` (level histograms wanted/drawn).
  `splat.lod_density` plays no part (the ramp self-calibrates per block). The projection uses
  each block's robust (p1–p99) box.
  The distance is measured to the block's true box in its own frame (`block_distances`,
  `app/viewport_splat_refine.py`), so a rotated or tilted parent gets the same ramp as at rest;
  before this, the world AABB of the tilted box read up to ~25 % closer and switched blocks to
  finer levels early. Under a **Max Splat LOD** cap the window oracle
  (`window_finest`) floors every block at its first PRESENT level ≥ cap, the
  near-pin gate is rebased on that floor, and `boundary_radii` blanks the inner
  boundaries (with them the `*` ring overlay stops drawing rings for levels the
  cap refuses); selection, blend partner and stats therefore span
  L(cap)..coarsest only, and an ample budget stops refining at the cap.
- **Chunk culling uses the PADDED reach box (edge-pop fix)**: visibility and the
  draw-node box are built from the record's hard centre bbox + a 3σ p95 splat-reach
  pad (`cull_mn/cull_mx` per record in `viewport_splat_bundle._bundle_shift`,
  block-level `st.cull_mn/cull_mx` + `block_cull_boxes` in
  `viewport_splat_refine.py`) — not the tight robust p1–p99 centre box the LOD
  choice still measures. The old robust-box cull dropped whole chunks whose
  splats were still painting: on the heavy bundle 78–100 % of a block's splats
  reach past its robust box (worst on the COARSEST levels, where splats are ~8×
  wider — the L6-cap "chunks popping when I move the camera" report). A coarse
  chunk no longer blinks out at the screen edge while its blur is on screen.
- **Upload pruning is staleness-gated (flicker-hole fix)**: `_bundle_prune_gpu`
  releases a not-ready, unreferenced record only after its GPU entry has sat
  untouched for `PRUNE_STALL_FRAMES` (60) paints. Before, a block whose box
  flickered at the frustum edge had its in-progress upload released every
  out-frame, so re-entry restarted it from 0 % — the block drew nothing while
  not-ready (a hole in the middle of the view) and "popped" back when the
  upload finally finished. Fresh partial uploads now ride out the flicker and
  RESUME; long-stranded records still age out, so the `--screenshot` readiness
  gate (`splat_uploads_done`) still clears. Repro/diag driver:
  `testing/LodDiagnostics/sweep_cap.py` (counts switches, holes and the blocks
  the old cull would have dropped).
- **Drawn records warm-upload before first exposure** (walk-tilt pop fix): the
  paint pass streams every block's DRAWN record eagerly
  (`_bundle_warm_drawn` in `app/viewport_splat_upload.py` — a `SplatUploadMixin`
  split from the bundle module; capped at `WARM_PER_PAINT` = 8 allocations per
  paint inside the shared upload byte/time budget). Records were previously
  touched only once their draw node existed — i.e. when the block first came
  on screen — so a Stage-A chunk that had never been seen entered view
  NOT-READY and drew nothing for a frame or two: chunks "disappearing and
  reappearing" wherever the camera tilted next (measured in walk mode with the
  L6 cap: pop-frames with up to 3 visible blocks stuck uploading while
  `splat_drawn < lod_visible_blocks`). The coarse set is ~90 MB on the heavy
  bundle, so it is pinned warm within ~30 paints of loading and a chunk is
  ready the first frame it is visible — 300 tilt frames, zero hole-frames.
  Probe driver: `testing/LodDiagnostics/walk_pop_probe.py` (loads the real
  scene, enters walk mode, oscillates pitch, counts per-frame holes/switches).
- **Level switches cross-fade (no pop)**: when a block's primary record changes level, the
  record it replaces fades out while the new one fades in over 0.25 s (`FADE_SECONDS`,
  `app/viewport_splat_bundle.py`, `_bundle_fade`; the fade is the `u_fade` alpha multiplier in
  the splat fragment shader; a temporal fade suppresses that frame's spatial blend so the two
  never stack). Both records are drawn during the fade, so the blocks that just switched cost
  double draw for a quarter second. A fade starts only when the old record is still on the GPU.
  Fade-old records are now exempt from the CPU-cache eviction (they were evictable mid-fade,
  which cut a cross-fade short with a visible pop). In the default atlas draw
  mode (§7.1a) fading and blending blocks ride the same single atlas draw at
  their per-slot weight — the old per-block fallback for `_fading` nodes is gone.
  Perf stat `lod_fading` = blocks mid-fade.
- **Refinement without stalls**: every paint that leaves decode, upload, promotion or fade work outstanding schedules the next one (the keep-alive at the end of `_bundle_refine`) — without it a ready record could sit awaiting a promotion that no frame would ever come to make, freezing the scene mid-refinement (the 2026-12-18 “a handful upgrade, then nothing loads or unloads” report; verified self-driven: drains in <8 s of last input). A block switches to its wanted level only once
  that GPU record is uploaded; until then the level already on screen stays. Wanted
  records are decoded on a 4-thread pool in VIEW-PRIORITY order (per paint at most 6
  in flight, 4 new): the block that fills the centre of the frame is requested first,
  the ones grazing the screen edge or behind the eye last, with box face distance only
  breaking ties — face distance alone put the eye-surrounding shells (distance 0,
  mostly not even seen) ahead of the chunk being looked at, which is what made
  scene-open feel like "the front chunks never load". The per-frame upload budget
  (`SPLAT_UPLOAD_BYTES` / `SPLAT_UPLOAD_MS`, one budget for all streaming records) is
  spent in the same priority order (`_splat_priority_uploads`) instead of the
  painter's far→near loop order, so a decoded record dead ahead is not queued behind
  every farther one. A record that failed to decode once is quarantined
  and skipped — previously it stayed at the head of the nearest-first queue and
  starved every farther block's loads forever. Records whose block went off-screen or
  changed level **while still partially uploaded** are released from the splat GPU
  cache (`_bundle_prune_gpu` in `viewport_splat_refine.py`, perf stat `lod_gpu_pruned`;
  fully-uploaded off-screen records stay for cheap re-entry, and a dropped one
  re-uploads if its block returns). Without that, a stranded half-uploaded record sat
  in the cache forever and the cache-wide `splat_uploads_done()` — the "fully
  uploaded" signal `--screenshot` waits on — never cleared for a bundle (measured:
  109 stranded records on the piazzo LOD import).
- **CPU memory**: decoded block records are kept within `splat.lod_cpu_cache_gb`
  (default 2 GB); the least-recently-wanted ones that are neither drawn nor
  prefetched are dropped and decode again on demand.
- **Drawing**: each drawn block is its own GPU record in the splat cache, frustum
  culled, and drawn with the existing splat pass. The bundle's own row in the
  outliner stays one item.
- **Visibility**: a block is drawn when its box is in the view frustum. Blocks next to
  the camera stay visible even when their centre is behind the eye (an earlier depth
  test on the centre left holes in the foreground).
- **Measured** (heavy bundle, RTX 2060, `--perf 1500`, authored view, sh_degree 1,
  budget 6 M (the default then; shipped config is 8 M now — §11 floor table of
  plan redesignSplatRender.md), nearest-first — pre-ramp figures, kept for reference;
  the ramp changes the level mix, re-measure with `--perf 1500`):
  15.3 ms per frame against a 16.7 ms (60 fps) target;
  at a 2.4 M budget it was 13.9 ms with 3 blocks at full resolution;
  169 blocks in view, 3 at full resolution, 2 at level 1, 3 at level 2, the rest coarse;
  refinement converged. At a 6 M budget: 15.3 ms per frame, 11 blocks at full resolution.
  A low-density run of the same view (coarse everywhere) lines up with the refined
  screenshot: no shift between levels.
- **Refining status line**: while blocks wait for a finer level, the status bar shows
  `refining N/M chunks` (N blocks still refining, M blocks in view). It is a permanent,
  non-modal label (`app/refine_status.py`), empty when nothing refines. The loading
  wheel closes after the coarse pass; refinement does not keep it open.
- **Draw order**: blocks are drawn in a painter's order from their separating planes
  (`assets/splat_order.py`): where a plane separates two blocks, the one on the eye's side
  is drawn later. The order is exact for about two thirds of the block pairs at the
  authored view and is recomputed only when the camera or the boxes change.
- **Known limit**: for the other third of the pairs (overlapping boxes, 4,467 of 14,196 at
  the authored view), no plane separates the blocks, so their order is approximate and a
  large background block can still draw over a foreground one. Exact order needs a per-splat
  sort (phase 4, plan section 12).
- **Popping**: with the camera still and the refinement done, no block switches level
  (perf stat `lod_switches` = 0); the whole 1,500-frame run had 14 switches, all while the
  view was settling. While moving, level boundaries no longer snap chunks: each boundary
  band cross-fades (see the ramp bullet above) and the drawn levels of a simulated
  600-unit dolly through the heavy scene changed at most once per frame sampled.
- **Not yet** (known gaps, see §13): the
  worst-case frame (camera at the scene with every block in view) is not
  measured. Single-file `.ply`/`.splat` captures still use the per-record
  path; porting them onto the dense survivor chain was evaluated in plan P2b
  and SKIPPED by measurement (no span waste on single payloads, no measured
  win — see plan §5).
- **HTML export (2026-12-20)**: a bundle exports as ONE static splat — the
  baked LOD level (coarsest = Stage A by default, `--lod N` on the CLI),
  placed via the same level-0 sample, SH dropped; `htmlexport/bundle.py`.
  No streaming/LOD switching inside the viewer (it never fetches; embedding
  all levels is ~1.5 GB on the heavy bundle). GUI export re-decodes the level
  from disk instead of reusing the viewport's chunk cache.
- **Global splat atlas — the default bundle path** (plan phase 4 steps 2–3,
  P1 + P1.5 of redesignSplatRender.md; `render/splatatlas_gpu.py`,
  `render/splatsort_dense.py`, `app/viewport_splat_atlas.py` (residency),
  `app/viewport_splat_atlas_draw.py` (draw), mode/fade helpers
  in `app/splat_atlas_mode.py`): every bundle
  chunk record lives in ONE shared texture set (core/shape/SH, one slot range
  per record) instead of a private `SplatGpu` per record. Config
  `splat.atlas`: `"auto"` (the shipped default — `"draw"` whenever
  `splat.lod_bundles` is on, else `"off"`), `"draw"`, `"check"` (mirror +
  verify without atlas drawing; the classic path still draws, `check` reads
  each finished record back once and counts mismatches), or `"off"`. Env
  `MINDMAP_SPLAT_ATLAS` overrides the config; legacy value `1` means `check`.
  History: P1's first draw mode reached convergence but cost ~1.7 s per still
  frame (fat vertex program × shared textures, no attribute bake); P1.5's
  DENSE SURVIVOR CHAIN — the upstream supersplat-viewer projector shape —
  fixed it (contract §10 P1.5 rows).
  In `draw` mode the atlas is the chunk's ONLY GPU copy: no per-record
  allocations for bundles at all (the perf `splat_cache` stays empty), level
  switches and prefetches upload through the atlas's own budget
  (`ATLAS_UPLOAD_BYTES`/paint, front-to-back completion order), and the coarse
  drawn set is warmed through it before a block ever enters view (the
  walk-tilt hole fix, atlas edition). Since 2026-12-24 (P4) the SOG decode
  workers PRE-PACK the shift-invariant shape/SH streams (`_pk_shape`/`_pk_sh`,
  exactly `pack_shape`/`pack_sh` output), so the paint pass uploads those bytes
  and packs only the pivot-shifted core — the ~1 GB `pack_sh` numpy temporary
  (the ~630 ms load hitch) no longer runs inside a frame.
  The sort is DENSE: the prep dispatch culls (frustum/alpha/sub-pixel/live
  mask) AND compacts — every survivor claims a row in a shared attribute
  texture (the F3 bake: clip pos, conic, quad basis, colour — a 32 B packed
  row per SURVIVOR, not per slot: exact-f32 screen positions AND depth
  (an f16 z has tens of world units of granularity near the far plane and
  z-fought the GLB composite boundary — corrected after P2c), f16
  conic/basis-as-(e1,e2,theta)/fog/alpha and 10+10+10+2 colour, words
  bit-cast into
  RGBA32F texels; ~128 MB–384 MB, doubling on demand up to
  `ATLAS_ATTR_MAX_ROWS`), and the three radix passes run over the GPU-side
  survivor count m, never the span. Since P2a the prep/INIT dispatch itself
  covers only the 1024-aligned window around the live slot ranges (stats
  `atlas_prep_base`/`atlas_prep_n`), and a slot outside the live ranges is
  rejected on its mask bit before any texture fetch or bake work.
  One such sort per model group, then ONE
  attribute-baked instanced draw: depth order is exact across blocks, the
  separating-plane ambiguity no longer applies to bundle content, and the
  per-vertex cost equals the per-record slim path's two fetches.
  Blocks mid level-switch (cross-fade) or mid spatial blend ride the SAME
  draw: per-slot weights travel in the vertex program's `u_fade_ranges`
  uniform table (≤64 sorted slot ranges, binary search;
  `render/splatshaders.py`), so fading no longer drops to a per-block double
  draw. While the attribute bake is active the sort re-runs on EVERY
  camera move (baked screen positions are view-dependent — the exact-key
  rule of the per-record F3 path); at rest it is fully cached, and a weight
  change never re-sorts. The sort cache keys on the LIVE RANGE SET + camera
  bake key + model, NOT on the global atlas layout version: the dense order
  holds attribute RANKS, so placing/evicting a record OUTSIDE the live set
  does not invalidate the draw (2026-12-24 perf fix — the old layout-version
  gate re-ran the full ~50 ms prep+bake+radix on a STILL camera whenever the
  mirror aged a stray record out and re-placed it, measured 193 sorts/900
  still frames). Uploaded records stranded by a switch — partial
  or complete — free their slots after 12 unplaced paints (`age_out`, the
  atlas LRU teeth; a re-visible block re-places and re-uploads). The
  attribute texture doubles when survivors approach its cap; since the
  2026-12-19 crash fix a doubling allocates the new (zero-filled, so a
  never-baked row is invisible) texture before releasing the old, and the
  frame that grows re-bakes in the same paint — a stale order buffer can
  no longer render uninitialized memory into screen-filling quads (that
  was the GPU-hang/TDR crash class); the slim vertex program additionally
  rejects non-finite or > 4096 px unpacked quads outright, and a failed
  growth falls back to the fat program (`atlas_attr_err` reports it).
  A pressure throttle (intake stops above 92 % capacity, resumes below 80 %,
  secondary records — blend partners, fade-olds, prefetches, off-screen warm —
  refused first; upload budget goes to finishing started records first, then a
  window of 12 fresh ones; ≤48 blend/fade placements per paint, STICKY —
  already-resident partners keep their slots and only the remaining cap admits
  new ones, so the drawn blend set does not reshuffle and re-trigger the sort
  as priorities drift) keeps the
  drawn set from being evicted.
  **Several splat assets in one scene** (2026-12-25): with two or more visible
  splat assets (a bundle plus a `.ply`, two `.ply` files, ...) and atlas `draw`
  mode, single-file captures move into the atlas too
  (`app/viewport_splat_solo.py`) and ALL assets are depth-sorted together, splat
  by splat (`app/viewport_splat_atlas_draw.py`). They occlude each other
  correctly even when one stands inside another. Before, the bundle was drawn
  after everything else and painted over any capture inside it: the camera
  capture in `heavySplatsLOD.json` was loaded but invisible. Each asset keeps
  its own transform and Tone settings; two copies of one file use memory twice.
  Limits: next to a bundle, captures may fill at most half the atlas, smallest
  first; one that does not fit keeps its private record and is still painted
  over by the assets behind it. The same applies with atlas mode `off`/`check`
  (so with `splat.lod_bundles` off) and without a GL 4.3 GPU sorter. A bundle
  placed twice is sorted per placement, not across the two. Captures count
  against the bundle's detail ceiling. Perf stat `atlas_groups` = assets sorted
  together.
  Perf stats: `atlas_used`/`atlas_capacity`/`atlas_full` (slots),
  `atlas_live` (nodes drawn from the atlas), `atlas_ranges`,
  `atlas_fade_ranges` (cross-fading slots in the table), `atlas_live_bytes`
  (mask upload per change), `atlas_resident` (records placed per paint),
  `atlas_sorts`/`atlas_sort_n` (span sorted), `atlas_baked`/`atlas_rows`/
  `atlas_m` (dense attribute state), `atlas_tight`/`atlas_skipped`/
  `atlas_pressure` (intake throttle), `atlas_checked`/`atlas_bad` (check
  mode), `lod_gpu_pruned` (atlas slots aged out), and the honest GPU-side
  stage times `splat_sort_gpu_ms`/`splat_draw_gpu_ms` — GL_TIME_ELAPSED
  query pairs (`render/gputimer.py`, non-blocking, collected one paint
  behind) bracketing the sort chain and the draw; the submission-side
  `atlas_sort_ms`/`atlas_draw_ms` EMAs understate the true GPU sort cost
  several-fold; the queries are OPT-IN (`MINDMAP_SPLAT_TIMER=1`, off by
  default — see §1). The atlas
  never allocates past the VRAM the driver reports free either: capacity
  is clamped at creation (`atlas_vram_clamped` = the refused number, 0 =
  unclamped; §1). Measured (heavy bundle,
  RTX 2060, bench 160f warm50 + converge 240 gate, P2a): conv-static
  **19.3 ms** vs 41.9 per-record, orbit p50 **94.2** / p95 **160.8** vs
  186.8/263.6, DRAINED in 6.4 s, walk spin probes hole-free, per-record
  splat cache 0 MB (P1.5-era 220f-warm60 phase: static 30.0, orbit 118.7,
  converged still 29.5).

- **Diagnostics overlay (`` ` ``, app addition, off by default)**: draws the robust box of
  every visible bundle block as wire lines (`app/viewport_diag.py`, drawn after the splat
  pass and depth-tested against opaque geometry, so boxes show through the splats). Green:
  the 12 nearest visible blocks by distance to the nearest face (a ranking aid; the ramp
  itself is per-block, not a nearest-N cap).
  Dark red: the other visible blocks. Pressing the key again hides it. Perf stats
  `diag_boxes`, `diag_near`. Not written to the scene and not in the HTML export.
- **LOD ring overlay (`*`, app addition, off by default)**: draws the level boundaries the
  ramp uses (§7.1a) as wire spheres centred on the eye — one sphere per boundary, radius
  `st.ring_d[k]`, the distance at which a block of the median splat size crosses into level
  k (so consecutive spheres are √2 apart) — and boxes every visible bundle block in the
  colour of the primary level it is wanted at (cyan = L0 finest, green L1, yellow L2, orange
  L3, red L4, magenta L5, violet L6 coarsest). Blocks in the blend band are colour-coded by
  their primary record; the coarser partner fades in beyond that box's inner half. Drawn
  after the splat pass with the diagnostics shader (`app/viewport_lod_rings.py`,
  `LodRingsMixin`). Pressing the key again hides it. Not written to the scene or the HTML
  export.
- **LOD budget OSD (`\`, app addition 2026-12-24, off by default)**: a QPainter-baked text
  panel in the viewport's top-left corner listing every number that explains a vanishing
  chunk, refreshed 4×/second (`app/viewport_lod_osd.py`, `LodOsdMixin`; drawn as a
  screen-locked quad at the end of the post chain, so F9 snapshot grabs capture it too).
  Rows: the **budget line** — `splat.lod_budget` × the adaptive governor's
  `_splat_budget_scale` → the effective ramp budget (never below the 100 k floor);
  per bundle — visible blocks, splats actually drawn (+blend partners) as a **percentage of
  that budget**, what the ramp wants vs what is drawn, ramp `q` (plus `pin N.N`
  whenever the near-pin slack is in force — how many levels the pinned foreground
  gave up to keep the budget enforceable), placed / in-flight /
  prefetch / blend / fade / **failed** / **stuck** record counts (stuck = a wanted level
  nobody is placing, queueing or failing: a guaranteed hole), CPU payload bytes, want/drawn
  level histograms, Stage-A progress and bundle errors; a TOTAL consumption line; atlas
  occupancy (slots used, resident, **holes**, tight, VRAM clamps, live bytes); GPU counters
  (kept survivors, level switches, pruned records, ambiguous sort order, streaming upload
  %); splat node health (hidden via `h`, errored, pending, queued, decoding) and the asset
  queue (quarantined/healed); and a final **flags** line — `over-budget` (even the coarsest
  ramp exceeds the budget → everything clamps coarse), `decode-failed:n` (records that
  failed to decode are never re-requested), `stuck:n`, `atlas-holes`, `atlas-tight`,
  `hidden-node`, `node-error`, `bundle-error`, `stage-A:%`. Amber/red colouring marks
  pressure/breakage; `flags: none` means the pipeline is healthy. The over-budget flag comes
  from `fit_ramp_q`'s verdict, now recorded per bundle as `st.over_budget` (and the budget
  the fit ran against as `st.budget`). Off with the same key; nothing persists, nothing
  enters the HTML export. Panel text size is configurable: `splat.osd_font_px`
  (6–48, default 13; a broken value warns and falls back to 13). Companion tools:
  `` ` `` box overlay and `*` ring overlay above; every field, flag and the
  vanishing-chunk decision guide are documented in **`docs/lodDiagnostics.md`**.
- **LOD capture recording + playback (`.`, app addition 2026-12-24)**: while the OSD is
  open, every paint (throttled to 30 Hz) pairs the orbit-camera pose + eye position with
  a JSON-safe telemetry snapshot (`lod_osd_text.snap_from_viewport`), and every change of
  the flags string is logged as a timestamped **flag event**. Toggling the OSD off
  **auto-saves** the whole track to `lodRecordings/lodcap_<utc>_<scene>.json`
  (`MINDMAP_LOD_REC_DIR` overrides; cap 20 000 samples ≈ 11 min, the file records
  `truncated`; the folder is git-ignored — these are shareable evidence files).
  `.` replays the newest capture (in-memory first, else newest on disk): a 16 ms pump
  walks the camera along the interpolated recorded path at playing pace, the OSD panel
  switches to `PLAYBACK i/N t +s` and re-renders the **recorded** snapshot through the
  same formatter (`lod_osd_text.lines_for_snap`) — the numbers shown are what was on
  screen then, never a re-derivation against a mutated scene; `app/lod_path.py` draws
  the cyan eye polyline, a yellow playhead box and red boxes at flag events through the
  diag paint hook. `.` pauses/resumes (a stalled event loop can never fast-forward — dt
  capped at 100 ms), `,` steps a second back, the mouse wheel scrubs ±1 s (consumed only
  while playing), toggling the OSD off ends playback and restores the camera, and
  pressing `.` at the recorded end restarts from 0. Nothing records while playing, and
  captures never touch `scene.json`. Modules: `app/lod_recorder.py` (Qt-free `LodTrack`:
  take/save/load/interp), `app/lod_osd_text.py` (snapshot + formatter shared by live and
  replay), tests `tests/unit/test_lod_osd.py`. **CLI boot playback (added 2026-12-24)**:
  `mindmapapp [scene.json] --play-lod REC [--warmup SEC]` opens the scene, waits for the
  load to land, then replays that exact capture through the same engine —
  `viewport.start_lod_playback(track)` turns the OSD panel on, arms no live recording, and
  walks the interpolated camera path (afterwards `.`/`,`/wheel/`\` behave as in the table
  above; `\` off restores the camera and saves nothing). `REC` is a lodcap JSON or a folder
  (`lod_recorder.load_capture` takes its newest readable capture); the file is read before
  the window opens — unreadable prints `[lod-play] cannot load …` and exits 6. `--warmup`
  (0 default) is the settle window between scene-load-done and the first walked frame, so
  the replay reads ramp behaviour on a warmed scene instead of load noise; it requires
  `--play-lod` and errors on `--check`/`--export-html`. Tests `tests/unit/test_lod_playback_cli.py`,
  guide §9 of `docs/lodDiagnostics.md`.
- **Heavy scene**: `heavySplatsLOD.json` is `heavySplats.json` with the asset
  pointed at `assets/splats/scene/lod-meta.json`; open it with File ▸ Load scene (or
  `main.py heavySplatsLOD.json`) with `splat.lod_bundles` on.
- **Measured — flight replay parity (2026-12-24, RTX 2060, `scripts/bench_lod_flight.py`
  against the recorded walk-through `lodRecordings/lodcap_20261223_225517`, 174 s,
  1536×716@1.25):** the captured session painted **12.9 fps** — 14–28 M splats per frame
  (its `full` mode at a 16 M budget; the supersplat-viewer comparison ran its DEFAULT
  4 M rung). With the enforceable budget + ratchet governor: *Adaptive 120* holds
  **p50 ≈ 13 ms (≈77 fps)** across the WHOLE path, mix 0.6–1.1 M, `stuck` p95 ≤1
  (was 151), level switches ≈0/paint (the flicker cascade gone), no atlas pressure.
  `Full` at a 16 M budget stays a quality mode at ~27 fps by design — nobody, the web
  viewer included, rasterizes 14 M blended splats at 120 fps on this GPU. The residual
  gap to a literal 120 on the FULL scene is the app's own non-splat floor (~6 ms:
  GLBs, topics, post chain, present — probed by removing splats entirely); the web
  page renders splats only, which is its true advantage at equal splat counts.
  Squeezing that floor (resolution scale or a lighter base chain) is the open lever.

### 7.1b Experimental stochastic splat renderer (P6, opt-in)

**Off by default** — the sorted atlas path (§7.1a) is the reference and is untouched.
Enable with `splat.stochastic: true` in config or `MINDMAP_SPLAT_STOCH=1` at boot
(`render/splatstoch.py`, `render/splatstoch_shaders.py`, `app/viewport_splat_stoch.py`).
It targets the orbit frame's dominant cost — the per-move depth sort + blended
overdraw — by porting the supersplat-viewer "Performance Mode" idea:

- **Sort-free.** The dense prep still culls/compacts/bakes the attribute rows
  (`GpuDenseSorter.compact_only`), but the 3-pass radix is skipped: the order buffer
  is the identity permutation of survivor ranks. Hardware depth test orders the
  splats, so no depth permutation is needed.
- **Stochastic coverage.** Splats draw as OPAQUE depth-tested quads into a private
  colour+depth target; each fragment keeps itself with probability = its gaussian
  alpha (`FRAG_STOCH`, a per-pixel hash seeded per frame). Over accumulated frames
  the kept fraction converges to the alpha composite.
- **Temporal accumulation.** An exponential history (`splat.stochastic_samples`,
  default 64 at rest; a short ~8-frame window while moving) smooths the noise;
  the composite normalises it and blends over the scene at the splat pass slot,
  clipping splats behind opaque geometry by a depth comparison and writing the SAO
  coverage channel like the sorted pass. Camera cuts/teleports reset the history.
- **Limits (experimental).** Moving frames show residual stochastic noise (the
  short window trades ghosting for grain); picking/screenshots read the composite,
  which is clean only once settled at rest. The sorted path remains the quality
  reference; convergence-vs-sorted SSIM and a human motion check are the plan's
  P6.2/P6.3 gates. Requires the atlas draw path + a GL 4.3 GPU sorter.
- **Measured (RTX 2060 @ boost, adaptive120, heavy bundle):** converged static
  ~10 ms (**≈100 fps**, rest-cached composite only) vs the sorted path's ~12.5 ms
  (80 fps); orbit p50 ~27 ms (**≈37 fps**) vs sorted ~36 ms (27 fps) — the radix
  skip cuts orbit GPU sort ~13→2.7 ms. Known trade: the load/refinement phase runs
  longer under the mode (heavier per-paint work), and a just-reset view is grainy
  until the history converges. Default OFF; enable to trade a little load time and
  motion grain for the higher steady frame rate.

### 7.2 Text-to-3D asset **stubs** + prompt sidecars (video distill, §6.14)

(`src/mindmap/ai/stubglb.py`)

When the distilled map wants a 3D object for a section but no model exists yet,
the importer writes a pair into `analysis/assets/`:

- **`<slug>.glb`** — a deterministic low-poly placeholder (a base slab + a
  marker post + a small icosphere). The scene still loads and lays out with it
  referenced in the manifest, but the viewer **quarantines it as `stub`**:
  `assets.glb.STUB_SHA1` recognizes the byte-identical placeholder, so the
  node lands in "error" — shown **"· failed" and muted** in the outliner and
  never rendered (the pedestal's base slab sits flush on y=0 and would clip
  the ground plane). Replace the file and it loads for real.
- **`<slug>.prompt.txt`** — the **text-to-3D generation prompt** sitting right
  next to the stub, with the asset name, source video, section context and
  mesh guidance (watertight, Y-up, origin-centred, ~2 m).

The manifest references the model by **filename**, so when you generate the
real model later you **overwrite the same `<slug>.glb`** and it appears in the
scene with zero edits (SHA1 dedupe treats the swap as a new file). An existing
`.glb` is **never overwritten** — only the sidecar is refreshed — so a real
drop-in survives a re-import.

---

## 8. Camera & navigation

(`render/camera.py`, `render/tween.py`, `viewport_actions.py`, `viewport_frame.py`)

| Input | Action |
|---|---|
| Left-drag | Pan (world-plane by default; camera-plane when screen-space panning is ON) |
| Middle-drag | Pan **up/down along world Y** (app addition, D25) |
| Right-drag | Orbit |
| Wheel | Dolly in/out (clamped 100–800 distance; **Free Zoom** lifts it, §8) |
| Touch 1-finger / 2-finger | Pan / Dolly+Rotate |

- Orbit with damping (factor 0.05); polar angle clamped ≤ 90° — never below
  the floor.
- All programmatic moves are **Exponential.InOut tweens** on both camera
  position and orbit target, the settle-offset ones landing at
  `center + (0, 100, −200)`:
  Camera Home 1000 ms, frame/`f` 1000 ms, double-click fly 1500 ms, tour 1000 ms.
- **Camera Home** (View menu, `Ctrl+H`): tween back to (0, 200, −400)→origin.
- **Frame Selection** (`f` / `Ctrl+F`, Edit ▸ menu, outliner double-click;
  app/viewport_frame.py `FrameMixin.frame_selection`): the camera CENTRES the
  selection's world AABB in the viewport and backs off exactly far enough to
  FIT it — the distance is solved from all eight box corners against the real
  frustum angles (fov 60° + the live aspect, `FRAME_MARGIN` 1.15 padding), the
  current azimuth/elevation are preserved (no surprise roll), and the pose
  history records the target so `[` / `]` still walk back. **Every camera rule
  is deliberately bypassed** — the tween writes raw state, so a small box can
  land INSIDE the 100 dolly floor and a huge splat OUTSIDE the 800 ceiling (or
  the free-zoom rails) without clamping; the next wheel/dolly behaves normally
  again. Works on topics, filler cubes, ready GLB/splat assets (their robust
  AABB, §7), trigger zones and link arrows; image planes (camera-locked) and
  not-yet-loaded assets report "nothing selected to frame". Replaced the
  size-blind web-parity Focus fly on 2026-12-23 (§13).
- **Pose history** (`[` / `]`): step backwards/forwards through recorded fly
  poses (wrapping). Web crashed on an empty list; here it no-ops with
  "no saved poses" (decision D4).
- **Child tour** (`PageDown` / `PageUp`): walk the selected topic's linked
  neighbours in order, flying to each; wraps. The PageDown→PageUp double-advance
  off-by-one (spec §7.2) is faithfully reproduced.
- **Clipping planes + focal length** (Camera ▸ *Camera Clipping Planes…*,
  §6.16): the near/far planes and the vertical FOV live ON the camera
  (`OrbitCamera.near`/`.far`/`.fov`, spec defaults 1.0/1000.0/60°) and drive
  paint, picking, the splat focal maths and SAO depth together; the modeless
  slider dialog retunes them interactively. Persisted with the scene in
  `scene.json`'s `camera_view` record since 2026-12-26 (§10).
- **Free Zoom** (View menu, checkable): swaps the spec dolly clamp
  (100–800 — web OrbitControls values kept as app defaults) for wide safety
  rails **5–20000**, so the wheel can push right up into a topic or orbit far
  out over the skyline. Turning it OFF re-clamps the distance to 100–800
  *immediately* rather than snapping on the next wheel tick. Two side notes:
  pan speed scales with distance, so far-out drags sweep huge ground; and a
  distant view can run past the far clip plane — retune it via §6.16.
  Session-only, like the other camera settings (no key chord; menu surface).
- **Walk mode (`/`)** — app addition (2026-12-17): press `/` to drop into a
  first-person walker. `W A S D` move along the heading (yaw only — looking
  down doesn't slow you), **right-drag looks around** (the cursor is warped
  back to the viewport centre *while the button is held* — a soft pointer
  lock), `Shift` sprints ×3, `Q`/`E` rise/sink (the old `Space`/`Ctrl` aliases
  were removed 2026-12-20 — Ctrl must stay free for the splat-pivot click
  below), and the
  **wheel or `+`/`-` tunes walk speed** (10–1200 u/s, default 150; each key
  press is one wheel-notch ×/÷1.15, auto-repeat included — added 2026-12-20).
  Motion is
  exponentially damped, mirroring the orbit rig's feel: the mouse drives a
  yaw/pitch *target* the camera eases toward (~80 ms time constant) and the
  walk velocity glides toward the key-desired vector (~150 ms), so taps never
  jerk the view and releases coast to a stop. **Walking never blocks editing**:
  left-click selects, the transform gizmo drags, and every edit shortcut keeps
  working; only the five letters the walker consumes itself (`w`/`e`/`q`/`s`/
  `d` → translate/rotate/pure-select/select/duplicate hotkeys) plus the `+`/`=`/`-`/`_` speed keys (2026-12-20) are shadowed — reach
  those through the Transform/View/Edit menus (`Ctrl++`/`Ctrl+-` resize the
   gizmo even while walking), or release the keys by exiting.
  Double-click releases a dragged link arrow but skips the fly-to (a camera
  tween would fight the walker). `Esc` or `/` exits and **leaves the camera
  exactly where you stood** — eye and gaze untouched; only the orbit arm is
  re-anchored along the current view ray to the saved orbit distance, so the
  wheel doesn't jump afterwards (the earlier horizontal-pivot + pitch-clamp
  restore snapped the view — fixed 2026-12-18). Implemented as `app/walk.py`
  driving the existing `OrbitCamera` (pivot kept 4 units ahead, so paint,
  picking and post-FX read the same state as always); scene loads / camera
  tweens happening under the walker disarm it on the next tick ("camera moved
  externally"). Session-only like the other camera settings — never written to
  `scene.json`. Since 2026-12-20 the mode itself travels to the HTML export
  viewer as a navigable feature (§6.13) — the viewer carries the port, not the
  app session state.
- **Ctrl+click a splat → splat pivot (all camera modes since 2026-12-25;
  walk-only when introduced 2026-12-20)** — app addition
  (`app/viewport_splat_pick.py`): Ctrl+left-click
  ray-tests **individual Gaussians** (all visible splat captures *and* SOG LOD
  bundle chunks, using their CPU-side centre arrays) and resolves to the one
  splat face under the cursor — deliberately *not* the splat asset's root,
  which sits at the capture median. The RGB insertion helper floats to that
  exact world point (x, z on `axis_marker`, height on the new
  `axis_marker_y`), and the orbit rig re-anchors on it: while walking the
  point is queued as the walk-exit pivot — walking
  continues, and the *next* exit anchors the orbit rig on the splat instead of
  the gaze ray; outside walk mode the anchor happens **immediately**
  (`_anchor_orbit_on`, the same no-jump math) — eye stays exactly where it
  stands, azimuth/elevation/distance
  are solved from the splat→eye vector, so every orbit afterwards circles that
  splat. A click that hits no splat falls through to normal selection.
  **Ctrl+DOUBLE-click** does the same *and* turns the walker's head to face the
  picked splat (`WalkController.face`) **then walks to it** (`walk_to`): yaw/
  pitch targets aim at the point and the stride is auto-driven forward, the
  whole approach riding the same easing as manual control. Any movement key
  press or right-drag look cancels the auto-walk (Shift alone only changes the
  stride — sprint stays usable); arrival is decided from the *actual* velocity
  (remaining brake run-off = |vel|·τ + 3-unit floor), so it parks near the
  helper instead of walking through it, at any speed.
  **Off-height pivots take the rise/sink-and-square-up path** (fix 2026-12-20): the pick
  now also resolves the clicked splat's thin-axis **surface normal**
  (`splat_face_normal` — only disc-shaped splats qualify; puffy blobs and
  needles fall back to the horizontal *reverse pick ray*), and when the point
  stands `WALK_TO_RISE` (8) units or more above OR below the eye, `walk_to` floats a
  stop anchor `WALK_TO_STANDOFF` (12) units off the face ON that normal **at
  the pivot's own height**: the eye climbs or sinks to it (the stride fakes its own
  Q/E press with a vertical brake window) and arrival settles the gaze *level*
  onto the pivot. A point high OR low on a wall is therefore met eye-to-eye, looking
  straight INTO the face — orthogonal to it — instead of craning up at it from the
  floor or staring down at it from a hover. Flat floor facets (vertical normals)
  and short height gaps keep the classic yaw-only stride. On arrival the status
  reads "walk: arrived at the splat pivot" and the exit-pivot stays armed.
  The turn unwraps yaw across the ±π seam so it always takes the short way:
  an east-side wall click leaves you looking east.
  **HTML-export note:** `runtime.marker` is now `[x, z, y]`; the viewer
  defaults the height to the old ground line, so older exports are unaffected.

---

## 9. Rendering & visual features

(`viewport_paint.py`, `viewport_postfx.py`, `render/`, `app/shaders.py`)

- Full moderngl pipeline: ground grid + fog + 4-light rig, filler skyline as
  baked world-space buffers (one draw per cluster), topic boxes, **extruded
  beveled 3D text** (helvetiker typeface JSON → contours → earcut caps →
  bevel), yellow link curves + arrow cones, axis marker, **selection strokes**
  (silhouette mask pass + post-chain edge stroke: active pick bright yellow,
  additional Shift-picks orange, constant screen-space width;
  `viewport_outline.py` + `FRAG_SEL_OUTLINE`), screen-space-constant transform
  gizmo.
- **SAO ambient occlusion** — a faithful three.js SAO port (7-sample × 4-ring
  spiral + depth-limited gaussian blur, params verbatim: intensity 0.009,
  bias −0.122, scale 3.78, kernel radius 12.87). This is what SHADOW TOGGLE
  flips; true shadow maps never rendered in the original either (spec §7.11).
- **Black Fog (Camera ▸ `Ctrl+B` + Fog Settings…)** — the scene's depth fog
  can be switched off/on through the checkable toggle, and since 2026-12-26
  fully **shaped** from Camera ▸ *Fog Settings…* (`app/fog_dialog.py`):
  **colour** (QColourDialog; the old bake was black-only), **density**
  (exp2 core, 0 = none; spec 0.002), **falloff** exponent on
  `density·distance` (2.0 = the classic `FogExp2` curve exactly; softer/harder
  ramp), **opacity** cap of the blend factor, and a **min/max distance**
  window (fog starts at min, saturates at max; max 0 = open-ended). Every fog
  fragment program (topic boxes, 3D text, links/arrows, ground grid, GLB
  textures, splats sorted + stochastic) now mixes toward the live
  `u_fog_color` through the one shared chunk `render/fog.py::FOG_GLSL` —
  paint fans the whole uniform set out (`_apply_fog_uniform`, skipped while
  unchanged), so edits are live with **no shader rebuild**. The spec defaults
  (black · 0.002 · falloff 2 · opacity 1 · window 0/open) reproduce the
  original look to the float, and the whole record persists with the scene in
  `camera_view` (§10): still **never an undo step**, but no longer
  session-only — an old `scene.json` loads fog exactly as it rendered before
  the feature.
- Animated glitch shader (§6.8); per-topic colored point lights in the
  Lambert pass.
- **Gaussian splat pass** (§7.1): instanced quad + texelFetch shader pair,
  alpha-blended and depth-tested without depth write, painted AFTER all
  opaque geometry; its coverage attachment (scene RT index 1) makes the SAO
  composite skip splat pixels, so GLB/text/SAO no longer float over clouds
  that are nearer (supersedes the original D-b ordering).
- Device-pixel-ratio-aware render targets, resize handling, frame-grab
  support (`--screenshot`).

---

## 10. Persistence — `scene.json`

(`io/scene_json.py`, `app/loading.py`, `app/scenefile.py`, `app/viewport_scene.py`)

- **SAVE** writes 4-space-indented JSON with camera position/rotation, orbit
  target, topics (uid, posList/colorList/scaleList, message, addLight, mesh
  transforms, color overrides, light state, outgoing links), filler cube
  layout, and the additive `assets` manifest. **Byte-shape-faithful** to the
  deployed web app (verified by a 15-test round-trip corpus): the web app can
  load files this app saves, and vice versa. Asset entries now carry a
  `"kind"` key (`"glb"` default when absent — old files load unchanged, web
  still ignores the whole list): `"splat"` entries are Gaussian captures (§7.1).
  Splat entries also carry an additive `"auto_fitted"` flag (import auto-fit
  scale already applied; §7.1) so reloads never refit an authored transform.
- **UPDATE** (File ▸ Update Scene, `Ctrl+U`; `app/scenefile.py`, 2026-12-20):
  one keystroke that saves the live viewport state **over the current scene
  file** — no dialog — after archiving the previous on-disk copy to a hidden
  `.versions` folder next to it, numbered per stem: `monkeyPaw.json` →
  `.versions/monkeyPaw_v001.json`, then `_v002`, `_v003`… (the live file is
  never deleted; old versions are plain scene JSON, LOAD-able like any other).
  The floating progress wheel (same card as LOAD) narrates the run:
  *Archiving previous version → Writing scene file → Scene updated*, and the
  status bar names the archive. On a **never-saved** scene Update first
  prompts a normal SAVE (there is nothing to version yet) and says so; a
  failure at either stage reports in the wheel/status bar without touching
  your in-memory work.
- **LOAD** (File menu, LOAD button, CLI argument): staged, timer-driven
  rebuild with the floating progress wheel; detach gizmo → decode → topics →
  links → fillers → asset queue → selection re-arm → GL-safe rebuild
  (makeCurrent discipline, D24). Beveled **label meshes are budgeted per paint**
  (`viewport_paint.py TEXT_BUILD_BUDGET_MS`): a cold cache streams them in one
  frame at a time after the scene is already live (they visibly pop in over a
  few seconds on big maps), so no scene open can lock the UI inside a single
  frame any more; the load-time text-cache eviction only drops entries whose
  uid died, so between-chunk work is never rebuilt (2026-12-22, was a ~20 s
  double freeze on 110-topic scenes). The same budget makes undo/redo after a
  big scene repaint smoothly instead of stalling.
  Asset manifest paths that are **relative**
  (web saves use `assets/x.glb`) resolve against the **opened scene file's
  folder** first, then the process cwd — same rule as `subscene` links, HTML
  export and video seek — so a scene folder moved anywhere on disk still
  loads its GLBs/splats instead of showing "· failed" in the outliner.
- **Healing**: legacy saves with missing/empty fillers regenerate the skyline
  (D21/D22); legacy asset lift signatures are stripped (D23).
- **`subscene` links** (§6.10): topics carry an optional additive `"subscene"`
  key after `uid` (never emitted when unlinked, so the frozen web topic shape
  is untouched); asset manifest entries carry `"subscene"` too. Paths are
  stored relative to the scene file's directory.
- **Video seek** (§6.14): a topic may carry an additive `"time"` (seconds float)
  after `uid`/`subscene`, and the document an additive top-level `"video"` path
  (relative to the scene). Both are emitted ONLY when present, so the frozen web
  top-level order (`fillers, topics, camera, target`) and topic key order are
  preserved for every non-distill scene; the old web app ignores them harmlessly.
- **Knowledge fields** (§6.17): topics AND asset/splat manifest entries may
  carry additive `"notes"` (list of strings), `"tags"` (list of strings) and
  `"documents"` (`[{"name", "file"|"url"}]`, scene-relative posix paths),
  emitted only when non-empty and always after the frozen key run — the web
  ignores all three. `io/entity_meta.py` normalises hostile/missing values on
  every read, so old saves and foreign manifests stay valid.
- **Image plane** (§6.19): the camera-parented PNG backdrop saves as an
  additive top-level `"image_plane"` object (`{uid, file, name, opacity,
  visible, w, h}` + optional §6.17 knowledge fields) after `video`, emitted
  only when a plane exists. `file` follows the scene-relative-path convention
  (relative to the scene folder when inside it, absolute otherwise; loading
  resolves scene-relative paths against the opened scene's folder like
  assets/documents). `io/scene_json.norm_plane` keeps the reader total; the
  old web app ignores the key harmlessly, and legacy files decode to `None`.
- **Scene triggers** (§6.20): the game rules save as an additive top-level
  `"triggers"` LIST after `image_plane`, emitted only when the scene has rules
  (so untouched files keep their exact byte shape). `game/triggers.py::
  norm_triggers` sanitises on every decode — malformed entries drop, unknown
  actions drop, the engine only ever sees playable rules; the web ignores the
  key entirely. The 2026-12-25 additions (§6.20b: `click.object` /
  `click.zone` events, `on.target` filters, `when` gate lists) ride INSIDE
  those rule dicts — norm_triggers re-emits them and the codec shape is
  unchanged, so old scenes decode untouched and new rules stay web-inert.
- **Visibility** (§6.21): a topic hidden with `h` saves an additive
  `"visible": false` after the frozen key run — emitted ONLY while hidden, so
  untouched scenes re-save byte-identically and the old web app never sees the
  key; a missing key means visible. Asset/splat manifest entries keep their
  existing `"visible"` field (Phase 12); both kinds share the same
  `SceneEntity.visible` accessor.
- **Selection lock** (§6.23): a topic locked with `Ctrl+K` saves an additive
  `"locked": true` — emitted ONLY while locked, same byte-stability rule as
  `visible` above; a missing key means unlocked, the web ignores the flag.
  Asset/splat manifest entries carry a plain `"locked"` bool (normalize's
  annotation whitelist) and zone trigger rules keep theirs through
  `norm_triggers` (emitted only while locked).
- **Camera view + fog** (§6.16/§9, added 2026-12-26): the render camera's
  clip planes, focal length and the whole fog shape save as an additive
  top-level `"camera_view"` object — `{near, far, fov, fog:{enabled, color,
  density, falloff, opacity, min_distance, max_distance}}` — emitted ONLY when
  something differs from the spec defaults, so untouched files stay
  byte-identical to pre-feature saves. `io/scene_json.norm_camera_view` /
  `norm_fog` are TOTAL sanitiser+default-fillers on every decode (clamped
  bands, near<far guard, colour accepted as rgb01 triple or `#rrggbb`), so a
  missing, partial or hostile record never breaks an old scene — it simply
  yields the spec defaults the app already rendered with. `Viewport.save_state`
  feeds it from `camera_view_state()`; `iter_load_state` restores planes, FOV
  and fog on every load (the document always wins), and the Camera menu tick
  plus open dialogs follow through the `viewport.on_view_settings` hook. The
  web app ignores the key entirely.
- **Image attachments** (§6.12) do NOT live in `scene.json`: the pictures are
  files under `assets/images/` (the GLB folder's sibling; `MINDMAP_IMAGES_DIR`
  relocates) named by uid, and each uid has a matching `<uid>.json` sidecar
  with the tags + `{kind, uid, label}` owner link. Saving/loading a scene never
  touches them; the gallery scans the folder. Asset manifest entries gained a
  stable additive `"uid"` key so those owner links survive save/load cycles.
  **Legacy files** whose assets predate the `"uid"` key have it *derived from
  `(file, name, occurrence)`* at load (deterministic, so links stay put across
  reloads) rather than re-rolled randomly — the fix for images appearing
  detached from an asset in a sub-scene.
- **Current-scene awareness**: the window remembers the path it saved to or
  loaded from (`MainWindow.scene_path`, set by SAVE, LOAD, `open_scene` and the
  CLI argument). It drives the `o` sub-scene folder name and link resolution;
  an unsaved boot scene is asked to SAVE first.
- **No auto-persistence**: relaunching always yields the clean boot scene;
  your work survives only in saved files.
- The **boot scene** itself (4 topics "Topic 1/2/3" + "SubTopic 1", 2 links,
  3×500 fillers) is deterministic data in `app/bootscene.py`.

### 10.1 `sessions/` — agent reasoning exports (project skill, 2026-12-19)

The `.opencode/skills/session-mindmap` skill lets any OpenCode agent turn its
inner chain of thought into a scene set under `sessions/<session-title>/`:
a hand-written `spec.json` (goal / lanes / decisions / findings / risks /
open questions, `references/thought-spec.md`) is expanded by
`scripts/build_thoughtmap.py` into the main scene plus **nested sub-scenes**
(one JSON per `scene:true` node) using the exact `o`-key folder convention —
`sessions/<slug>/<slug>.json` + `sessions/<slug>/<slug>/<Node>.json` with
portal `subscene` paths — so Back / Home / Forward scene navigation (§6.11)
works on generated maps unchanged. Topics are colour-coded by reasoning role,
lanes fan radially, links are parent→child with auto-centred arrows, and
`fillers: []` heals into the skyline on load. All bytes go through the real
codec (`io/scene_json.py:encode_scene`), and `scripts/audit_scenes.py`
verifies the frozen key order, link integrity and a decode→encode round-trip.
Re-running the builder regenerates the `<slug>/<slug>/` tree from the spec
(spec.json and any `viewer.html` survive; app-side hand-edits saved over
generated scenes are lost — the skill documents this). The skill bundles the
one-file app: `bin/MindMapApp.exe` (refresh with
`scripts/sync_exe.ps1`; resolution `MINDMAP_EXE` → `bin/` → repo root →
`dist/` → `.venv`), so exported maps open with
`MindMapApp.exe sessions\<slug>\<slug>.json` or the builder's `--open`.
The `sessions/` folder itself is **git-ignored** output of agent sessions
(local visual reasoning record), not application state; nothing in the app
reads it.

---

## 11. Keyboard reference

Bare keys route through `app/keymap.py`; Ctrl-chords route through the menu
bar (D25). Global keys are suppressed while a popup panel is open — except
`F12` / `Esc`, which always reach the fullscreen toggle so the mode is never a
trap (§2). They also
keep working when the **Scene Outliner** tree holds focus — docked or floating
the tree forwards every press to the keymap/menu chain first (§2).
In **GAME MODE** (`--game`, §6.22) the edit rows above — `w e r q +/- d Delete
s l c b t k m h o i`, `F9`/`F8` — answer with an "edits are locked" status and
do nothing; navigation/selection keys (`f [ ] PageUp/Down / F12 F7 \` . , * v`)
stay live.

| Key | Action |
|---|---|
| `w` / `e` / `r` | Gizmo translate / rotate / scale (enables gizmo, leaves pure selection) |
| `q` | **Pure selection** — hide/show the transform gizmo (no gizmo, selection stays live; §6.5. The old local ⇄ world space flip moved to `Ctrl+Shift+Q` on the Transform menu) |
| `+` `=` / `-` `_` | Scale transform gizmo up / down (×1.25, clamp 0.001–3.0, default 0.4) — **while walking these step the walk speed instead** (§8) |
| `d` | Duplicate selected topic / filler cube / asset |
| `Delete` | Delete selected topic (+ its links) / asset / filler cube |
| `s` | Toggle select/edit mode (gizmo + widget visibility) |
| `f` | **Frame selection** — fit it centred in the viewport, camera clamps bypassed, record pose (§8; replaced the legacy focus fly, §13) |
| `l` | 1 node → toggle light · **2 topics → create link** |
| `c` | Color popup (Light/Text/Box overrides; Box row hides on assets, §6.4) |
| `b` | Asset **Tone popup** — brightness · gamma · contrast · saturation (GLB + splat, §6.4b) |
| `t` | Text popup (label + transform) |
| `k` | Notes · Tags · Documents panel on the selected topic/asset/splat (§6.17) |
| `m` | Apply animated glitch shader to selected topic |
| `h` | **Hide / show** the selected topic · GLB · splat (SceneEntity visibility — slashed outliner glyph + `· hidden`, unpainted, un-pickable, no light; persists in `scene.json`, drops from HTML export; re-show via the outliner row + `h`; §6.21) |
| `o` | Sub-scene: open linked scene of selected topic/asset, or create one (asks name) |
| `i` | Attach image file(s) + tags to the selected topic/asset (assets/images uid + sidecar; §6.12) |
| `v` | Video-distill topics: open the source video at this topic's timestamp (§6.14) |
| `PageDown` / `PageUp` | Tour linked children back / forward |
| `[` / `]` | Camera pose history prev / next |
| `` ` `` (backtick) | Diagnostics overlay on/off: bounding boxes of the visible splat-bundle blocks; green = the 12 nearest, dark red = the rest (§7.1a) |
| `*` | LOD ring overlay on/off: wire spheres around the eye at each ring boundary, visible blocks coloured by wanted LOD level (§7.1a) |
| `\` | **LOD budget OSD** on/off — on-screen text panel with the live splat-LOD numbers: effective ramp budget and % of it consumed, per-bundle blocks/levels/pipeline counts, atlas intake and plain-language flags for why chunks vanish (size: config `splat.osd_font_px`; guide: `docs/lodDiagnostics.md`; §7.1a). **While shown it records** the camera + telemetry track; toggling off auto-saves a capture to `lodRecordings/` |
| `.` | **Play LOD capture** — start / pause / resume a replay of the newest recording (in-memory, else the newest `lodRecordings/lodcap_*.json`): the camera walks the recorded orbit path, the OSD panel shows the **recorded** snapshot at the playhead, and the eye path draws in world space (cyan) with a yellow playhead box and red boxes where the flags changed; at the recorded end, `.` restarts from the start (§7.1a, `docs/lodDiagnostics.md`). A specific file (or folder) can instead be handed to the boot CLI: `--play-lod REC [--warmup SEC]` auto-starts the same replay after the scene settles (§1) |
| `,` | During LOD playback: pause and step ~1 s back (the **mouse wheel scrubs** ±1 s while a replay is active; `\` toggling the OSD off ends playback and restores your camera; §7.1a) |
| `/` | **Walk mode** on/off — first-person WASD move + **right-drag** look, Q/E rise/sink, **Ctrl+click a splat** = pivot + marker on that face at exit, **Ctrl+double-click** faces it and walks to it — a pivot clearly above or below the eye is met at its own height, looking orthogonal into the face; editing stays live (§8) |
| `Ctrl+Enter` | (inside text popup) commit text / create topic |
| `F12` | Toggle **fullscreen viewport mode** — whole display, chrome hidden (§2) |
| `F9` | **Viewport snapshot** — fullscreen PNG with the render camera embedded (`MindMapCamera` tEXt incl. `fade_seconds` / `fade_out_seconds`); `F8` / File ▸ Load Snapshot + Play Video… replays from the exact same pose; Snapshots ▸ Edit… retunes the fades afterwards (§6.18) |
| `F8` | **Load Snapshot + Play Video…** — file dialog picks the PNG; camera walks to the embedded pose, the viewport dissolves into the sibling video's frame 0, the clip plays once **and the fullscreen stays** when it ends (changed 2026-12-23; `F12`/`Esc` exit manually); natural ends feed the scene trigger rules (§6.20) |
| `F7` | Toggle **trigger zone preview** — wireframe box per `zone` rule (and per click.zone rule with its own box), coloured by live state (cyan armed · amber dwell · green visit · violet wait-`when`-blocked · red cooldown · grey disabled · magenta selected in the dialog); boxes also show whenever Edit ▸ Scene Triggers… is open (§6.20) |
| `F6` | Switch **GAME MODE ⇄ editor** at runtime (File ▸ Game Mode; 2026-12-26, §6.22) — the scene trigger engine arms only in GAME MODE, and trigger-zone boxes become clickable invisible buttons (§6.20b); refused on a `--game` viewer boot |
| `Esc` | (inside text popup) close + revert un-applied preview · exit fullscreen mode (§2) · exit walk mode first (§8) · fade back from a snapshot/video overlay (§6.18 — an ABORT, so scene triggers stay silent, §6.20) |
| `Ctrl+S` / `Ctrl+O` | Save / Load scene |
| `Ctrl+U` | **Update Scene** — save over the current scene file, first archiving the old copy to `.versions/<stem>_vNNN.json` (§10) |
| `Ctrl+I` | Add 3D assets (GLB models + Gaussian splat captures) |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Undo / Redo |
| `Ctrl+T` / `Ctrl+D` / `Ctrl+F` | Add Topic / Duplicate / Frame selection |
| `Ctrl+K` | **Lock Selected** (Edit ▸) — toggle the scene-entity `locked` flag on the shift-buffer + active selection (topics · GLB · splats · trigger zones): locked entities are skipped by the viewport ray-pick but paint, light and export normally, and their outliner rows stay selectable (§6.23) |
| `Ctrl+R` | Re-Arrange Map — spread the map, zero bounding-box overlaps, video-time order (§6.15) |
| `Ctrl+Shift+R` | Re-Arrange Map — scene order: same de-overlap, timestamps ignored (§6.15) |
| `Ctrl+Shift+O` | Sub-Scene (menu twin of `o`) |
| `Ctrl+Shift+B` | Jump to Video Point (menu twin of `v`, §6.14) |
| `Ctrl+Shift+I` | Attach Images… (menu twin of `i`) |
| `Ctrl+Shift+H` | Export HTML Viewer… — self-sustaining read-only viewer (§6.13) |
| `Ctrl+Shift+V` | Import Video → Mind Map… — subtitles or local Ollama transcript → new scene (§6.14) |
| `Ctrl+Shift+G` | Open the Image Gallery window (§6.12) |
| `Alt+Left` / `Alt+Right` | Scene file back / forward — header pills (§6.11) |
| `Alt+Home` | Scene file home — the session's first opened/saved scene (§6.11) |
| `Ctrl+H` | Camera home |
| `Ctrl+L` | Toggle link arrow helpers (hidden arrows are un-pickable too) |
| `Ctrl+E` | Toggle select/edit mode |
| `Ctrl+Shift+S` | Toggle screen-space panning |
| `Ctrl+A` | Toggle SAO "shadow" |
| `Ctrl+B` | Toggle black depth fog on/off (Camera menu, §9) |
| `Ctrl+G` | Toggle the Scene Outliner window (§2) |
| `Ctrl+M` | Toggle the Attribute Editor dock — transform fields for the selection (§2) |
| `Ctrl++` / `Ctrl+-` / `Ctrl+0` | Gizmo bigger / smaller / reset |
| `Ctrl+Shift+Q` | Transform: flip gizmo local ⇄ world space (the web app's old bare-`q` role, §6.5) |

Gallery-window-local keys (`i`/`←`/`→`/`Space`/`P`/`F`/`Esc`/`Del`/`+`/`-`/`0`/`1`)
live on the Image Gallery widget itself and are **not** part of the viewport
keymap table — see §6.12. They reach the gallery because it is a separate
top-level window (its own focus scope), so they never collide with the bare
viewport keys even when the gallery is open beside the 3D view.

## 12. Mouse reference

| Input | Action |
|---|---|
| Left-click | Select object (edit mode ON) — incl. **link arrows**; topics/GLB assets embedded in a splat cluster's box beat the splat, and the front-most of several overlapping splats wins (§4). Entities locked with `Ctrl+K` (§6.23) are skipped entirely — the click falls through to whatever is behind |
| Shift+left-click | Multi-select last two picks **and** set the active one (outline/gizmo follow) → `l` links topics |
| Double-click object | Fly to it (1500 ms, pose recorded); **video-distill topics also seek the source video to their timestamp** (§6.14) |
| Double-click link arrow | Release its anchor to the auto midpoint (undoable); unpinned → normal fly |
| Double-click ground | Move insertion marker + fly |
| Left-drag | Pan |
| Middle-drag | Pan up/down (world Y) |
| Right-drag | Orbit |
| Wheel | Dolly |
| Walk mode: right-drag | Look around — cursor re-centred while the button is held (§8) |
| Walk mode: left-click / drag | Select objects and drag the gizmo — editing stays live (§8) |
| Ctrl+left-click splat | **All camera modes** (2026-12-25): float the insertion helper onto that **single splat face** (never the asset root). While walking it queues the orbit pivot for the walk exit; in orbit mode the rig re-anchors on the splat immediately — eye stays put, drags circle it. While floated, **Add Topic** places the topic at the helper's height too (§7.1, §8, §6.1) |
| Walk mode: Ctrl+double-click splat | Same pivot gesture **and** the walker turns to face the splat, then walks to it (any movement key or a look-drag takes over; arrival auto-stops). Off-height wall points: the rise/sink-and-square-up auto-walk climbs or sinks to the pivot's height and rests on its surface normal, ending orthogonal to the face (§8) |
| Walk mode: wheel | Tune walk speed (10–1200 u/s) instead of dollying (§8) |
| Walk mode: `+`/`=`/`-`/`_` | Step walk speed up / down (same 15% notch as the wheel) — shadows the gizmo grow/shrink keys while walking; `Ctrl+ +` / `Ctrl+ -` still resize the gizmo (§8) |
| Gizmo drag | Move/rotate/scale with live link-curve rebuild |
| Drag `.glb` / `.ply` / `.splat` / `lod-meta.json` onto window | Import asset(s) (a LOD bundle needs `splat.lod_bundles`, §7.1a) |
| Drag a video/audio file onto window | Start the Video → Mind Map import (§6.14) |
| Drag image files onto window | Attach to the selected topic/asset with a tag prompt (no selection → Unsorted shelf, §6.12) |
| Gallery: wheel | Zoom the canvas at the cursor |
| Gallery: drag on canvas | Pan (scroll-hand) |
| Gallery: double-click canvas | Toggle fullscreen presentation |

---

## 13. Deliberate quirks, retired features & known gaps

- **Retired (2026-12-26): menu homes of the camera items.** Camera Clipping
  Planes left **Edit** and Black Fog left **View** — both (plus the new Fog
  Settings…) now live on the dedicated **Camera** menu (§2, §6.16, §9). The
  `Ctrl+B` chord is unchanged; `menu_actions["fog"]` kept its key so every
  sync route still works. Also since that day clip planes / focal length /
  fog are **stored in `scene.json`** (`camera_view`, §10) — the old
  "render setting, session-only, like Black Fog" rule is lifted (the
  never-an-undo-step half still holds).

- **Known gap (2026-12-26): the exported HTML viewer ignores `camera_view`.**
  The WebGL viewer (§6.13) still builds its camera + `FogExp2` from the
  spec-value `style_dict` (`htmlexport/style.py`), so a scene saved with
  custom clip planes / focal length / coloured fog opens in the export with
  the original black-fog defaults. The scene record survives for the app;
  wiring the viewer JS is future work. Related: standalone diag scripts that
  compile `app/shaders.py` programs without the viewport's uniform fan-out
  now render with `u_fog_density = 0` — fog silently off (it used to bake the
  spec constants); only affects the dev scripts, not the app.

- **Retired (2026-12-26): per-widget theme stylesheets.** `HEADER_QSS`,
  `NAV_QSS`, `PANEL_BG`, `BTN_QSS`, `SWATCH_QSS`, and the dock/gallery widget
  sheets are gone — every Qt surface is styled by ONE application-wide sheet
  built from `ui.*` config (§2 "Electron-style theming"). `OUTLINER_QSS` /
  `ATTR_EDITOR_QSS` / `GALLERY_QSS` survive only as default-dark renderings of
  their theme_qss sections (test references). Deliberate survivors: the live
  colour-swatch fill (per-chosen-colour, `theme.swatch_qss`), scene/entity
  colours (data, not chrome), native `QFileDialog` (OS chrome), the GL-space
  LOD OSD, and the viewport's own palette-less `QOpenGLWidget` fill — the
  stylesheet engine must stay off the GL surface.

- **QSS gotcha (2026-12-26): parent `color` never cascades to child QLabels.**
  Setting `color` on `QDialog`/`QMainWindow` styles only that widget's own
  text; plain `QLabel`s inside keep the BASE style's ink — near-black, so
  every dialog label vanished on the dark theme (user report). The base sheet
  therefore pins `QLabel { color: … ; background: transparent }` explicitly,
  and `tests/unit/test_theme.py::test_labels_get_explicit_ink` guards it for
  both modes. Same rule of thumb for anything else that draws text without a
  rule of its own.

- **QSS gotcha #2 (2026-12-26): `background: transparent` = NO background.**
  A QScrollArea viewport (and any anonymous content QWidget) styled
  `transparent` does NOT show the parent through it — it falls back to the
  BASE style's window fill, so the new header scroller rendered a light
  banner in dark mode and the fit-wrap body painted the Scene-Triggers canvas
  `#efefef` in BOTH modes (user reports). Rule of the house: scroll wrappers
  carry an EXPLICIT palette colour on all three layers — area, viewport
  (`#x > QWidget`) and body (`#headerBar`, `QWidget#dialogScrollBody`; the
  attr editor's `#attrBody` was the same lesson). Pixel-level guard:
  `tests/unit/test_fit.py::test_scroll_wrappers_paint_the_theme` fails if any
  native `#efefef` sample appears in the header or a wrapped dialog.

- **Deprecated (2026-12-23): the `f` Focus-Selection fly → Frame Selection.**
  The web-parity `focus_selection` (bbox centre + fixed `+100y / −200z` settle
  offset, size-blind) framed big captures cropped and small ones as empty air —
  the app now solves the fit distance instead (§8, `app/viewport_frame.py`).
  Nothing was deleted: `ActionsMixin.focus_selection` and `MainWindow.act_focus`
  stay reachable via Edit ▸ **Focus Selection (legacy)** (no bare key) and the
  existing tests pin them. One deliberate divergence remains: the **HTML export
  viewer** (`static/mm-viewer.js`) still runs the web `frame()` fly on `f` —
  the exact-fit move has not been ported there.

- **Changed behaviour (2026-12-23): the video replay keeps its fullscreen.**
  §6.18 playback used to leave the F12 mode and restore the pre-load window
  state when the clip ended; now it fades back to the live scene **inside**
  the fullscreen (`F12`/`Esc` exit manually, then the maximized-flag restore
  of §2 applies as usual). Same for the capture side: unchanged, `F9` still
  restores whatever window state preceded the grab. Reason: replay is the
  entrance to the trigger-driven game flow (§6.20) — popping back into
  windowed chrome between chained clips breaks immersion.

- **Known gap (2026-12-23): rule edits live outside undo.** Zones are now
  selectable in the Outliner and draggable with the gizmo (§6.20), and the
  F7 boxes show live state — but trigger edits (dialog Apply, zone gizmo
  drags, Delete-key removal) are NOT undo steps: `triggers` sits outside the
  history fingerprint, so `Ctrl+Z` won't restore a removed rule — SAVE
  versioning (`.versions/`, §10) is the safety net. A game-mode shell
  (chrome-off run mode, input lockdown) is also still open; Steam packaging
  exists, the mode doesn't.

- **Retired bug (2026-12-22): distilled maps starved the tail of the video.**
  Three stacked causes: the detail prompt overflowed Ollama's silent
  4096-token `num_ctx` default (the model answered instructions it could only
  partly see); the per-pass `num_predict` caps truncated long plan outputs;
  and `salvage_json` preferred a tiny *balanced interior fragment* over the
  cut-off outer document, so half-written plans salvaged as junk and the run
  fell to the flat fallback — which grouped candidates in creation order and
  clamped to the first sections, hard-capping stamps at ~40% of the runtime.
  Fixed by per-pass output budgets, truncation repair ahead of fragment
  scanning (`ai/salvage.py`), round-robin fallback sampling, and the opt-in
  `MINDMAP_NUM_CTX`. The user's own 64k-context confirmation ruled out the
  server default alone — the output caps and salvage precedence were still
  biting. Proof: full 68-min lecture distill now stamps through the final
  third (§6.14).

- **Retired quirk (2026-12-21): the overlapping arrival fan.** A fresh video
  distill used to land condensed and overlapping (fixed radii ignored label
  extents) and needed a manual `Ctrl+R`. The importer now applies the
  session-mindmap skill's topic-craft rules at build time — wrapped
  backdropped text, contrast overrides, leaf-proportional wedges, and the
  Re-Arrange collision engine — so the map arrives readable; `Ctrl+R` remains
  for re-springing and hand-tuning (§6.14, §6.15).

- **SOG LOD bundles (phases 2–3)**: blocks sort independently (order at block seams
  can be wrong), no
  per-splat order at overlapping blocks (phase 4 not finished), and the bundle requires `splat.lod_bundles: true`
  in `config/mindmap.json` (the old `MINDMAP_SPLAT_LOD` environment variable was
  removed). In the HTML export a bundle is a STATIC single-level splat (§7.1a):
  the viewer shows the baked LOD (`--lod`, default coarsest) and never refines;
  bundles also export without SH while `.ply`/`.splat` captures keep full
  degree 3 (next bullet). The retired export gap — "SOG LOD bundles are not
  exported to HTML yet", quarantined with that reason — closed on 2026-12-20.
- **Splat SH degree vs export / cache accounting**: `splat.sh_degree` does not
  apply to the HTML export (it always bakes degree 3). The splat cache budget
  (`GpuCache`) counts the 64 B/splat attribute texture even on the CPU-sort path
  that never allocates it, so the reported bytes overstate real VRAM use.

- **Outliner stylesheet/pixmap landmines (fixed)**: three stacked paint bugs
  made the Icon column misbehave. (1) A `QTreeWidget#outlineTree::branch
  { background: transparent; }` rule caused the stylesheet engine to fill every
  expand-arrow cell with a solid white box — the rule is deliberately absent
  (guarded by `test_branch_cells_stay_dark`). (2) Wrapping a painted 16×16
  `QPixmap` directly as `QIcon(pix)` — at exactly the style icon size — made
  the view paint the uninitialized buffer white; glyphs are now wrapped via
  `pix.copy()`. (3) The **windowsvista style silently drops DecorationRole
  icons under a QSS'd tree** (docked *and* floating), so the glyphs ride a
  custom `R_ICON` role and an item delegate (`outline_view._GlyphDelegate`)
  paints them — verified live at DPR 1.25 (guarded by
  `test_glyph_delegate_paints_the_icon_column`).

- **Splat edge spikes (fixed)**: the perspective Jacobian in `VERT_SPLAT`,
  `VERT_SPLAT_ATTR`/`splatattr.py` and the browser port `mm-shaders.js` had the
  sign of its `w2` term flipped. Splats away from the screen centre got a
  skewed 2D covariance, so needle-thin Gaussians (dragon.ply has ~6k) rendered
  as long spikes at the edges of the view, most visibly where they meet the
  ground. Now matches the finite-difference projection gradient.

- **GPU splat order (exact, deterministic)**: the GPU sort is now an exact
  LSD radix sort on the full 32-bit depth (`render/splatsort_passes.py`, three
  stable 11-bit passes). The earlier 1024-bucket sort put splats within one
  depth bucket in index order, so on flat walls and ground (many near-equal
  depths) blend order flipped whenever the bucket edges moved, which showed as
  flicker on big orbits. Ties keep index order, the same camera always gives
  the same picture, and the order matches a depth sort (no tolerance needed).
  Cost: the depth-ordered draw reads splat data in scattered memory order.
  Measured on the RTX 2060 at 5M splats: fat static roughly 22 → 43 ms. The
  slim attribute path (§7 F3) now recovers most of that: static ~17 ms. Its
  old "frame spikes of 200-650 ms" did **not** reproduce: a per-frame probe
  (GPU timer queries) found no frame over 100 ms in ~1,200 slim frames, static
  or orbit, with other GPU load at 4-30%. The cause of the old spikes is still
  unproven; the earlier runs were taken while other apps held the GPU at up to
  98% (see the plan, point 7). Re-check with a clean GPU before relying on it.
- **Known gap: orbit still under 60 fps at 5M**: each camera move re-runs the
  exact sort (~22 ms GPU) and the slim draw (~17 ms), so the bench orbit runs
  at ~25 fps. Needs a cheaper sort or less data per frame (spatial chunking /
  LOD, plan Step D).
- **Splat draw order lags a turn (step 1)**: on the fat path (CPU sorter
  fallback) the draw order is reused until the eye turns more than 1° or moves
  more than 1% of its distance (§7.1 hysteresis). The slim path (GPU sorter,
  §7 F3) re-sorts on every camera change and has no such lag. Within that band a splat that just entered view can appear
  up to one re-sort late; the 2° cull pad covers the stale visibility set
  but the depth order within a sub-degree turn is not refreshed. Adaptive
  detail reads survivor counts every 8 paints, so after a big view change it
  takes ~1–2 s to settle (gate steps are cooldown-limited, §7.1). Sustained hard-drag stress on the RTX 2060
  dev box (1600×832, direction reversals): Adaptive-120 settles to px ≈ 3.9
  / 1.1M survivors at p50 18.2 ms, p95 30.2, worst 31.8 — no full-payload
  frames at all (the pre-fix controller produced one per gate step).
- **Splat draw order is bucketed, so a still frame jitters (known gap)**: both
  sorters place splats into 1024 depth buckets and leave the order *inside* a
  bucket to atomic-scatter races. At capture scale a bucket is 2.6–3.5 units
  wide, so re-sorting the identical camera twice already changes ~22% of pixels
  by more than 8/255 (measured on the 5M `piazzo` capture). Anything that moves
  the depth range — the M6 cull, zooming, another capture in view — therefore
  changes the picture by about as much as the jitter itself, which is why "did
  the cull drop something visible?" cannot be settled by a screenshot diff.
  Narrowing the range sharpens the image (finer buckets); a stable order would
  need a per-bucket radix pass, which is not implemented.

- **F12 fullscreen & external-display colour flips (§2)**: the app avoids all
  three renegotiation triggers (native fullscreen state, platform-window
  recreation, geometric fullscreen detection — 1px bottom inset by default +
  `DWMWA_MPO_PREFERENCE=NEVER`). On the affected dev box even clean C#
  `QueryDisplayConfig` fails with ERROR_INVALID_PARAMETER, so an automatic
  HDR-state restore is impossible — prevention is the mechanism. If a display
  still flips, the remaining switches are OS-side: Settings ▸ System ▸
  Display ▸ Graphics ▸ *Optimizations for windowed games* off, Auto HDR off,
  and (advanced, MS-documented MPO workaround) `HKLM\SYSTEM\CurrentControlSet\
  Control\GraphicsDrivers` DWORD `OverlayTestMode=5` + reboot. Quick manual
  recovery without opening Settings: **Win+A → HDR tile** off/on.
- **Replicated web quirks** (unless noted): unused Add-Topic intensity slider
  (§3.3); axis-marker-substituted topic placement at x/z = 0 (§7.5); PageUp
  tour double-advance (§7.2); "delete-then-create" keyboard topic path
  (§7.8); inverted light-enabled serialization; links saved on start topics
  only.
- **Packaged exe distribution (2026-12-12, §1)**: the onefile build unpacks to
  `%TEMP%` on every start, so the first launch after a copy takes a few
  seconds; the exe is unsigned, so SmartScreen/antivirus may prompt ("More
  info → Run anyway"). `--check`/`--screenshot`/`--export-html` still print to
  the console, which a double-clicked windowed exe has — run those modes from a
  terminal. In frozen builds the image library lives in `assets\images` next to
  the exe and the Load-scene dialog starts at the user's home folder instead of
  the test corpus.
- **Cross-platform packaging quirks (2026-12-22, §1)**: the macOS build is
  ad-hoc signed only — Gatekeeper quarantines it on other machines (right-click
  ▸ Open, or `xattr -dr com.apple.quarantine`); notarization would need an
  Apple Developer ID. The Linux onefile is built on Ubuntu 22.04, so glibc ≥
  2.35 is the floor on target machines. `console=False` only silences output on
  Windows — the linux/mac binaries print CLI mode output normally. The CI
  Windows leg verifies with `--check` + `--export-html` only (GitHub runners
  have no OpenGL 3.3 GPU, so `--screenshot` would time out there); the first
  real GUI screenshots from CI are Linux (Xvfb/Mesa llvmpipe — correct pixels,
  slow) and macOS (WindowServer session).
- **Packaged builds lost their config (fixed 2026-12-22, §1/§0)**: a frozen
  build resolved `config/mindmap.json` through `__file__`, which in a onefile
  exe points into the `%TEMP%` extraction dir — so downloads from CI ran on
  hard defaults (`splat.lod_bundles` false) and LOD splat scenes like
  `heavySplatsLOD.json` silently dropped their splats. Now: beside-the-launcher
  resolution (beside the `.app` on macOS), the build scripts ship `config/`
  inside every zip, and the distribution READMEs document it. Until you rebuild,
  the old artifact exe can still be rescued with
  `$env:MINDMAP_CONFIG = '<repo>\config\mindmap.json'`.
- **Image attachments are file-side, not scene-side (§6.12)**: importing,
  tagging and re-attaching edit files under `assets/images/` and are **not**
  part of the undo timeline — `Ctrl+Z` never removes a picture or reverts a
  tag. Deleting the owner entity (topic/asset) leaves its images in the
  library as "(missing)" entries the gallery can re-attach; it never deletes
  the files behind your back. Duplicate `d` does not carry a copy's tags.
  Sidecar owner `label` is a snapshot refreshed only via Re-attach; the
  gallery caption always prefers the **live** entity name, falling back to the
  snapshot when the owner is gone.
- **Derived legacy asset uids are file+name scoped (§6.12)**: for pre-uid scene
  files the fallback identity comes from `(file, name, occurrence)`, so two
  *different* scenes that both hold an asset with the same model file and the
  same name will surface the same image set. Saving the scene pins an explicit
  `"uid"` and makes the link scene-local again. Newly `ADD GLB` imports are
  unaffected (they get a random uuid4 immediately).
- **Fixed where the web crashed**: `[`/`]` on empty pose history no-ops (D4).
- **Fixed gizmo drag bugs (2026-12-09)**: `Gizmo.drag` (a) never subtracted the
  begin-time grab offset, so the first mouse move re-applied the
  centre→cursor vector — the "snap-in" every drag started with; (b) hardcoded
  the topic −20 y box offset for every target, so assets / filler cubes /
  link arrows jumped 20 units on their first y-step; (c) projected drags onto
  a ray-plane intersection that exploded as the cursor approached the plane's
  horizon (objects flung offscreen, wildly sensitive). Axis drags now use
  closest-approach on the axis line, plane drags map the cursor on a
  screen-facing plane through the gizmo, all moves are grab-relative deltas,
  and each target's own `_box_y` is respected. Topic dragging keeps its feel;
  asset/filler drags are fixed as a side effect.
- **Link arrows are functional (app divergence, 2026-12-09)**: the web's
  `HELPER_` arrow meshes were decorative (clicks were no-ops). Here the arrow
  *is* the link curve's midpoint — pickable, gizmo-draggable, orange while
  anchored, double-click-releasable, and always drawn exactly **on** its line.
  Internally `helper`/`helperPosition` keeps the web's curve-control meaning
  (so files stay byte-compatible); the app converts control ↔ on-curve anchor
  (`procedural.link_control` / `link_anchor`), so the arrow can never drift
  off the curve.
- **Selection visuals revamp (2026-12-09)**: the single BoxHelper-style yellow
  AABB wireframe is **retired** for topics, filler cubes and assets — it also
  never responded to Shift-picks (the extra picks lived only in the link
  buffer, invisible in the viewport). Selection now draws the way Blender
  does: a solid silhouette mask (R active / G additional) stroked in the
  post chain with a constant-width screen-space border
  (`viewport_outline.py` + `FRAG_SEL_OUTLINE`); every buffered pick outlines,
  active bright yellow, extras orange. An inverted-hull hull rim was tried
  first and **retired the same day**: on multi-part archviz GLBs every inner
  shell/card got its own rim, world-space thickness scaled badly with zoom,
  and boxes don't rim at all (no contour band). Two mask-pass facts worth
  knowing: part VAOs MUST bind the payload index buffer (position alone is a
  vertex table — un-indexed draws connect consecutive vertices into garbage
  lines), the mask texture MUST clamp (not repeat) at S/T — the stroke
  samples ±stroke-width offsets, and REPEAT wrap copies a touching-edge
  silhouette's dilation ring onto the OPPOSITE viewport border (a phantom
  yellow line hugging the frame) — and the pass may not touch the global
  blend func (see the `copy_framebuffer` quirk below). Link arrows
  intentionally keep a small wire box.
- **`copy_framebuffer` leaves GL state behind (quirk, 2026-12-09)**: the
  present-blit at the end of `paintGL` runs with blending enabled and the
  depth test disabled — every following frame therefore starts with
  `GL_BLEND` ON. That is invisible as long as the blend FUNCTION stays at its
  default `SRC_ALPHA/ONE_MINUS_SRC_ALPHA` and every shader writes alpha 1
  (which they do). The selection-mask pass must therefore NOT install an
  additive blend func — it leaks into every scene pass and makes the whole
  viewport ghostly. The mask is drawn un-blended (per-channel slots,
  last-writer-wins where silhouettes overlap) for exactly this reason.
- **Retired**: the 3D floating radial widget (half-disc splash + 6 icon
  buttons) was removed in **D26** — its functions remain on keys (`l`, `c`,
  `t`) and the menu bar. Its layout/pick math is kept tested in
  `mindmap.render.widget` for a future UI. The header's "MindMap Example"
  title label was replaced (2026-12-06) by the scene navigation pills
  (§6.11); the native window title is unchanged.
- **`q` rebound (2026-12-19, §6.5)**: the web-inherited bare-`q` gizmo
  local⇄world space toggle is retired from the keymap — `q` now toggles
  **pure selection** (transform gizmo hidden, selection/editing stay live).
  The space flip survives as the `Ctrl+Shift+Q` menu chord; no other binding
  moved.
- **Re-Arrange Map side-effects retired (2026-12-20, §6.15)**: a run used to
  fly the camera home afterwards (jarring — the view now stays put; `Ctrl+H`
  still homes on request) and to leave dragged arrow anchors at their stale
  spots (bizarre after a full re-placement — saved scenes pin every link's
  `helperPosition`, and the codec materialises it at save). Re-Arrange now
  releases **all** anchors to the auto midpoint between parent and child; one
  `Ctrl+Z` restores the pinned spots. Arrow gizmo-dragging itself still pins.
- **Splat quirks & gaps (§7.1)**: splats never write depth, so splat-vs-splat
  ordering across DIFFERENT captures follows node centroids (one instanced
  pass each) — deeply interpenetrating clouds can sort imperfectly; splats
  cast no SAO onto OTHER objects (they receive none, via the coverage
  attachment, but the AO depth pass stays opaque-only); the selection stroke
  on a splat is its (robust, §7.1) AABB box, not a snug silhouette — so it
  hugs the dense subject but individual stray splats can poke outside it;
  the HTML viewer now
  renders splats (baked texel layout, CPU bucket sort re-run while the camera
  moves — expect a first-frame sort hitch on multi-million-splat captures,
  and prefer `--split` there); the GL 4.3 compute sorter is used when the
  driver provides it, otherwise a CPU bucket sort gates on camera movement
  (~15 ms at 1M splats — big captures stay interactive but re-sort less
  often below 4.3). Legacy 16-byte `.splat`
  files carry no shape data and render as uniform tiny spheres.
- **Ring LOD choice retired (2026-12-17, §7.1a)**: the first Stage-B oracle placed
  every block by `floor(face_distance / width)` with one globally fitted width. On the
  heavy scene this collapsed the width to ~4 units (101 of 126 visible blocks pinned at
  the coarsest level — chunks that looked like they "never loaded") and every refit moved
  all boundaries at once with hard one-level steps (visible popping). Replaced by the
  splat-screen-size ramp with continuous budget offset `q` and per-boundary spatial
  cross-fade. Two related latent fixes came with it: permanently failed records no longer
  starve the nearest-first decode queue, and fade-old records are no longer CPU-evictable
  mid-fade.
- **Video distill gaps (2026-12-14, §6.14)**: *ASR is environment-dependent.*
  Stock Ollama in 2026 has **no runnable whisper** — the official library entry
  was retired and community weights (`mannix/whisper:large-v3-turbo`) need the
  **xOllama** engine or another server exposing OpenAI
  `/v1/audio/transcriptions`. `Client.transcribe` therefore probes three real
  request shapes and raises one clear, actionable error naming all three when
  none work; the chat **distill** path runs on any normal Ollama chat model.
  Small local models also return imperfect JSON and often **drop the typed
  relations** or return **zero topics on some windows** — the validator keeps
  the tree and skips what is unusable, and a failed *reduce* now **falls back to
  assembling the map straight from the surviving map-pass topics**, so a weak
  chat model yields a flatter but real map instead of failing. Only a chat model
  that returns nothing at all across every window errors (now surfaced in a
  modal, not a 2-second flash). Use a larger model for richer structure — the
  auto-detected pick on this 6 GB machine is `qwen3.5:4b` (chat calls send
  `think: false` so reasoning tokens never truncate the JSON). Relations are realised as **connector topics**
  (there is no link-label field, and adding one would break web round-trip);
  they look like ordinary boxes and are freely editable — retitle or recolour
  them, they stay plain topics. The distill run is **one-shot, not undoable**
  (it replaces the scene via the normal loader); tweak the result with the usual
  edit keys afterwards.
- **moderngl texture dtypes (trap, 2026-12-13)**: `dtype="u1"` is an INTEGER
  GPU texture (R8UI/RGBA8UI) — a `sampler2D` reads it as **0** (you would need
  `usampler2D`); `dtype="f1"` is the UNORM byte texture that samples as float.
  The splat-coverage attachment shipped once as u1 and the SAO-fade silently
  no-op'd. Rules of thumb: CPU-readable ≠ shader-readable; gate new render
  targets with a shader-sampling test, never a `tex.read()` test.
- **WebGL2 splat traps (2026-12-15, §6.13 viewer port)**: ANGLE rejects an
  integer vertex attribute whose signedness differs from the shader (`in int
  in_ord` needs `vertexAttribIPointer(gl.INT)`, not UNSIGNED_INT — the draw
  fails INVALID_OPERATION with only a console warning); draw buffers must be
  contiguous from index 0, so clearing the coverage attachment uses
  `clearBufferfv(COLOR, 1)`, never a `drawBuffers([COLOR_ATTACHMENT1])` swap;
  and `readPixels` from an R8 attachment must go through a temp-FBO trick —
  Chrome rejects (RED, UNSIGNED_BYTE) reads there; read it as
  (RGBA, UNSIGNED_BYTE) with `UNPACK_ALIGNMENT = 1` (test-tool knowledge —
  the viewer itself only samples coverage).
- **Walk mode gaps (2026-12-18, §8)**: no collisions and no floor snap — the
  eye keeps the height walk started at and you can glide straight through
  topics, fillers and the ground plane; look is a cursor-warp trick bound to
  the **right button** (release it and the cursor is free for selecting/dragging
  again), not OS pointer lock, so a second monitor edge can still stop a
  look-drag; the movement letters `w`/`e`/`q`/`s`/`d` shadow their gizmo/select/
  duplicate hotkeys while walking, and since 2026-12-20 so do `+`/`=`/`-`/`_`
  (they step walk speed; `Ctrl` chords keep resizing the gizmo); `Esc` while
  walking is swallowed by walk mode (a modal dialog behind it needs a second
  Esc); double-click fly-to is suppressed while walking — a camera tween would
  fight the walker and self-disarm it (link-arrow release still works);
  movement keys are captured only inside the main-window/outliner widget
  chain — text fields, menus, spinners and foreign top-levels (gallery) keep
  typing normally, meaning WASD does nothing if some other window holds focus;
  since 2026-12-20 it also ships inside the HTML export viewer
  (`static/mm-walk.js`, §6.13) — there every widget chain answers WASD (the
  canvas owns the page), look uses real pointer lock when the browser grants
  it, and the key capture spans the whole document. Exit never snaps the camera
  (fixed 2026-12-18: the old orbit restore re-clamped the pitch and moved the
  eye — now the pivot simply re-anchors along the current view ray).
- **Walk `Space`/`Ctrl` rise/sink aliases retired (2026-12-20, §8)**: the
  walker no longer captures Space (rise) or Ctrl (sink) — `Q`/`E` cover both,
  and Ctrl had to be freed so **Ctrl+left-click** can pick a splat pivot while
  the modifier is held without sinking the eye. Both keys now fall through to
  the normal chains (nothing else binds bare Space in the viewport; a lone
  Ctrl is inert).
- **Splat pivot quirks (2026-12-20, §7.1/§8/§12)**: the pivot is queued, not
  applied on click — during a walk the walker *owns* `camera.target` (4 units
  ahead of the eye, rewritten every tick), so the orbit only re-anchors on the
  splat when walk mode next exits; an external camera change (scene load,
  fly-to) disarms the walker and drops the pending pivot. The pivot exit
  deliberately bypasses the spec 100-unit distance floor (you are usually
  standing right next to the splat; clamping would teleport you) — the first
  wheel dolly afterwards re-clamps normally. The floated helper height
  (`axis_marker_y`) is session/runtime state like the marker itself: **not** in
  `scene.json`, and the HTML export carries it as the third component of
  `runtime.marker` (`[x, z, y]`) — the viewer defaults it to the old ground
  line, so pre-change exports render unchanged. Bundle chunks whose CPU record
  was already freed (atlas mode) are silently not pickable — only what still
  has resident centres answers clicks. The auto-walk leg of Ctrl+double keeps
  re-aiming each tick, so if you start it while facing away the path curves
  onto the target during the head turn; and any movement key cancels it —
  Shift alone does not (sprint toward the marker works), Space/Ctrl no longer
  move the walker at all. The rise/sink-and-square-up leg arms symmetrically:
  a |pivot − eye| height gap ≥ 8 units AND a horizontal approach direction
  (disc-splat thin axis, else the reverse pick ray). Vertical disc facets —
  floor/table tops — never arm it, and small height gaps keep the classic
  floor-height stride; from a hover, a low pick whose splat has no usable
  normal may still sink toward its height via the ray fallback.
- **Image plane (§6.19) quirks**: the plane is ONE per scene in v1 (loading a
  new PNG replaces it); it is deliberately NOT a world-space quad — it fills
  the viewport like the snapshot replay, so windowed views stretch an
  off-aspect PNG exactly the way the replay does (align in the capture
  geometry, ideally F12/fullscreen). While visible it also lands inside F9
  grabs (the grab reads the same final buffer, by design — hide the plane to
  capture clean pixels), and the video replay paints on top of it. The HTML
  viewer export does NOT render planes: the `image_plane` key rides along
  inert and the PNG is not bundled.
- **Not wired**: USDZ export/import existed latently in the web bundle and is
  not exposed here.
- **Known gaps** (PLAN §7): framing-matched SSIM harness (Phase 13),
  packaging (Phase 14), Draco decoding (quarantines cleanly instead),
  PBR-exact material calibration (cosmetic).

---

## 14. Where to look in the code

| Feature | Module |
|---|---|
| App entry / CLI | `src/mindmap/app/main.py` |
| Exe packaging: spec, launcher, icon, build scripts | `packaging/` (`mindmapapp.spec`, `launcher.py`, `version.txt`), `scripts/build_exe.ps1` / `build_linux.sh` / `build_mac.sh`, `scripts/make_icon.py`; CI: `.github/workflows/release.yml`, proof gate `scripts/verify_shot.py`, remote-desktop check `scripts/verify_runpod.ps1`, handbook `docs/CI.md` |
| Window shell, popups, actions | `src/mindmap/app/window.py` (+ overflow header toolbar `header.py`, screen-fit guard `fit.py`, + popup glue `color_popup.py`, `tone_popup.py` (Tone popup `b`, §6.4b), `text_popup.py`, fullscreen mode `fullscreen.py`, Transform-menu actions `window_transform.py`, popup undo-scoping `window_edit.py` (`WindowEditMixin`, split 2026-12-23), game wiring `game.py` (`TriggersMixin`, §6.20)) |
| Scene Outliner dock (element tree, float/dock/maximize) | panel + rows `src/mindmap/app/outliner.py`, dock frame `src/mindmap/app/outliner_dock.py` (`OutlinerDock`, split 2026-12-25 under the 500-line gate; re-exported from `outliner.py`), presentation `src/mindmap/app/outline_data.py`, tree widgets `src/mindmap/app/outline_view.py` |
| Outliner tree classes (branch-safe tree, Icon-column delegate) | `src/mindmap/app/outline_view.py` |
| **Attribute Editor dock (§2)**: scroll-area transform inspector, live undo-scoped edits, deg⇄rad rotation, viewport-first focus (key forwarding + Enter-releases) | `src/mindmap/app/attr_editor.py` (`AttributePanel`, `AttributeDock`), tests `tests/unit/test_attr_editor.py` |
| Dockable-panel creation + header/View toggle glue (outliner + attribute editor) | `src/mindmap/app/docks.py` |
| Screen-space thick lines (`LINE_WIDTH_ROTATE` rotate rings; constant-pixel ribbons) | `src/mindmap/render/thickline.py`, used by `_paint_gizmo` in `src/mindmap/app/viewport_paint.py`; zone-box twin `app/viewport_diag.py` (`_ZONE_VERT`) |
| Menu bar + controls sheet | `src/mindmap/app/menubar.py` |
| **Electron-style theming (§2, 2026-12-26)**: config `ui.*` → palette → ONE app-wide QSS; dark/light, accent, font scaling; live editor + reload; screen-fit overflow | spec+palette `src/mindmap/app/theme.py`, sheet builders `src/mindmap/app/theme_qss.py`, **live Theme Editor dialog** `src/mindmap/app/theme_editor.py`, **surface manifest** `src/mindmap/app/ui_surfaces.py`, **screen-fit guard** `src/mindmap/app/fit.py` (+ panel metrics `app/slides.py`, overlay clamp `app/loading.py`), boot `app/main.py` (`theme.apply`), `MainWindow` (`theme.ensure`), config keys `src/mindmap/config.py` (`ui` defaults), tests `tests/unit/test_theme.py` + `tests/unit/test_theme_editor.py` + `tests/unit/test_theme_manifest.py` + `tests/unit/test_fit.py` |
| Keyboard registry | `src/mindmap/app/keymap.py` |
| Mouse, picking, selection | `src/mindmap/app/viewport.py`, `viewport_pick.py` (splat-vs-topic overlap rule §4; splat-vs-splat `splat_coverage.py`, click-again `pick_click`, twin `htmlexport/static/mm-pick.js`, tests `tests/unit/test_pick_splat_overlap.py`) |
| Selection stroke (silhouette mask + post edge) | `src/mindmap/app/viewport_outline.py`, `app/shaders.py` (`FRAG_SEL_OUTLINE`), `viewport_postfx.py` |
| Link curves + draggable arrow anchors | `src/mindmap/render/procedural.py` (`link_anchor`), `src/mindmap/render/sceneops.py` (`LinkHelperAdapter`, `TransformAdapter` — asset gizmo target, re-exported from `render/gizmo.py`), `viewport_paint.py` (`_rebuild_dynamic`) |
| Edits: add/delete/duplicate, **links**, tours, camera api | `src/mindmap/app/viewport_actions.py`; selection framing (`f`, §8) `src/mindmap/app/viewport_frame.py` (`FrameMixin`: `sel_bounds`, `_frame_fit_distance`, `frame_selection`; legacy `focus_selection` stays in `viewport_actions.py`, §13); scene save/load split to `src/mindmap/app/viewport_scene.py` (`SceneMixin`, 2026-12-23, §10) |
| **Transform gizmo api + pure selection (`q`, §6.5)** | viewport mixin `src/mindmap/app/viewport_gizmo.py` (`GizmoMixin`: `toggle_pure_select`, `gizmo_set_mode`, space + size), handle geometry/drag `src/mindmap/render/gizmo.py` (rotate rings thicken as screen-space ribbons — `LINE_WIDTH_ROTATE` px via `render/thickline.py`, 2026-12-24), bare-key rows `app/keymap.py`, menu/status actions `app/menubar.py`/`app/window_transform.py`, visibility gates in `viewport.py`/`viewport_actions.py`/`viewport_pick.py`, tests `tests/unit/test_pure_select.py` |
| **Re-Arrange Map (§6.15)**: timestamp order + no-overlap layout | pure algorithm `src/mindmap/render/relayout.py` (networkx forest + `spring_layout` seed → AABB relax → compact → scale-out; deps `networkx`+`numpy`), tuning knobs + clamp `src/mindmap/render/spring_tuning.py`, sliders popup `src/mindmap/app/relayout_tuning.py`, viewport action + window helper `src/mindmap/app/viewport_relayout.py`, tests `tests/unit/test_relayout.py` + `tests/unit/test_relayout_tuning.py` |
| **Camera Clipping Planes + focal length (§6.16, Camera menu)**: live near/far/focal sliders, persisted | state + clamps + mm↔fov conversion `src/mindmap/render/camera.py` (`set_clipping`/`set_fov`/`set_focal_length`), viewport actions `app/viewport_actions.py` (`set_clipping`) + `app/viewport_view.py` (`set_focal_length`/`set_fov`/`camera_view_state`), modeless dialog `src/mindmap/app/clipping.py`, window handlers `app/window_camera.py`, consumers `viewport_paint.py`/`viewport_pick.py`/`viewport_postfx.py`/`viewport_splat*.py`/`viewport_frame.py`, persistence `camera_view` in `io/scene_json.py`, tests `tests/unit/test_clipping.py` + `tests/compat/test_camera_view.py` |
| **Free Zoom (View)**: dolly clamp 100–800 → 5–20000 | state + rails `src/mindmap/render/camera.py` (`free_zoom`, `set_free_zoom`, `FREE_MIN/MAX_DISTANCE`), viewport action `app/viewport_actions.py` (`toggle_free_zoom`), menu toggle `app/menubar.py`, action `app/window.py`, tests `tests/unit/test_free_zoom.py` |
| **Walk mode (`/`, §8)**: first-person WASD + right-drag look, editing stays live | controller + movement/speed-key filter `src/mindmap/app/walk.py` (`WalkController`, `MOVE_KEYS` + `SPEED_KEYS`), binding `app/keymap.py` (`toggle_walk`; `+`/`-` gizmo rows note the walk shadow), viewport hooks `app/viewport.py` (RMB-look branch in move, selection/gizmo still live, dblclick arrow-release, wheel→speed), handler `app/window.py`, viewer port `htmlexport/static/mm-walk.js` (§6.13), tests `tests/unit/test_walk_mode.py` + `tests/unit/test_walk_rise.py` + `tests/unit/test_keymap_contract.py` |
| **Game mode (§6.22)**: `--game` / `DEPLOY_GAME_MODE` read-only viewer + runtime F6 player switch — banner hidden, edits locked, triggers play only here | applier `src/mindmap/app/gamemode.py` (`resolve`, `apply`, `enter`/`leave`/`toggle` with a full shell snapshot restore, `LOCKED_ACTIONS`, menu pruning), deploy-time constant `src/mindmap/deploy.py`, CLI flag + boot print `app/main.py`, window ctor kwarg `app/window.py` (`game_mode`, `game_boot`, drop refusal), F6 binding `app/keymap.py` + `_F_KEYS` map + `menu_actions["game_mode"]` `app/menubar.py`, switch handler `act_game_mode` + engine arm/disarm `app/game.py` (`_game_mode_changed`), viewport mouse gate `app/viewport.py` (`edit_locked`, default in `app/viewport_gizmo.py` `GizmoMixin`) + `app/viewport_actions.py` (`release_link_arrow`) + `vp.game_zones` invisible buttons (`app/viewport_pick.py`), tests `tests/unit/test_game_mode.py` |
| **Splat pivot gesture (§7.1/§8/§12)**: Ctrl+click (any camera mode) picks one Gaussian face, floats the insertion helper, and re-anchors the orbit — immediately in orbit mode, at walk exit while walking; Ctrl+double also turns to face it AND auto-walks there (off-height pivots: rise/sink-and-square-up on the face normal) | pure scan `splat_ray_hit(s)` + surface normal `splat_face_normal` + `SplatPickMixin` (`pivot_splat_at`, `_anchor_orbit_on`) `src/mindmap/app/viewport_splat_pick.py`, hooks `app/viewport.py` (`mousePressEvent`/`mouseDoubleClickEvent`), exit anchor `app/walk.py` (`pivot`), gaze aim `walk.WalkController.face`, auto-walk steering `walk.WalkController.walk_to` + `step()` arrival (rise/sink mode: `pivot_normal` → `_wall` anchor, `WALK_TO_STANDOFF/_RISE`), marker height `app/viewport_paint.py` + `app/viewport_actions.py`, floated add-topic placement `render/sceneops.py` (`place_at_marker`), export `htmlexport/collect.py` + `static/mm-scene.js`; the viewer now ships the same gesture — walk port `htmlexport/static/mm-walk.js`, per-Gaussian scan `static/mm-splat.js` (§6.13)), tests `tests/unit/test_splat_pick.py` + `tests/unit/test_walk_rise.py` |
| Sub-scenes (`o`): seed, folder naming, link persistence | `src/mindmap/app/subscene.py` |
| HTML viewer export: scenes/assets/textures packing, payload, viewer | `src/mindmap/htmlexport/` (`collect.py`, `build.py`, `bake.py`, `bundle.py` — SOG LOD bake, `pack.py`, `style.py` + `static/*.js`), GUI glue `src/mindmap/app/export_html.py`, CLI `--export-html [--split] [--lod N]` / `MINDMAP_EXPORT` |
| Image attachments: uid store, sidecar tags, search | `src/mindmap/images.py` (Qt-free), `src/mindmap/app/images_ui.py` |
| Image Gallery window: filter, thumbnails, tag chips | `src/mindmap/app/gallery.py`, `src/mindmap/app/gallery_tags.py` |
| **Video → Mind Map (§6.14)**: full flow + models | `src/mindmap/ai/` (`ollama.py` client, `audio.py` ffmpeg+chunking, `asr.py` pluggable transcribers, `subtitles.py` .vtt/.srt cue ingestion + beside-video discovery, `distill.py` map→digest→outline→detail→links→notes passes (prompts in `prompts.py`, data shaping + validators in `plan_schema.py`, truncation-tolerant `salvage.py` JSON repair), `tree2scene.py` plan→scene (topic-craft via `topicbox.py` — the session-mindmap skill's wrapped/backdropped-text, contrast-override and light-budget rules — plus a build-time no-overlap pass using `render/relayout.py`'s collision engine), `timecode.py` transcript→topic timestamps, `stubglb.py` stub GLB+prompt sidecar, `videojump.py` player seek, `pipeline.py` orchestration), GUI glue `src/mindmap/app/videoimport.py` (dialog + QThread), viewport double-click/hover seek in `src/mindmap/app/viewport.py` (`seek_source_video`, `hover_hint`), outliner **`[tree] | Icon | Label | Type | Time`** columns — orange `▶ mm:ss` Time stamp, per-family glyphs (dot / portal ring / GLB cube / splat diamond / skyline / cube) painted by the Icon-column delegate — in `src/mindmap/app/outliner.py` + `src/mindmap/app/outline_view.py` (`_GlyphDelegate`) + pure helpers `src/mindmap/app/outline_data.py` (`row_visual`, `_icon`), CLI/env `MINDMAP_VIDEO_IMPORT` / `MINDMAP_SUBTITLES` |
| **Entity knowledge fields (§6.17)**: shapes + caps | `src/mindmap/io/entity_meta.py` (normalisers + `resolve_doc`), methods on `SceneEntity` in `src/mindmap/entities.py`, additive codec keys in `src/mindmap/io/scene_json.py`, asset whitelist `src/mindmap/assets/manifest.py` (`_annotation`) + `src/mindmap/app/viewport_assets.py` (`nodes_to_manifest`), undoable edits + hover badge `src/mindmap/app/viewport_meta.py` (`MetaMixin`), panel + `k` action `src/mindmap/app/entity_panel.py` (`EntityMetaDialog`, `EntityPanelMixin`), binding `src/mindmap/app/keymap.py`, viewer badge `src/mindmap/htmlexport/static/mm-viewer.js` (`metaSuffix`) |
| **Entity visibility (§6.21)**: shared hide/show + `h` key | flag + accessors `read_visible`/`write_visible` and `SceneEntity.visible/set_visible/toggle_visible` in `src/mindmap/entities.py`, toggle action `app/viewport_actions.py` (`toggle_visibility`), binding `app/keymap.py` (`h`) + handler `app/window.py`, paint/pick gates `app/viewport_paint.py` (boxes, `_light_entities`, `_paint_topic_lights`, `_text_entities`) + `app/viewport_pick.py`, undo field `app/history.py` (`_TOPIC_FP`), additive codec key `io/scene_json.py`, outliner slashed glyph + `· hidden` row `app/outline_data.py` (`_icon(..., hidden)`, `row_visual`, `scene_signature`) + `app/outliner.py`, export drop `htmlexport/build.py`, tests `tests/unit/test_visibility.py`; the T-popup transform helpers split out to `src/mindmap/entity_text.py` (re-exported by `entities.py`) |
| **Selection lock (§6.23)**: shared `locked` flag + Edit ▸ Lock Selected `Ctrl+K` | flag + accessors `read_locked`/`write_locked` and `SceneEntity.locked/set_locked/toggle_locked` in `src/mindmap/entities.py` (plain-dict helpers so trigger-zone rules share the key), toggle action `app/viewport_actions.py` (`toggle_locked` — shift-buffer + active selection + zone), chord is a **menu QAction shortcut** `app/menubar.py` (Edit ▸ Lock Selected `Ctrl+K`; bare keys stay with `app/keymap.py`, D25), pick skip (topic/GLB/splat + splat-occlusion pool) `app/viewport_pick.py::PickMixin.pick`, undo fields `app/history.py` (`_TOPIC_FP`/`_ASSET_FP`), additive codec `io/scene_json.py` (topic `locked` only-while-locked) + manifest `assets/manifest.py` + trigger rules `game/triggers.py` (`norm_triggers`), outliner `· locked` row suffix + signature `app/outline_data.py` (`scene_signature`) + `app/outliner.py`, export flag passthrough + skip `htmlexport/build.py` + `static/mm-pick.js`, tests `tests/unit/test_locked.py` |
| **Viewport snapshot + in-viewport video playback (§6.18)**: `MindMapCamera` tEXt round-trip, F12 capture dance, two-gate fade machine with independent fade-in/fade-out, QtMultimedia overlay, Snapshots ▸ Edit… fade popup | `src/mindmap/app/snapshot.py` (`build_meta`/`save_rgba_png`/`load_meta`/`apply_meta`/`find_sibling_video`/`embed_fades` + window `SnapshotMixin` incl. `act_snapshot_edit`/`apply_snapshot_fades`), fade dialog `src/mindmap/app/snapshot_edit.py` (`SnapshotFadeDialog`), viewport glue `src/mindmap/app/video_overlay.py` (`OverlayMixin`: walk/fullscreen orchestration, input guards, re-exports), session core `src/mindmap/app/overlay_session.py` (`OverlayState`, `VideoPlayer`, `SnapshotOverlay` + quad shaders), `grab_next(meta=…)` in `src/mindmap/app/viewport_paint.py`, overlay+grab block in `src/mindmap/app/viewport_postfx.py`, binding `F9` save + `F8` load `src/mindmap/app/keymap.py`, env `MINDMAP_SNAPSHOT_FADE`, tests `tests/unit/test_snapshot.py` + `tests/unit/test_video_overlay.py` + `tests/unit/test_overlay_hardening.py` + `tests/unit/test_snapshot_fades.py` |
| **Scene triggers, zones, clicks & sound (§6.20/§6.20b)**: rules → events → conditions → actions | Qt-free rule engine `src/mindmap/game/triggers.py` (`norm_triggers` schema sanitiser + `TriggerEngine`: `feed_event`/`poll_camera`, facing cone `facing_angle_deg`, click subject matching, `when`-gate retry) + gate conditions `src/mindmap/game/conditions.py` (`norm_conds`/`conds_ok`, colour-canonical `==`, MISSING sentinel), window glue + action registry + `apply_attr` + `when`-observer `_game_observe` + mode arming `_game_mode_changed` `src/mindmap/app/game.py` (`TriggersMixin`), ambient/SFX `src/mindmap/app/audio.py` (`AudioBus`), codec key `src/mindmap/io/scene_json.py` (+ `save_state`/`iter_load_state` wiring in `app/viewport_scene.py`), event sources `app/video_overlay.py` (`on_overlay_event`, `OverlayState.natural_end`) + `app/loading.py` (`_game_scene_loaded`) + `app/viewport_pick.py` (`select_with_click`/`report_scene_click`/`_pick_zone_box`, game-mode invisible-button pick candidates), authoring UI `src/mindmap/app/trigger_ui.py` (`TriggerDialog`/`TriggerUIMixin`/`look_angles`) + condition form rows `src/mindmap/app/trigger_ui_conds.py` (`ConditionRows`, `new_rule` presets) + F7 zone boxes `app/viewport_diag.py` (`ZonePreviewMixin`, painted from `viewport_paint.py`, phases from `TriggerEngine.zone_vis` incl. violet `wait`, fat-line `_ZONE_VERT` + `_zone_thick_data`) + gizmo/outliner zone editing (`ZoneAdapter` in `render/sceneops.py`, `zone` kind in `viewport_pick._select_at`/`sel_center`, Triggers rows in `app/outliner.py` + `outline_data.py`, `delete_trigger_zone`), recipes `docs/gameActionExamples.md`, tests `tests/unit/test_triggers.py` + `tests/unit/test_audio.py` + `tests/unit/test_trigger_ui.py`, env `MINDMAP_NO_SOUND` |
| **Image plane (§6.19)**: Maya-style camera-parented PNG backdrop | entity + paint pass `src/mindmap/app/image_plane.py` (`ImagePlaneMixin`: record api, uid-keyed texture, `_paint_planes` hook), manager dialog + File/Edit actions `src/mindmap/app/image_plane_ui.py` (`ImagePlaneDialog`, `ImagePlaneUIMixin`), codec key `src/mindmap/io/scene_json.py` (`norm_plane`), load/save wiring `app/viewport_scene.py` (`save_state`/`iter_load_state`, split from `viewport_actions.py` 2026-12-23), selection `app/viewport_pick.py` (`_select_at` "plane"), undo `app/history.py` (`_plane_fp`), outliner CAMERA group + amber glyph `app/outliner.py`/`app/outline_data.py` (`_icon("plane")`), post-chain hook `app/viewport_postfx.py`, tests `tests/unit/test_image_plane.py` + outliner rows in `tests/unit/test_outliner.py` |
| Gallery zoom/pan canvas, attach tag dialog | `src/mindmap/app/image_canvas.py`, `app/dialogs.py` (`AttachImagesDialog`) |
| Scene back/home/forward history + header pills (§6.11) | `src/mindmap/app/scenenav.py` |
| Undo/redo snapshots | `src/mindmap/app/history.py` |
| GLB pipeline | `src/mindmap/app/viewport_assets.py`, `src/mindmap/app/viewport_asset_job.py` (threaded decode pump + upload budget), `src/mindmap/assets/` |
| Gaussian splats: decode / sort / GPU draw / scene pass / HTML export | `src/mindmap/assets/splat.py` (streaming decoder, `file_fraction` for the load bar), `src/mindmap/assets/splat_math.py` (quaternion/sigmoid helpers, robust stats `_bbox_and_percentiles`), `src/mindmap/render/splatsort.py` (CPU oracle + `visible_mask`/`CULL_SLOT`/`kept_count`), `src/mindmap/render/splatpack.py` (shared texel packers), `src/mindmap/render/splatsort_gpu.py` (GL 4.3 compute sort + M6 cull + barriers + indirect draw count, F1), `src/mindmap/render/splatsort_passes.py` (deterministic GPU sort passes: group histogram, column scan, in-group bitonic scatter), `src/mindmap/render/splatattr.py` (F3 prep-dispatch attribute chunks + `attr_cpu` oracle), `src/mindmap/render/splatgpu.py` (textures incl. attr, streamed upload, slim/fat indirect draw), `src/mindmap/render/splatshaders.py` (`VERT_SPLAT`/`FRAG_SPLAT`/`VERT_SPLAT_ATTR`), `src/mindmap/app/viewport_splats.py` (pump, cull params, draw pass), `src/mindmap/app/viewport_splat_lod.py` (View ▸ Splat detail F2/F4 + adaptive LOD controller — min_px gate for per-record scenes, LOD-budget governor `_splat_budget_scale` for bundle scenes — and View ▸ Max Splat LOD cap `set_splat_lod_cap`; the CLI `--lod N` boot pin applies the same cap in `gui()` and ticks the radio via `sync_splat_lod_cap` in `app/menubar.py`); viewer twin `src/mindmap/htmlexport/static/mm-splat.js` + the GLSL in `mm-shaders.js`; spike `scripts/diag_splat_standalone.py`, bench `scripts/bench_splat_sort.py`, scene FPS `scripts/bench_splat_fps.py`, flight replay `scripts/bench_lod_flight.py` (plays a `lodRecordings/` capture's camera path through the windowless viewport and A/B's frame ms + LOD telemetry), e2e smoke `scripts/smoke_export_splat.py`; tests `tests/unit/test_splat_cull.py`, `test_splat_sort_gpu.py`, `test_splat_render.py`, `test_splat_attr.py` (F1/F3 GPU gates), `test_splat_integration.py` (detail modes/menu/adaptive, LOD cap/menu) |
| Scene codec (`scene.json`) | `src/mindmap/io/scene_json.py` |
| **Session thinking maps (`sessions/`, §10.1)** | project skill `.opencode/skills/session-mindmap/` — `SKILL.md`, `scripts/build_thoughtmap.py` (spec→scenes via the real codec), `scripts/audit_scenes.py` (contract audit), `scripts/sync_exe.ps1`, `references/`, bundled `bin/MindMapApp.exe` (git-ignored) |
| Staged loading + progress wheel | `src/mindmap/app/loading.py`; per-frame text-label build budget + dead-uid-only cache eviction in `src/mindmap/app/viewport_paint.py` / `viewport_actions.py` (mesh math `src/mindmap/render/textgeom.py`, batched `_band_chain`) |
| **Update Scene (`Ctrl+U`)**: overwrite + `.versions/<stem>_vNNN.json` archive + progress narration; SAVE/LOAD actions live here too (split from `window.py`) | `src/mindmap/app/scenefile.py`, tests `tests/unit/test_scene_update.py` |
| SOG LOD bundles (`lod-meta.json`): tree index, chunk decode, viewport chunk nodes, ramp LOD | `src/mindmap/assets/sog_lod_tree.py`, `src/mindmap/assets/sog_lod.py` (chunk decode + `sample_positions` level-0 placement sample), `src/mindmap/app/viewport_splat_bundle.py`, `src/mindmap/app/viewport_splat_refine.py` (`_bundle_refine` + `block_cull_boxes` padded culling + staleness-gated `_bundle_prune_gpu` + superseded-decode `_cancel_superseded`; pure geometry split to `app/splat_lod_geom.py` under the 500-line rule, re-exported), `src/mindmap/app/viewport_splat_upload.py` (`SplatUploadMixin`: `_bundle_warm_drawn` first-exposure warm uploads + `_splat_priority_uploads`) + `src/mindmap/assets/sog_lod_rings.py` (level ramp + blend + the View ▸ Max Splat LOD window, `window_finest`, and `fit_ramp_budget` — the budget fit with searched near-pin slack), `src/mindmap/app/viewport_lod_rings.py` (overlay), `src/mindmap/app/viewport_lod_osd.py` (`\` LOD budget OSD: text panel of budget consumption + disappearance flags, `st.budget`/`st.over_budget` recorded by `_bundle_refine`, font size from config `splat.osd_font_px`, **camera+telemetry recording** while shown + `.` **playback** engine, and the programmatic `start_lod_playback` used by the boot CLI `--play-lod REC --warmup SEC` (main.py `gui()`: plays that capture after scene-load + warm-up, no live recording armed); field guide `docs/lodDiagnostics.md`), `src/mindmap/app/lod_osd_text.py` (Qt-free snapshot + panel formatter shared by live panel and replay), `src/mindmap/app/lod_recorder.py` (`LodTrack` capture file, `lodRecordings/`, `load_capture` resolver for `--play-lod`), `src/mindmap/app/lod_path.py` (world-space replay path painter) (Qt-free decoders; draw path in `viewport_splats.py`) |
| Camera, tweens, gizmo, SAO, text geometry | `src/mindmap/render/` |
| **Black Fog + fog shaping (§9, Camera ▸ `Ctrl+B` / Fog Settings…)** | state `fog_enabled` + `fog_color`/`fog_density`/`fog_falloff`/`fog_opacity`/`fog_*_distance` in `app/viewport.py`, `set_fog`/`set_fog_attr`/`apply_fog_settings`/`_apply_fog_uniform`/`camera_view_state` in `app/viewport_view.py`, shared chunk + uniform writer `src/mindmap/render/fog.py` (used by the six programs of `app/shaders.py`, `render/splatshaders.py` and `render/splatstoch_shaders.py`), modeless dialog `app/fog_dialog.py`, menu + actions `app/menubar.py`/`app/window_camera.py`, persistence `camera_view` in `io/scene_json.py`, tests `tests/unit/test_fog_toggle.py` + `tests/compat/test_camera_view.py` |
| Tuning constants | `src/mindmap/spec_constants.py` |
| Historical web spec | `docs/parity-spec.md` |

# CI.md — cross-platform builds & verification

Everything about building MindMapApp for **Windows / Linux / macOS**, proving
the UI actually launches, and doing interactive remote checks. Landed
2026-12-22 (commit `e3dcad2`); app-facing docs live in `Functions.md` §1.

```
 your Win10 box ──push──> GitHub repo (public)
                            │  workflow_dispatch (button)  or  push tag v*
                            ▼
              .github/workflows/release.yml
        ┌──────────────┬──────────────┬──────────────┐
        │ windows      │ ubuntu-22.04 │ macos-14     │      FREE
        │ latest       │              │ (Apple       │  (public repo,
        │ build+check  │ build+check  │  Silicon)    │   standard runners)
        │ +export      │ +xvfb shot   │ +codesign    │
        └──────┬───────┴──────┬───────┴──────┬───────┘
               └──── artifacts (zip + shot.png + export.html) ────┐
                        tag runs only ──> GitHub Release ◄────────┘
                                       │
 interactive click-check (optional)    │  download zip
               RunPod GPU pod ◄────────┘   noVNC desktop URL in browser
```

---

## 1. The pieces (where things live)

| File | Role |
|---|---|
| `packaging/mindmapapp.spec` | One PyInstaller spec, all three OSes (win: ico+version.txt; mac: PNG icon inside a `BUNDLE(...)` `.app`; linux: plain onefile) |
| `scripts/build_exe.ps1` | Windows build → `dist\MindMapApp-<ver>-win64.zip` (`-SkipAssets` omits demo GLBs) |
| `scripts/build_linux.sh` | Linux build → `dist/MindMapApp-<ver>-linux-<arch>.zip` (`SKIP_ASSETS=1` env) |
| `scripts/build_mac.sh` | macOS build → `dist/MindMapApp-<ver>-macos-<arch>.zip`, ad-hoc `codesign` |
| `scripts/make_icon.py` | Regenerates `packaging/MindMapApp.ico` **and** `.png` (mac icon source); every build script runs it first |
| `.github/workflows/release.yml` | The pipeline (section 3) |
| `scripts/verify_shot.py` | Screenshot sanity gate: exists, ≥640 px wide, has contrast (flat or dark-with-no-contrast frames fail) |
| `scripts/verify_runpod.ps1` | On-demand cloud desktop for the Linux build (section 5) |
| `src/mindmap/images.py` | Frozen `images_dir()` → `assets/images` beside the exe **or beside the `.app`** on macOS |
| `src/mindmap/config.py` | Frozen config → `config/mindmap.json` beside the exe/app (all three build scripts stage `config/` into the zips) |

Contract that holds on every OS: onefile binary, demo assets **next to** the
binary (replaceable without rebuilding), `assets/splats` + `assets/tmp` never
staged (build aborts on leak), CLI modes identical (`scene.json`, `--check`,
`--screenshot out.png`, `--export-html out.html`, `--assets`, `--perf`,
`MINDMAP_*` env hooks).

## 2. Building by hand

PyInstaller **cannot cross-compile** — build each target on its own OS:

```powershell
# Windows (this machine)
.\scripts\build_exe.ps1                # full zip incl. demo GLBs
.\scripts\build_exe.ps1 -SkipAssets    # lean zip (~148 MB)
```

```bash
# Ubuntu/Debian (or the GitHub runner does it for you)
python3.12 -m venv .venv && .venv/bin/pip install -e ".[test]" pyinstaller
SKIP_ASSETS=1 ./scripts/build_linux.sh

# Apple Silicon Mac
SKIP_ASSETS=1 ./scripts/build_mac.sh
```

Post-build smoke on any OS: `MindMapApp --check`, then
`MindMapApp --screenshot shot.png` (Linux headless:
`QT_QPA_PLATFORM=xcb xvfb-run -a dist/MindMapApp --screenshot shot.png`).

**Windows gotcha:** the exe is `console=False` (GUI subsystem) — PowerShell/cmd
do NOT wait for it. Use `Start-Process -Wait -PassThru` and read `.ExitCode`
(the workflow does this too).

## 3. GitHub Actions — how to trigger

Repo: `https://github.com/oneStopAiNz/mindMapPython` (**public** ⇒ standard
runners, including macOS, are free — no subscription, no setup beyond the
committed workflow).

**Option A — the button (on-demand builds, artifacts only):**
1. GitHub ▸ **Actions** tab ▸ "Build & verify (win / linux / mac)"
2. Right side: **Run workflow** ▸ `main` ▸ optional `ship_assets` checkbox
   (bundles the ~292 MB demo GLBs into the zips — off by default to stay
   under artifact storage)
3. ~15–30 min: three matrix legs; grab `MindMapApp-<target>.zip` + proof
   `shot.png` from the run's Artifacts section.

**Option B — a tag (same builds, plus publishes a GitHub Release):**
```powershell
git tag v0.1.0; git push origin v0.1.0
```
Bump the version **before** tagging - four hand-maintained copies:
`pyproject.toml` (the zip name comes from here), `src/mindmap/__init__.py`,
`packaging/version.txt` (win32 version resource, both tuples + both strings)
and the `CFBundle*Version*` pair in `packaging/mindmapapp.spec`. `v0.1.1` was
tagged without it, so its zips and exe still reported `0.1.0`.
The `release` job then attaches all three zips + screenshots to a
`Releases ▸ v0.1.0` page. Re-pushing is safe (falls back to
`gh release upload --clobber`).

**Option C — CLI without the website** (needs `gh` or a token):
```powershell
gh workflow run release.yml --ref main -f ship_assets=false
```

### What each leg runs (in order)

| Step | windows | linux | macos |
|---|---|---|---|
| apt deps (xcb libs, xvfb, zip, **libva2/libva-drm2/libpulse0**) | — | ✓ | — |
| venv + `-e ".[test]" pyinstaller av faster-whisper onnxruntime` | ✓ | ✓ | ✓ |
| Qt runtime deps gate (`import PySide6.QtMultimedia`, else prints unresolved sonames) | — | ✓ | — |
| PyInstaller build script | `build_exe.ps1` | `build_linux.sh` | `build_mac.sh` + ad-hoc codesign |
| `pytest tests -q -m "not gpu and not slow"` | direct | under `xvfb-run` | direct |
| frozen `--check` | Start-Process -Wait | `dist/MindMapApp` | `.app/Contents/MacOS/…` |
| frozen `--export-html export.html` + `test -s` | ✓ | ✓ | ✓ |
| **UI launch proof** `--screenshot` + `verify_shot.py` | **skipped**¹ | Xvfb (llvmpipe GL) | runner's WindowServer² |
| artifacts: `MindMapApp-<target>` (zip) + `-proof` (png/html) | ✓ | ✓ | ✓ |

¹ GitHub Windows runners have no OpenGL 3.3 device — the visual check stays on
real desktops (yours, or the RunPod path for Linux). Their `--check`/
`--export-html` legs still gate the build.
² If the mac runner's legacy-GL layer refuses the context, this step fails
red — that is the experiment still pending (section 6).

## 4. Where the results live

- **Dispatch runs:** Actions run page → Artifacts (`retention 14 d`).
- **Tag runs:** GitHub **Releases** page: `MindMapApp-*-win64.zip`,
  `…-linux-x86_64.zip`, `…-macos-arm64.zip` + `shot.png` per OS.
- Failure triage: open the failed job → the step name maps 1:1 to the table
  above.

## 5. Interactive cloud desktop (RunPod, on demand)

For when a screenshot isn't enough and you want to **click the Linux UI**:

```powershell
# one-time: account at console.runpod.io -> Account -> API Keys, add ~$5 credit
$env:RUNPOD_API_KEY = 'rpdr_...'      # set persistently via [Environment]::SetEnvironmentVariable if you like

.\scripts\verify_runpod.ps1 start                          # uses latest release linux zip
.\scripts\verify_runpod.ps1 start -AppUrl <zip-url>        # or any zip (a dispatch artifact won't work — needs an auth header; tag a release or use -AppUrl to a file share)
.\scripts\verify_runpod.ps1 status -PodId <id>
.\scripts\verify_runpod.ps1 stop   -PodId <id>             # ALWAYS when done (per-second billing)
```

What `start` does: flashes a Secure pod (default `NVIDIA RTX A5000`,
~$0.27/hr, billed per second) on `runpod/pytorch` (Ubuntu 22.04), which
installs Xvfb + x11vnc + noVNC, downloads the zip, boots MindMapApp under
real NVIDIA GL, serves `/opt/evidence` (boot.png, check.log, app.log) on
port 8081 and the desktop on 6080. Prints:

```
https://<pod>-6080.proxy.runpod.net/vnc.html   (password shown in output)
https://<pod>-8081.proxy.runpod.net/boot.png
```

Notes: first boot ≈ 3–4 min (apt + download). The pod carries a **real NVIDIA
GPU**, so it is also the natural place to run the `-m gpu` suites that
llvmpipe cannot (see §7) — the current bootstrap serves noVNC + the evidence
folder only; adding `openssh-server` (port `22/tcp` + printing `portMappings`)
is a straight-forward extension if you want a shell in the pod. Proxy idle-connections drop
after ~100 s — reconnect. URLs are unauthenticated except the VNC password:
treat the session as "public but obscure" and `stop` immediately after.
No volume is created, so nothing persists or bills after stop.

## 6. Pending / needed from you

| # | Item | Why / state |
|---|---|---|
| 1 | ~~Watch dispatch runs~~ **DONE — run #4 all-green** ([50843697264](https://github.com/oneStopAiNz/mindMapPython/actions/runs/50843697264)) | win64, linux **and** macOS all passed build → pytest → `--check` → `--export-html`, and both GUI legs produced real rendered frames (gates green). Evidence stored in-repo: `docs/captures/2026-12-22_ci_linux_xvfb.png`, `docs/captures/2026-12-22_ci_macos_m1.png`. Fixes along the way: run-1 repo gap + linux script bug (`87c9df8`), run-2 test platform bugs (`630bc53`), run-3 xcb deps + `macos-15` label (`dbd5247`). |
| 2a | ~~Demo-asset gap~~ **DECIDED 2026-12-22: keep local-only** | `.gitignore`'s unanchored `assets/` had shadowed 9 source modules (now committed — that was a bug) **and** the extra demo GLBs + `assets/images/` (that part was effectively policy). Policy is now explicit: `/assets/*.glb` + `/assets/images/` ignored with the five tracked corpus files negated. CI `ship_assets` zips therefore contain the **five committed GLBs**, nothing else from that folder. |
| 2 | **RunPod key + credit** | `RUNPOD_API_KEY` is not set anywhere yet — section 5 can't run until you create the account/key (~$5 lasts a year of checks). |
| 3 | ~~Decide on a release tag~~ **DONE — v0.1.0 live** | [Releases ▸ v0.1.0](https://github.com/oneStopAiNz/mindMapPython/releases/tag/v0.1.0): three zips (win 149 MB, linux 190 MB, mac 107 MB) + both proof screenshots, published by run `50854617663` and anonymously verified, including the `config/mindmap.json` entry inside the win64 zip (the LOD-bundles fix). Future releases = just push a new tag. |
| 4 | Optional: one `ship_assets=true` dispatch | Proves the fat zips (<500 MB artifact storage budget) if you ever distribute the demo GLBs in-band. |
| 5 | Optional: install **GitHub CLI** (`winget install GitHub.cli`) | Nicer way to dispatch/watch runs than the browser; the workflow itself needs nothing. |
| 6 | Deferred decisions | macOS interactive testing (EC2 Mac ≈ $15.60/day minimum, or a rented Mac as self-hosted runner), Apple Developer ID + notarization ($99/yr — only needed for third-party distribution), persistent Oracle free VM, `.deb`/AppImage per PLAN.md §5. |

## 7. Troubleshooting quick table

| Symptom | Cause / fix |
|---|---|
| LOD splat scene loads fine from source but the **distributed exe** shows no splats | the packaged app reads `config/mindmap.json` **beside the exe/app** (`lod_bundles` etc. default off). Build scripts ≥ 2026-12-22 ship `config/` in every zip; for an old exe: set `MINDMAP_CONFIG` or drop the folder next to it |
| release job: `failed to run git: not a git repository` | `gh` resolves the repo from the git cwd — the release job needs `actions/checkout` first |
| release job: `HTTP 404 …assets?name=shot.png` then `release not found` | duplicate asset basenames from two proof artifacts + one-shot `gh release create`; now draft → unique names (`<artifact>-shot.png`) → upload --clobber → publish |
| macos job "cancelled" after long queue or in ~1 s with 0 steps | label availability: `macos-latest` queued forever, `macos-14` rejected instantly (retired image); **`macos-15` works** — verified green run #4. Free-tier mac queues are also capacity-flaky: if a leg sits queued ~15 min then cancels, use **Re-run failed jobs** on the run page — only macos redoes itself, then `release` proceeds |
| windows leg "still queued" for ages | macOS/Windows runners provision slower than Linux — wait; `fail-fast: false` keeps the other legs going |
| linux `--screenshot` TIMEOUT | glcontext picked a backend with no GLX under Xvfb — ensure `libgl1`/`libglx` installed (workflow does) and `QT_QPA_PLATFORM=xcb` |
| linux pytest cascade: `ImportError: libva-drm.so.2: cannot open shared object file` in `test_audio.py` / `test_video_overlay.py` (plus `test_ambient_starts_looping_and_fades_in` asserting `loops is None`) | the runner image has no QtMultimedia deps — Qt's bundled FFmpeg links `libva.so.2`, `libva-drm.so.2`, `libpulse.so.0`, so `import PySide6.QtMultimedia` fails and `AudioBus._new_channel` never reaches `setLoops()`. Fixed in the apt list (`libva2 libva-drm2 libpulse0`, run #8 / tag v0.1.1, 2026-12-25); the "Qt runtime deps (linux)" step now fails fast with the unresolved sonames instead of a test cascade. Same libs are a **runtime** requirement for the shipped Linux zip (`scripts/build_linux.sh` README). Note: **Re-run failed jobs** on run #8 cannot fix this — a tag run replays the workflow file as it existed on the tag commit; land the fix on `main` and push a new tag |
| mac leg fails at context creation | runner's legacy GL unsupported/refused — fall back: keep `--check`+`--export-html` gates, use a real Mac (rented/self-hosted runner) for the visual proof |
| `verify_shot` fails a legit dark frame | contrast thresholds in `scripts/verify_shot.py::verdict` — tune there, not in CI |
| zip huge / artifact upload fails | you used `ship_assets=true`; artifact storage is ~500 MB/account — tag a Release instead (no cap on public repos) |
| frozen mac can't find `assets/images` | assets must sit **beside `MindMapApp.app`**, not inside it (`images.py::images_dir` bundle logic, unit-tested) |
| Gatekeeper blocks the app on your Mac | expected (ad-hoc signed): right-click ▸ Open once, or `xattr -dr com.apple.quarantine MindMapApp.app` |
| `pytest -m gpu` fails on CI linux | expected — llvmpipe creates a 4.5 context but rejects parts of the indirect-draw path (`GL_INVALID_OPERATION`); GPU suites are deselected in CI, run them inside the RunPod pod (real NVIDIA) instead |
| test green locally, red on linux CI | platform assumption in the test (path case, separators) — gate on `sys.platform` like `test_record_leave_skips_noop_moves` |
| RunPod pod never RUNNING | region/GPU stock — pass `-GpuTypeId 'NVIDIA GeForce RTX 4090'` (or A6000) and retry; check credit balance |

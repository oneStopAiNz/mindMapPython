"""MindMapApp entry point.

    mindmapapp [--check] [--screenshot out.png] [scene.json] [--lod N]
    mindmapapp [scene.json] --export-html out.html [--split] [--lod N]
    mindmapapp [scene.json] --play-lod REC.json [--warmup SEC]

--check        headless self-test (deps, bundled assets, contract values)
--screenshot   boot the GUI, capture the viewport after the first frames, quit
               (CI smoke for the Qt<->moderngl bridge; needs a GL-capable session)
--export-html  headless: pack the scene (+ its 'o' sub-scene graph, GLB
               geometry, textures, colours, cameras, SOG LOD bundles baked to
               one splat level) into one self-sustaining HTML viewer file,
               then exit — no window, no GPU context
--lod N        SOG LOD level. With --export-html: the bundle level to bake
               (0 = finest; default = each bundle's coarsest, like the app's
               Stage A; clamped to the bundle). Alone with a GUI scene boot:
               0..6 pins View ▸ Max Splat LOD before the scene loads — nothing
               finer than LN is ever decoded or drawn, so adaptive loading
               ramps between the coarsest fallback and LN (0 = full detail,
               6 = coarsest only)
--play-lod REC GUI: once the scene has loaded, replay an LOD capture
               (lodRecordings/lodcap_*.json — a file path, or a folder to take
               its newest) exactly like the `.` key: the camera walks the
               recorded path and the OSD panel shows the recorded telemetry
--warmup SEC   with --play-lod: after the scene load finishes, let the view
               sit this many seconds (LOD ramp settles, caches warm) before
               playback starts; 0 (default) plays as soon as the scene lands
--game         GAME MODE viewer boot: the header banner is hidden, the menu
               bar keeps only File ▸ Load Scene… / File ▸ Exit, and all scene
               edits are locked (selection, camera navigation, walk mode and
               the trigger layer stay live). Packaged builds can ship this
               state without the flag by flipping DEPLOY_GAME_MODE in
               mindmap/deploy.py before compiling the exe (app/gamemode.py)

When scene.json is given, the default boot map (topics + skyline fillers) is
never built; the file streams in through the floating progress wheel
(app/loading.py) instead. A failed load falls back to the default map.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _data_root() -> Path:
    return Path(__file__).resolve().parent.parent / "data"


def check() -> int:
    ok = True
    try:
        import moderngl  # noqa: F401
        import numpy  # noqa: F401
        import pygltflib  # noqa: F401
        import trimesh  # noqa: F401
    except ImportError as e:
        print(f"[check] dependency missing: {e}")
        ok = False

    # QtMultimedia is imported lazily by the snapshot video overlay (app/
    # overlay_session.py) and game audio (app/audio.py). A packaged build that
    # excluded it turned F8 replay into an invisible in-slot ModuleNotFoundError
    # with the overlay input guards swallowing every mouse event (freeze,
    # 2026-12-23) - --check must keep catching it, in the exe and in CI.
    try:
        from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer, QVideoSink  # noqa: F401
    except ImportError as e:
        print(f"[check] QtMultimedia missing (snapshot replay would be dead): {e}")
        ok = False

    required = [
        "fonts/helvetiker_bold.typeface.json",
        "textures/grid.jpg",
        "icons/lightIcon.png", "icons/lightIcon_alpha.png",
        "icons/settingsIcon.png", "icons/settingsIcon_diff.png",
        "icons/colorPallette.png", "icons/colorPallette_alpha.png",
        "icons/backButton.png", "icons/backButton_alpha.png",
        "icons/typographyIcon.png", "icons/typographyIcon_alpha.png",
        "icons/dimensions.png", "icons/dimensions_alpha.png",
        "icons/home.svg",
    ]
    for rel in required:
        if not (_data_root() / rel).exists():
            print(f"[check] missing asset: {rel}")
            ok = False

    from mindmap.spec_constants import CAMERA, CONTROLS, TWEEN, WORLD
    assert CAMERA.fov == 60.0 and CONTROLS.damping_factor == 0.05
    assert TWEEN.settle_offset == (0.0, 100.0, -200.0)
    assert WORLD.fog_density_exp2 == 0.002

    print("[check] OK" if ok else "[check] FAILED")
    return 0 if ok else 1


def _env_tune_runtime(runtime: dict) -> dict:
    """Apply the MINDMAP_* boot env hooks to a runtime dict — same semantics
    main.gui applies to the live viewport, so a CLI export matches a CLI boot
    1:1 (SAO state, glitch, lights off, extra GLBs, asset label)."""
    import os
    import uuid
    sao_env = os.environ.get("MINDMAP_SAO")
    if sao_env is not None:
        runtime["flags"]["sao"] = sao_env != "0"
    glitch_uid = os.environ.get("MINDMAP_GLITCH")
    if glitch_uid:
        for t in runtime["topics"]:
            if t.get("uid") == glitch_uid:
                t["glitch"] = True
    lights_off = os.environ.get("MINDMAP_LIGHTOFF")
    if lights_off:
        wanted = None
        if lights_off.strip() != "all":
            wanted = {u.strip() for u in lights_off.split(",")}
        for t in runtime["topics"]:
            if wanted is None or t.get("uid") in wanted:
                t["light_off"] = True
    addglb = os.environ.get("MINDMAP_ADDGLB")
    if addglb:
        from mindmap.assets.manifest import normalize as normalize_assets
        files = [f for f in addglb.split(";") if f.strip()]
        base = len(runtime["assets"])
        runtime["assets"].extend(normalize_assets([{
            "uid": str(uuid.uuid4()), "file": f.replace("\\", "/"),
            "name": Path(f).stem,
            "transform": {"position": [i * 160.0, 0.0, 0.0],
                          "rotation": [0.0, 0.0, 0.0], "scale": [100.0] * 3},
            "visible": True, "cullable": True,
        } for i, f in enumerate(files)]))
        label = os.environ.get("MINDMAP_ASSET_LABEL")
        if label and len(runtime["assets"]) > base:
            node = runtime["assets"][-1]
            node["message"] = label
            node["has_light"] = True
            node["light_off"] = False
    return runtime


def export_cli(scene: str | None, out: str, split: bool = False,
               assets: str | None = None, lod: int | None = None) -> int:
    """Headless HTML export: scene file (or the boot map) -> single viewer.
    ``lod`` picks the SOG bundle level to bake (0 = finest; default = the
    bundle's coarsest, the set the app always draws)."""
    from mindmap.htmlexport import (boot_document, export_document_html,
                                    export_scene_html, stats_report)

    mode = "split" if split else "inline"

    def tune(runtime):
        _env_tune_runtime(runtime)
        if assets:
            from mindmap.assets.manifest import default_layout, normalize, scan
            runtime["assets"].extend(normalize(default_layout(scan(assets))))

    if scene:
        report = export_scene_html(out, scene, mode=mode, log=print, tune=tune,
                                   splat_lod=lod)
    else:
        report = export_document_html(out, boot_document(), mode=mode,
                                      log=print, tune=tune, splat_lod=lod)
    print(f"[export-html] {out}: {stats_report(report)}")
    if report.get("warnings"):
        print("[export-html] re-seeded missing sub-scenes: "
              + ", ".join(report["warnings"]))
    return 0


def gui(scene: str | None = None, screenshot: str | None = None,
        assets: str | None = None, perf: int = 0,
        splat_lod: int | None = None, play_lod: str | None = None,
        warmup: float = 0.0, game: bool = False) -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtGui import QSurfaceFormat
    from PySide6.QtWidgets import QApplication

    fmt = QSurfaceFormat()
    fmt.setVersion(4, 3)
    fmt.setProfile(QSurfaceFormat.CoreProfile)
    QSurfaceFormat.setDefaultFormat(fmt)

    app = QApplication(sys.argv[:1])
    # One app-wide Electron-style stylesheet + UI font, from config ui.* keys
    # (theme/accent/font_family/font_px) — see app/theme.py + ui_surfaces.py.
    from mindmap.app import theme
    theme.apply(app)
    from mindmap.app.refine_status import RefineStatus
    from mindmap.app.window import MainWindow
    from mindmap.app import gamemode
    from mindmap import deploy

    # GAME MODE: the --game flag, or the compiled-in deploy global set before
    # building the exe (mindmap/deploy.py) — no env var, nothing to control at
    # the compile machine beyond editing that one line.
    game = gamemode.resolve(game, deploy.DEPLOY_GAME_MODE)
    if game:
        print("[game] booting in GAME MODE: edits locked, only File > Load "
              "Scene / Exit are available")

    # --play-lod REC: read the capture up front so a bad path fails before a
    # window ever opens (LodTrack is Qt-free). --warmup counts from scene-load
    # completion: the LOD ramp needs that time to settle before the recorded
    # camera path starts demanding chunks.
    lod_track = None
    if play_lod:
        from mindmap.app.lod_recorder import load_capture
        try:
            lod_track = load_capture(play_lod)
        except (OSError, ValueError) as ex:
            print(f"[lod-play] cannot load {play_lod}: {ex}")
            return 6
        print(f"[lod-play] {Path(play_lod).name}: {len(lod_track.samples)} "
              f"samples / {lod_track.duration_ms() / 1000.0:.0f}s, "
              f"warm-up {warmup:g}s after scene load")

    # A scene file on the CLI replaces the whole default map, so don't build
    # it at all: boot_scene=False skips the 4 topics + 1500 filler cubes and
    # open_scene() streams straight into the floating progress wheel.
    win = MainWindow(boot_scene=scene is None, game_mode=game)
    win.show()
    win.refine_status = RefineStatus(win, win.viewport)     # splat LOD status-bar line

    # --lod N on a GUI boot: pin View ▸ Max Splat LOD BEFORE any bundle can
    # load, so the scene streams straight into the capped ramp (same cap the
    # menu sets; 0 = finest = unrestricted). The menu radio is ticked to match.
    if splat_lod is not None:
        from mindmap.app.menubar import sync_splat_lod_cap
        cap = win.viewport.set_splat_lod_cap(splat_lod)
        sync_splat_lod_cap(win, cap)
        print(f"[lod] max splat LOD: "
              + ("no cap (all levels)" if cap is None or cap == 0
                 else f"finest loaded L{cap}"))

    # headless/CI video distill: MINDMAP_VIDEO_IMPORT=<video>[;<out.json>] runs
    # the full pipeline at boot, then opens the generated scene (app/videoimport.py)
    win._maybe_auto_import_video()

    def _lod_start(_n=0):
        if win.viewport.start_lod_playback(lod_track):
            print("[lod-play] started: '.' pause, ',' back, wheel scrub, "
                  "'\\' ends")
        else:
            print("[lod-play] capture has no usable camera path - not playing")
    # on_done (staged flow) fires once the scene is fully live: the warm-up
    # countdown runs from there. With the boot map (no scene arg) MainWindow
    # has already built it synchronously, so the countdown starts immediately.
    def _lod_after_load(_n=0):
        QTimer.singleShot(max(0, int(round(warmup * 1000))), _lod_start)

    if scene:
        import os
        def _boot_fallback():
            if not win.viewport.topics:
                win.viewport.load_boot_scene()
        # CI modes (screenshot/perf/assets, MINDMAP_* env hooks) expect the
        # scene fully applied the moment gui() continues, and grab frames that
        # must not carry the overlay — those load synchronously.
        staged = not (screenshot or perf or assets
                      or any(k.startswith("MINDMAP_") for k in os.environ))
        win.open_scene(scene, staged=staged, on_error=_boot_fallback,
                       on_done=_lod_after_load if lod_track else None)
    elif lod_track is not None:
        _lod_after_load()

    if assets:
        from mindmap.assets.manifest import default_layout, normalize, scan
        found = normalize(default_layout(scan(assets)))
        # additive on top of any scene-provided assets (CLI = explicit intent)
        base = list(win.viewport.asset_manifest)
        win.viewport.set_assets(base + found)
        print(f"[assets] +{len(found)} nodes queued from {assets} "
              f"(scene had {len(base)})")
    if perf:
        win.viewport.perf_frames = int(perf)

        def report(stats):
            print("[perf] " + " ".join(f"{k}={v}" for k, v in stats.items()))
            app.exit(0)
        win.viewport.on_perf = report
        QTimer.singleShot(120000, lambda: (print("[perf] TIMEOUT"), app.exit(5)))

    import os
    boot_gizmo = os.environ.get("MINDMAP_GIZMO")
    if boot_gizmo in ("translate", "rotate", "scale"):
        win.viewport.gizmo_set_mode(boot_gizmo)
    sao_env = os.environ.get("MINDMAP_SAO")
    if sao_env is not None:
        win.viewport.set_sao(sao_env != "0")
    # View ▸ Splat detail at boot (CI + headless perf): "full"/"balanced"/"fast"/
    # "adaptive60"/"adaptive120". The adaptive modes engage the budget governor
    # on LOD bundle scenes (holds the survivor target -> frame rate).
    detail_env = os.environ.get("MINDMAP_SPLAT_DETAIL")
    print(f"Detail mode: {detail_env}")
    if detail_env:
        win.viewport.set_splat_detail(detail_env)
    # P6 experimental stochastic renderer (opt-in): config splat.stochastic or
    # MINDMAP_SPLAT_STOCH=1. Default OFF — the sorted path is the reference.
    from mindmap.config import splat_stochastic
    win.viewport.splat_stochastic = (splat_stochastic()
                                     or os.environ.get("MINDMAP_SPLAT_STOCH") == "1")
    glitch_uid = os.environ.get("MINDMAP_GLITCH")
    if glitch_uid:
        win.viewport.selected_uid = glitch_uid
        win.viewport.apply_glitch(glitch_uid)
    lights_off = os.environ.get("MINDMAP_LIGHTOFF")
    if lights_off:
        vp = win.viewport
        if lights_off.strip() == "all":
            targets = vp.topics
        else:
            wanted = {u.strip() for u in lights_off.split(",")}
            targets = [t for t in vp.topics if t["uid"] in wanted]
        for t in targets:
            t["light_off"] = True
    addglb = os.environ.get("MINDMAP_ADDGLB")      # ';'-separated paths (CI for the ADD 3D button; accepts .glb/.ply/.splat)
    if addglb:
        win.viewport.add_asset_paths([f for f in addglb.split(";") if f.strip()])
    label = os.environ.get("MINDMAP_ASSET_LABEL")   # Phase 13 CI: attach text + light
    if label:                                       #   to the most recently added asset
        vp = win.viewport
        if vp.asset_nodes:
            vp.annotate_asset(vp.asset_nodes[-1], message=label, has_light=True)
    sel_asset = os.environ.get("MINDMAP_SELECTASSET")
    if sel_asset:                                   # deterministic asset selection for CI
        from PySide6.QtCore import QTimer as _QTT
        def _do_select():
            vp = win.viewport
            vp._asset_pump(budget=200)
            vp._splat_pump(budget=64 << 20)
            i = int(sel_asset)
            if i < len(vp.asset_nodes) and vp.asset_nodes[i]["state"] == "ready":
                node = vp.asset_nodes[i]
                vp._select_at(("asset", node))
                vp.gizmo_set_mode("translate")
        _QTT.singleShot(1200, _do_select)

    if screenshot:
        Path(screenshot).parent.mkdir(parents=True, exist_ok=True)

        def snap():
            # capture once the async loaders are drained (GLB + splat pumps);
            # Qt throttles repaints for unfocused windows, so a fixed timer
            # can fire mid-decode and miss a just-dropped large asset.
            def done(path, ok):
                if ok:
                    print(f"[screenshot] {path}")
                    app.exit(0)
                else:
                    print(f"[screenshot] FAILED to write {path}")
                    app.exit(2)

            def attempt():
                rep = win.viewport.asset_report()
                uploaded = win.viewport.splat_uploads_done()
                if (rep["pending"] == 0 and uploaded) or attempt.left <= 0:
                    if rep["pending"]:
                        print(f"[screenshot] capturing with {rep['pending']} "
                              f"asset loads still pending")
                    win.viewport.grab_next(screenshot, done)
                attempt.left -= 1
                QTimer.singleShot(250, attempt)
            attempt.left = 100          # up to ~25 s for huge captures
            attempt()
        QTimer.singleShot(1800, snap)
        QTimer.singleShot(45000, lambda: (print("[screenshot] TIMEOUT - no frame painted"), app.exit(4)))

    export_env = os.environ.get("MINDMAP_EXPORT")
    if export_env:
        # CI parity with --export-html, but packing the LIVE viewport (any env
        # boot edits already applied); exits once the file is on disk.
        from mindmap.htmlexport import stats_report

        def _export_quit():
            rep = win.act_export_html(export_env)
            if rep:
                print(f"[export-html] {export_env}: {stats_report(rep)}")
                app.exit(0)
            else:
                print("[export-html] FAILED (see status bar)")
                app.exit(3)
        QTimer.singleShot(2500, _export_quit)

    return app.exec()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mindmapapp")
    ap.add_argument("scene", nargs="?", help="scene.json to open at launch")
    ap.add_argument("--check", action="store_true", help="headless self-test")
    ap.add_argument("--screenshot", metavar="PNG", help="capture viewport and exit (CI smoke)")
    ap.add_argument("--assets", metavar="DIR",
                    help="queue every *.glb/*.ply/*.splat in DIR (grid layout)")
    ap.add_argument("--perf", type=int, default=0, metavar="N",
                    help="render N frames with queued assets, print perf stats, exit")
    ap.add_argument("--export-html", metavar="OUT",
                    help="headless: pack the scene (+ sub-scenes, GLB geometry, "
                         "textures) into a self-sustaining HTML viewer, then exit")
    ap.add_argument("--split", action="store_true",
                    help="with --export-html: write the data as a <name>.bin "
                         "sidecar next to a small html (keep them together)")
    ap.add_argument("--lod", type=int, default=None, metavar="N",
                    help="SOG LOD level. With --export-html: the bundle level "
                         "to bake (0 = finest … default = each bundle's "
                         "coarsest). Alone with a GUI scene load: pins View ▸ "
                         "Max Splat LOD to N (0..6, 0 = finest … 6 = coarsest "
                         "only) before any bundle decodes.")
    ap.add_argument("--play-lod", metavar="REC", default=None,
                    help="GUI: replay an LOD capture (lodRecordings/"
                         "lodcap_*.json file, or a folder to take its newest) "
                         "once the scene has loaded — camera walks the "
                         "recorded path, the OSD panel shows the recorded "
                         "telemetry (same as the '.' key)")
    ap.add_argument("--warmup", type=float, default=0.0, metavar="SEC",
                    help="with --play-lod: seconds to let the loaded scene "
                         "settle (LOD ramp, caches) before playback starts "
                         "(0 = play as soon as the scene lands)")
    ap.add_argument("--game", action="store_true",
                    help="GAME MODE viewer boot: header banner hidden, the "
                         "menu bar keeps only File Load Scene/Exit, all scene "
                         "edits locked (selection + navigation stay live). "
                         "A shipped exe can also turn this on at build time "
                         "via DEPLOY_GAME_MODE in mindmap/deploy.py")
    args = ap.parse_args(argv)

    if args.lod is not None:
        if args.export_html:
            if args.lod < 0:
                ap.error("--lod must be 0 or greater (0 = finest level)")
        elif not 0 <= args.lod <= 6:
            ap.error("--lod must be 0..6 (0 = finest, 6 = coarsest only)")
    if args.warmup and not args.play_lod:
        ap.error("--warmup needs --play-lod (it delays that playback)")
    if args.warmup < 0:
        ap.error("--warmup must be 0 seconds or more")
    if args.play_lod and (args.check or args.export_html):
        ap.error("--play-lod needs the GUI boot (not --check/--export-html)")
    if args.check:
        return check()
    if args.export_html:
        return export_cli(args.scene, args.export_html, args.split,
                          args.assets, args.lod)
    return gui(args.scene, args.screenshot, args.assets, args.perf, args.lod,
               args.play_lod, args.warmup, args.game)


if __name__ == "__main__":
    sys.exit(main())

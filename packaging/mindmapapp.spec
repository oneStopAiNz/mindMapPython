# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec: MindMapApp one-file binary (win64 / linux-x86_64 / macos-arm64).

Build via the per-OS scripts (PyInstaller cannot cross-compile — each target
builds on its own OS):
    Windows : scripts/build_exe.ps1   -> dist\\MindMapApp.exe
    Linux   : scripts/build_linux.sh  -> dist/MindMapApp
    macOS   : scripts/build_mac.sh    -> dist/MindMapApp.app  (ad-hoc signed)
Design notes:
  * onefile self-extracts per launch (%TEMP% on win, $TMPDIR//tmp on unix);
    first run is slower.
  * Demo GLBs in <repo>/assets are deliberately NOT bundled: the build scripts
    copy them next to the exe/app (replaceable without rebuilding), and
    mindmap.images.images_dir() resolves to <launcher>/assets/images when
    frozen (for the .app bundle: beside the bundle itself).
  * The app imports QtCore/QtGui/QtWidgets/QtOpenGLWidgets (+ QtSvg for svg
    pixmaps, + QtMultimedia for the snapshot video replay and game audio —
    app/overlay_session.py, app/audio.py); everything else Qt is excluded to
    keep the binary small. Excluding QtMultimedia once froze the F8 replay
    path in the exe (2026-12-23: the lazy in-slot import raises
    ModuleNotFoundError, the overlay stays "loading" and its input guards
    swallow all viewport mouse input) - never add it back to excludes.
  * glcontext selects its backend with a runtime importlib.import_module — it
    must be collected explicitly or moderngl dies with "no backend". The same
    collect_submodules covers win (wgl), linux (egl/glx) and mac (cgl).
"""

import sys
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

IS_WIN = sys.platform == "win32"
IS_MAC = sys.platform == "darwin"

REPO = Path(SPECPATH).parent          # spec lives in packaging/
SRC = REPO / "src"

datas = [
    (str(SRC / "mindmap" / "data"), "mindmap/data"),
    (str(SRC / "mindmap" / "htmlexport" / "static"), "mindmap/htmlexport/static"),
]

hiddenimports = []
hiddenimports += collect_submodules("glcontext")    # dynamic wgl/egl/glx/cgl backends
hiddenimports += collect_submodules("trimesh")      # lazy exchange/export plugins
hiddenimports += collect_submodules("networkx")     # relayout spring_layout imports lazily

excludes = [
    # Qt modules the app never touches (installed in the venv, huge otherwise)
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngine",
    "PySide6.QtWebEngineQuick", "PySide6.QtWebChannel", "PySide6.QtWebSockets",
    "PySide6.QtPdf", "PySide6.QtPdfWidgets",
    "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuick3D", "PySide6.QtQuickWidgets",
    # QtNetwork + QtMultimediaWidgets stay IN: PySide6.QtMultimedia imports
    # both top-level (warn-log proven, 2026-12-23), and Qt6Multimedia.dll
    # links Qt6Network.dll. Excluding them makes the frozen multimedia import
    # die and once froze the F8 replay (see the module docstring).
    "PySide6.QtNetworkAuth",
    "PySide6.QtBluetooth", "PySide6.QtSerialPort", "PySide6.QtSerialBus",
    "PySide6.QtPositioning", "PySide6.QtLocation", "PySide6.QtNfc",
    "PySide6.QtSensors", "PySide6.QtSql", "PySide6.QtTest",
    "PySide6.QtDesigner", "PySide6.QtUiTools", "PySide6.QtHelp",
    "PySide6.Qt3DCore", "PySide6.QtCharts", "PySide6.QtDataVis", "PySide6.QtGraphs",
    "PySide6.QtRemoteObjects", "PySide6.QtTextToSpeech",
    # dev-only
    "pytest",
]

a = Analysis(
    [str(REPO / "packaging" / "launcher.py")],
    pathex=[str(SRC)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe_args = dict(
    name="MindMapApp",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,                     # windowed app; CLI modes print to a dead pipe
    disable_windowed_traceback=False,  # keep tracebacks in a dialog if main() raises
)
if IS_WIN:
    exe_args["icon"] = str(REPO / "packaging" / "MindMapApp.ico")
    exe_args["version"] = str(REPO / "packaging" / "version.txt")
elif IS_MAC:
    exe_args["icon"] = str(REPO / "packaging" / "MindMapApp.png")  # -> .icns
# Linux: no icon support in PyInstaller (would only warn)

exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], **exe_args)

if IS_MAC:
    # Proper .app so LaunchServices/GPU bring-up behave; the raw unix exe
    # inside it also runs from a terminal (CLI modes, CI screenshots).
    app = BUNDLE(
        exe,
        name="MindMapApp.app",
        icon=str(REPO / "packaging" / "MindMapApp.png"),
        bundle_identifier="nz.onestopai.mindmapapp",
        info_plist={
            "CFBundleShortVersionString": "0.1.0",
            "CFBundleVersion": "0.1.0",
            "NSHighResolutionCapable": True,
            # Apple Silicon still serves legacy GL through the Metal layer;
            # no GL "deprecated" warning popup wanted:
            "NSSupportsAutomaticGraphicsSwitching": True,
        },
    )

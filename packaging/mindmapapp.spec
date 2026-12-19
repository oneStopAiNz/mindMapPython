# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec: MindMapApp.exe (onefile, windowed, win64).

Build via scripts/build_exe.ps1 (runs: pyinstaller --noconfirm packaging/mindmapapp.spec).
Design notes:
  * onefile self-extracts to %TEMP% per launch; first run is slower.
  * Demo GLBs in <repo>/assets are deliberately NOT bundled: the build script
    copies them next to the exe (replaceable without rebuilding), and
    mindmap.images.images_dir() resolves to <exe>/assets/images when frozen.
  * The app only imports QtCore/QtGui/QtWidgets/QtOpenGLWidgets (+ QtSvg for
    svg pixmaps); everything else Qt is excluded to keep the exe small.
  * glcontext selects its backend with a runtime importlib.import_module — it
    must be collected explicitly or moderngl dies with "no backend".
"""

from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules

REPO = Path(SPECPATH).parent          # spec lives in packaging/
SRC = REPO / "src"

datas = [
    (str(SRC / "mindmap" / "data"), "mindmap/data"),
    (str(SRC / "mindmap" / "htmlexport" / "static"), "mindmap/htmlexport/static"),
]

hiddenimports = []
hiddenimports += collect_submodules("glcontext")    # dynamic wgl/opengl backends
hiddenimports += collect_submodules("trimesh")      # lazy exchange/export plugins
hiddenimports += collect_submodules("networkx")     # relayout spring_layout imports lazily

excludes = [
    # Qt modules the app never touches (installed in the venv, huge otherwise)
    "PySide6.QtWebEngineCore", "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngine",
    "PySide6.QtWebEngineQuick", "PySide6.QtWebChannel", "PySide6.QtWebSockets",
    "PySide6.QtPdf", "PySide6.QtPdfWidgets",
    "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtQuick3D", "PySide6.QtQuickWidgets",
    "PySide6.QtNetwork", "PySide6.QtNetworkAuth",
    "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets", "PySide6.QtSpatialAudio",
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

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="MindMapApp",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,                     # windowed app; CLI modes print to a dead pipe
    disable_windowed_traceback=False,  # keep tracebacks in a dialog if main() raises
    icon=str(REPO / "packaging" / "MindMapApp.ico"),
    version=str(REPO / "packaging" / "version.txt"),
)

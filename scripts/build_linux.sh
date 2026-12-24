#!/usr/bin/env bash
# Build MindMapApp (Linux onefile) + portable zip — the Linux twin of
# scripts/build_exe.ps1. Run on Linux only: PyInstaller cannot cross-compile.
#   ./scripts/build_linux.sh              -> dist/MindMapApp-<ver>-linux-<arch>.zip
#   SKIP_ASSETS=1 ./scripts/build_linux.sh -> zip without the demo GLBs
# Always excluded from the zip: assets/splats (multi-GB capture corpus, the
# only copy lives in the repo) and assets/tmp (scratch). Never duplicated.
# Requires PyInstaller in the venv (pip install pyinstaller).
set -euo pipefail
Repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$Repo"
PY="${PYTHON:-$Repo/.venv/bin/python}"
[[ -x "$PY" ]] || PY="$(command -v python3)"

version="$(sed -n 's/^version *= *"\([^"]*\)"/\1/p' pyproject.toml | head -1)"
target="linux-$(uname -m)"
echo "[build] MindMapApp v$version ($target)"

# Regenerate the icon from source so it never goes stale.
"$PY" scripts/make_icon.py

echo "[build] pyinstaller (this takes a few minutes) ..."
"$PY" -m PyInstaller --noconfirm --distpath dist --workpath build packaging/mindmapapp.spec

bin="dist/MindMapApp"
[[ -x "$bin" ]] || { echo "expected $bin missing"; exit 1; }

# Staging folder: binary + external demo assets (replaceable without a rebuild).
stage="dist/MindMapApp-$version-$target"
rm -rf "$stage"
mkdir -p "$stage/assets"
cp "$bin" "$stage/MindMapApp"
chmod +x "$stage/MindMapApp"
# splat/LOD config beside the binary (frozen mindmap.config reads
# <launcher>/config/mindmap.json; without it lod_bundles stays off).
[[ -d config ]] && cp -r config "$stage/config"
if [[ "${SKIP_ASSETS:-0}" != "1" ]]; then
    # Ship the demo GLBs + image library only; splats/ and tmp/ are working
    # data and must never leak into the staging folder or the zip.
    echo "[build] copying assets/ (GLBs + image library; splats/tmp excluded) ..."
    (cd assets && for f in *; do
        [[ "$f" == "splats" || "$f" == "tmp" ]] && continue
        cp -r "$f" "$Repo/$stage/assets/"
    done)
    if [[ -e "$stage/assets/splats" ]]; then
        rm -rf "$stage/assets/splats"
        echo "staging leaked assets/splats - aborted (only the repo copy may exist)"
        exit 1
    fi
fi

cat > "$stage/README-DISTRIBUTION.txt" <<EOF
MindMapApp v$version (Linux $target)
- Start with: ./MindMapApp  (a scene.json path may be passed as the first
  argument). Other modes: --check, --screenshot out.png, --export-html out.html.
- CI smoke without a desktop: xvfb-run -a ./MindMapApp --screenshot shot.png
- First launch unpacks to a temp folder (\$TMPDIR, else /tmp) and takes a few
  seconds.
- Built on $(lsb_release -sr 2>/dev/null || echo 'linux'); needs glibc >= that
  and OpenGL 3.3 Core. Works on llvmpipe (software GL) but a real GPU driver
  is recommended for splat scenes.
- Minimal Qt/xcb packages on Debian/Ubuntu: libxkbcommon0 libxkbcommon-x11-0
  libgl1 libegl1 libxcb-cursor0 libxcb-xinerama0 libxcb-xkb1. Under Wayland
  force X11 with QT_QPA_PLATFORM=xcb if the window misbehaves.
- Snapshot video replay (F8) and game audio (ambient/SFX) additionally need
  QtMultimedia's own libraries: libva2 libva-drm2 libpulse0. Without them the
  app still runs (F8 reports "snapshot video unavailable: ..." and stays on the
  camera walk; --check prints the missing library), but replays are dead.
- assets/ holds the demo GLBs (drag them into the window) and the image
  attachment library (assets/images). This folder is plain data: edit freely.
- config/mindmap.json sets splat behaviour (lod_bundles, sh_degree, budgets);
  a frozen binary reads only this beside-the-binary copy. Edit and restart.
EOF

zipname="dist/MindMapApp-$version-$target.zip"
rm -f "$zipname"
command -v zip >/dev/null || { echo "the 'zip' package is required to build the archive"; exit 1; }
(cd "$stage" && zip -qr "$Repo/$zipname" .)

mb() { du -m "$1" | cut -f1; }
echo "[build] binary: $(mb "$stage/MindMapApp") MB | zip: $(mb "$zipname") MB -> $zipname"

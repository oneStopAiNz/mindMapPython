#!/usr/bin/env bash
# Build MindMapApp.app (macOS one-file bundle) + portable zip — the macOS
# twin of scripts/build_exe.ps1. Run on macOS only: PyInstaller cannot
# cross-compile. Apple Silicon (arm64) target; builds on whatever macOS the
# runner/VM provides.
#   ./scripts/build_mac.sh              -> dist/MindMapApp-<ver>-macos-<arch>.zip
#   SKIP_ASSETS=1 ./scripts/build_mac.sh -> zip without the demo GLBs
# Always excluded from the zip: assets/splats and assets/tmp (working data).
# Requires PyInstaller in the venv (pip install pyinstaller).
set -euo pipefail
Repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$Repo"
PY="${PYTHON:-$Repo/.venv/bin/python}"
[[ -x "$PY" ]] || PY="$(command -v python3)"

version="$(sed -n 's/^version *= *"\([^"]*\)"/\1/p' pyproject.toml | head -1)"
target="macos-$(uname -m)"
echo "[build] MindMapApp v$version ($target)"

# Regenerate the icon from source (PyInstaller turns the png into the .icns).
"$PY" scripts/make_icon.py

echo "[build] pyinstaller (this takes a few minutes) ..."
"$PY" -m PyInstaller --noconfirm --distpath dist --workpath build packaging/mindmapapp.spec

app="dist/MindMapApp.app"
bin="$app/Contents/MacOS/MindMapApp"
[[ -x "$bin" ]] || { echo "expected $bin missing"; exit 1; }

# Ad-hoc signature: makes the bundle launchable on the build machine without
# a developer identity (foreign machines still need right-click -> Open).
codesign --force --deep --sign - "$app"

# Staging folder: bundle + external demo assets (replaceable without a
# rebuild; mindmap.images.images_dir() looks beside the .app when frozen).
stage="dist/MindMapApp-$version-$target"
rm -rf "$stage"
mkdir -p "$stage/assets"
cp -R "$app" "$stage/MindMapApp.app"
# splat/LOD config beside the bundle (frozen mindmap.config reads
# <dir-of-.app>/config/mindmap.json).
[[ -d config ]] && cp -r config "$stage/config"
if [[ "${SKIP_ASSETS:-0}" != "1" ]]; then
    echo "[build] copying assets/ (GLBs + image library; splats/tmp excluded) ..."
    (cd assets && for f in *; do
        [[ "$f" == "splats" || "$f" == "tmp" ]] && continue
        cp -R "$f" "$Repo/$stage/assets/"
    done)
    if [[ -e "$stage/assets/splats" ]]; then
        rm -rf "$stage/assets/splats"
        echo "staging leaked assets/splats - aborted (only the repo copy may exist)"
        exit 1
    fi
fi

cat > "$stage/README-DISTRIBUTION.txt" <<EOF
MindMapApp v$version ($target)
- Double-click MindMapApp.app, or start the binary directly:
  ./MindMapApp.app/Contents/MacOS/MindMapApp  (a scene.json path may be passed
  as the first argument). Other modes: --check, --screenshot out.png,
  --export-html out.html.
- First launch unpacks to a temp folder and takes a few seconds.
- Built ad-hoc signed (no Apple Developer ID): on another Mac, right-click ->
  Open the first time, or clear quarantine with
  xattr -dr com.apple.quarantine MindMapApp.app
- Requires Apple Silicon and legacy OpenGL 3.3 (served by the built-in Metal
  GL layer — no extra driver needed).
- assets/ holds the demo GLBs (drag them into the window) and the image
  attachment library (assets/images). This folder is plain data: edit freely.
- config/mindmap.json sets splat behaviour (lod_bundles, sh_degree, budgets);
  the frozen app reads only this copy beside MindMapApp.app. Edit and restart.
EOF

zipname="dist/MindMapApp-$version-$target.zip"
rm -f "$zipname"
(cd "$stage" && zip -qr --symlinks "$Repo/$zipname" .)

mb() { du -m "$1" | cut -f1; }
echo "[build] app: $(mb "$stage/MindMapApp.app") MB | zip: $(mb "$zipname") MB -> $zipname"

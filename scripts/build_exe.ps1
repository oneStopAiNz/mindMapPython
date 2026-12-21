# Build MindMapApp.exe (onefile) + portable zip.
#   .\scripts\build_exe.ps1                 -> dist\MindMapApp-<ver>-win64.zip
#   .\scripts\build_exe.ps1 -SkipAssets     -> zip without the 292 MB demo GLBs
# Always excluded from the zip: assets\splats (multi-GB capture corpus, the
# only copy lives in the repo) and assets\tmp (scratch). Never duplicated.
# Requires PyInstaller in the venv (pip install pyinstaller).
param(
    [switch]$SkipAssets
)
$ErrorActionPreference = "Stop"
$Repo = Split-Path -Parent $PSScriptRoot
Set-Location $Repo

$version = (Select-String -Path pyproject.toml -Pattern '^version\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
Write-Host "[build] MindMapApp v$version"

# Regenerate the icon from source so it never goes stale.
.\.venv\Scripts\python.exe scripts\make_icon.py

Write-Host "[build] pyinstaller (this takes a few minutes) ..."
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --distpath dist --workpath build packaging\mindmapapp.spec
if ($LASTEXITCODE -ne 0) { throw "pyinstaller failed" }

$exe = "dist\MindMapApp.exe"
if (-not (Test-Path $exe)) { throw "expected $exe missing" }

# Staging folder: exe + external demo assets (replaceable without a rebuild).
$stage = "dist\MindMapApp-$version-win64"
Remove-Item -Recurse -Force $stage -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path "$stage\assets" | Out-Null
Copy-Item $exe "$stage\MindMapApp.exe" -Force
# splat/LOD config beside the exe: frozen mindmap.config looks for
# <exe>\config\mindmap.json (defaults would otherwise disable lod_bundles).
if (Test-Path config) { Copy-Item config "$stage\config" -Recurse -Force }
if (-not $SkipAssets) {
    # Ship the demo GLBs + image library only; splats/ and tmp/ are working
    # data and must never be duplicated into the staging folder or the zip.
    Write-Host "[build] copying assets/ (GLBs + image library; splats/tmp excluded) ..."
    $exclude = @('splats', 'tmp')
    Get-ChildItem assets -Force | Where-Object { $_.Name -notin $exclude } | ForEach-Object {
        Copy-Item $_.FullName "$stage\assets\$($_.Name)" -Recurse -Force
    }
    if (Test-Path "$stage\assets\splats") {
        Remove-Item "$stage\assets\splats" -Recurse -Force
        throw "staging leaked assets\splats - aborted (only the repo copy may exist)"
    }
}
Set-Content "$stage\README-DISTRIBUTION.txt" @"
MindMapApp v$version
- Double-click MindMapApp.exe to start; a scene.json path may be passed as
  the first argument. Other modes: --check, --screenshot out.png, --export-html out.html.
- First launch unpacks to %TEMP% and takes a few seconds; allow it through
  your antivirus / SmartScreen ("More info -> Run anyway") on other machines.
- Requires a GPU driver with OpenGL 3.3 Core (any standard Win10/11 desktop).
- assets\ holds the demo GLBs (drag them into the window) and the image
  attachment library (assets\images). This folder is plain data: edit freely.
- config\mindmap.json sets splat behaviour (lod_bundles, sh_degree, budgets).
  A packaged exe reads ONLY this beside-the-exe copy - edit and restart;
  without it, LOD splat bundles stay off.
"@

$zip = "dist\MindMapApp-$version-win64.zip"
Remove-Item $zip -Force -ErrorAction SilentlyContinue
# -Force: Compress-Archive UPDATES an existing zip otherwise, so a stale full
# zip from a previous run would leak its assets/ entries into a -SkipAssets build.
Compress-Archive -Path "$stage\*" -DestinationPath $zip -Force

$mb = { param($p) [math]::Round((Get-Item $p).Length / 1MB, 1) }
Write-Host ("[build] exe: {0} MB | zip: {1} MB -> {2}" -f (& $mb $exe), (& $mb $zip), $zip)

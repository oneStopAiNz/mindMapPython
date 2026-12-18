# Refresh the one-file MindMap executable bundled with this skill.
# Copies the newest available MindMapApp.exe (dist build > repo root >
# $env:MINDMAP_EXE) into <skill>/bin/. The exe is git-ignored (*.exe in
# .gitignore), so run this once after cloning or after each new build
# (.\scripts\build_exe.ps1).
$ErrorActionPreference = 'Stop'
$skillBin = $PSScriptRoot | Split-Path -Parent | Join-Path -ChildPath 'bin'
$root     = $PSScriptRoot | Split-Path -Parent | Split-Path -Parent | Split-Path -Parent | Split-Path -Parent

$cands = @()
if ($env:MINDMAP_EXE -and (Test-Path $env:MINDMAP_EXE)) { $cands += (Get-Item $env:MINDMAP_EXE) }
if (Test-Path "$root\MindMapApp.exe")                   { $cands += (Get-Item "$root\MindMapApp.exe") }
$cands += Get-ChildItem "$root\dist\*\MindMapApp.exe" -ErrorAction SilentlyContinue

if (-not $cands) {
    Write-Error "No MindMapApp.exe found. Build one first: .\scripts\build_exe.ps1"
}
$src = $cands | Sort-Object LastWriteTime -Descending | Select-Object -First 1
New-Item -ItemType Directory -Force -Path $skillBin | Out-Null
$dst = Join-Path $skillBin 'MindMapApp.exe'
if ((Test-Path $dst) -and (Get-FileHash $dst).Hash -eq (Get-FileHash $src).Hash) {
    Write-Output "bin/MindMapApp.exe already current ($($src.FullName))"
} else {
    Copy-Item $src.FullName $dst -Force
    Write-Output "Copied $($src.FullName) -> $dst  ($([math]::Round($src.Length/1MB)) MB)"
}

# On-demand remote-desktop verification of the Linux build on RunPod.
#
# Flashes a cheap GPU pod, installs Xvfb + x11vnc + noVNC, downloads the
# MindMapApp Linux zip from GitHub (latest release asset by default, or
# -AppUrl), boots the app under a real NVIDIA GL context, and prints a
# browser URL for the live desktop. Billed per second while running; nothing
# persists after `stop` (no volume).
#
# Requires: $env:RUNPOD_API_KEY (console.runpod.io -> Account -> API Keys,
# plus a few $ of credit).
#
#   .\scripts\verify_runpod.ps1 start                    # build+boot, print URLs
#   .\scripts\verify_runpod.ps1 status -PodId <id>       # pod state
#   .\scripts\verify_runpod.ps1 stop    -PodId <id>     # terminate the pod
param(
    [ValidateSet('start', 'status', 'stop')]
    [string]$Action = 'start',
    [string]$PodId = '',
    [string]$GpuTypeId = 'NVIDIA RTX A5000',
    [string]$AppName = 'mindmapapp-verify',
    [string]$AppUrl = ''          # zip URL; default = latest release linux asset
)
$ErrorActionPreference = 'Stop'
$Key = $env:RUNPOD_API_KEY
if (-not $Key) {
    throw "Set RUNPOD_API_KEY first (RunPod console -> Account -> API Keys)."
}
$Api = 'https://rest.runpod.io/v1'

function Invoke-RP {
    param([string]$Method, [string]$Path, $Body = $null)
    $hdr = @{ Authorization = "Bearer $Key" }
    if ($null -ne $Body) {
        return Invoke-RestMethod -Method $Method -Uri "$Api$Path" -Headers $hdr `
            -ContentType 'application/json' `
            -Body ($Body | ConvertTo-Json -Depth 6)
    }
    return Invoke-RestMethod -Method $Method -Uri "$Api$Path" -Headers $hdr
}

# ---------------------------------------------------------------- pod script
function Get-Bootstrap {
    param([string]$Url, [string]$Pass)
    # Runs as the container's PID-1 shell: install, fetch, prove, serve.
    return @"
set -ux
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq --no-install-recommends xvfb x11vnc novnc websockify unzip curl libxkbcommon0 libxkbcommon-x11-0 libxcb-cursor0 libxcb-xinerama0 libxcb-xkb1 >/tmp/apt.log 2>&1
mkdir -p /app /opt/evidence
cd /app
curl -fsSL '$Url' -o app.zip && unzip -q app.zip || echo "BOOTSTRAP: download/unzip FAILED" >&2
BIN="`$(find /app -maxdepth 2 -type f -name MindMapApp | head -1)"
echo "BOOTSTRAP: binary = `$BIN"
nvidia-smi | head -15 > /opt/evidence/gpu.txt
export DISPLAY=:99
Xvfb :99 -screen 0 1600x900x24 -ac +extension GLX +render -noreset >/tmp/xvfb.log 2>&1 &
sleep 3
if [ -n "`$BIN" ]; then
  QT_QPA_PLATFORM=xcb DISPLAY=:99 "`$BIN" --check > /opt/evidence/check.log 2>&1
  QT_QPA_PLATFORM=xcb DISPLAY=:99 "`$BIN" --screenshot /opt/evidence/boot.png > /opt/evidence/shot.log 2>&1
  # keep the window alive for the live desktop
  nohup env QT_QPA_PLATFORM=xcb DISPLAY=:99 "`$BIN" > /opt/evidence/app.log 2>&1 &
fi
(cd /opt/evidence && nohup python3 -m http.server 8081 --bind 0.0.0.0 >/tmp/http.log 2>&1 &)
x11vnc -display :99 -forever -shared -passwd '$Pass' -rfbport 5900 >/tmp/x11vnc.log 2>&1 &
websockify -D --web=/usr/share/novnc/ 0.0.0.0:6080 localhost:5900
sleep infinity
"@
}

function Get-LatestLinuxAsset {
    $rel = Invoke-RestMethod 'https://api.github.com/repos/oneStopAiNz/mindMapPython/releases/latest' `
        -Headers @{ 'User-Agent' = 'mindmapapp-verify' }
    $asset = $rel.assets | Where-Object { $_.name -match 'MindMapApp-.*-linux-.*\.zip$' } | Select-Object -First 1
    if (-not $asset) { throw "No linux zip on release '$($rel.tag_name)'; pass -AppUrl explicitly or run the workflow with ship_assets." }
    return $asset.browser_download_url
}

# ------------------------------------------------------------------- actions
switch ($Action) {
    'start' {
        if (-not $AppUrl) { $AppUrl = Get-LatestLinuxAsset }
        $pass = -join ((48..57) + (97..122) | Get-Random -Count 12 | ForEach-Object { [char]$_ })
        Write-Host "[runpod] flashing pod '$AppName' on $GpuTypeId (SECURE) ..."
        Write-Host "[runpod] app source: $AppUrl"
        $pod = Invoke-RP POST '/pods' @{
            name              = $AppName
            cloudType         = 'SECURE'
            computeType       = 'GPU'
            imageName         = 'runpod/pytorch:2.2.0-py3.10-cuda12.1.1-devel-ubuntu22.04'
            gpuTypeIds        = @($GpuTypeId)
            gpuCount          = 1
            containerDiskInGb = 30
            volumeInGb        = 0
            ports             = @('6080/http', '8081/http')
            dockerEntrypoint  = @('/bin/bash')
            dockerStartCmd    = @(('-lc', (Get-Bootstrap $AppUrl $pass)))
        }
        $id = $pod.id
        Write-Host "[runpod] pod id: $id"
        $deadline = (Get-Date).AddMinutes(8)
        $status = ''
        while ((Get-Date) -lt $deadline) {
            Start-Sleep -Seconds 10
            $p = Invoke-RP GET "/pods/$id"
            $status = $p.status
            Write-Host "[runpod] status: $status"
            if ($status -in @('RUNNING', 'BUSY')) { break }
            if ($status -in @('ERROR', 'TERMINATED')) { throw "Pod failed to start (status $status)" }
        }
        if ($status -notin @('RUNNING', 'BUSY')) { throw "Timed out waiting for RUNNING (last: $status)" }
        Write-Host ''
        Write-Host "  Desktop (noVNC, ~2 min after start for apt+download):"
        Write-Host "    https://$id-6080.proxy.runpod.net/vnc.html"
        Write-Host "    password: $pass"
        Write-Host "  Boot proof (check log / screenshot from the run):"
        Write-Host "    https://$id-8081.proxy.runpod.net/boot.png"
        Write-Host "    https://$id-8081.proxy.runpod.net/check.log"
        Write-Host ''
        Write-Host "[runpod] NOTE: the proxy URLs are public (obscure, not access-"
        Write-Host "       controlled); VNC has a password. Idle >100 s drops the"
        Write-Host "       proxy connection - just reconnect."
        Write-Host "[runpod] done with it? ->  .\scripts\verify_runpod.ps1 stop -PodId $id"
    }
    'status' {
        if (-not $PodId) { throw "Pass -PodId" }
        $p = Invoke-RP GET "/pods/$PodId"
        $up = if ($p.uptimeInSeconds) { [math]::Round($p.uptimeInSeconds / 60) } else { 0 }
        Write-Host ("{0}" -f $p.id)
        Write-Host ("  status : {0}" -f $p.status)
        Write-Host ("  gpu    : {0}" -f $p.gpuTypeInfo.type)
        Write-Host ("  uptime : {0} min" -f $up)
        Write-Host ("  cost   : {0}/hr (compute)" -f $p.hourlyPrice)
        Write-Host ("  desktop: https://{0}-6080.proxy.runpod.net/vnc.html" -f $p.id)
    }
    'stop' {
        if (-not $PodId) { throw "Pass -PodId" }
        Invoke-RP DELETE "/pods/$PodId" | Out-Null
        Write-Host "[runpod] pod $PodId terminated (GPU billing stops immediately)."
    }
}

"""Open the source video at a timestamp using a local player (Qt-free).

Double-clicking a stamped topic (§6.14) seeks a desktop player there. We prefer
a CLI-seekable player so the jump is exact:

    mpv   ->  mpv --start=<sec> FILE
    vlc   ->  vlc --start-time=<sec> FILE
    ffplay->  ffplay -ss <sec> -autoexit FILE

Discovery order: MINDMAP_PLAYER (path or command) → PATH → common Windows
install dirs. When no seekable player is found we still open the file with the
OS default handler and report the timecode (mm:ss) so the user can seek by hand
— a best-effort jump, never a dead button.

`popen` / `startfile` are injectable so this is unit-testable without launching
anything.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

from mindmap.ai.timecode import format_tc

_CANDIDATES = ("mpv", "vlc", "ffplay")
_WIN_PATHS = (
    os.path.expandvars(r"%ProgramFiles%\VideoLAN\VLC\vlc.exe"),
    os.path.expandvars(r"%ProgramFiles(x86)%\VideoLAN\VLC\vlc.exe"),
    os.path.expandvars(r"%LOCALAPPDATA%\mpv\mpv.exe"),
    r"C:\mpv\mpv.exe",
)


def _kind(exe: str) -> str:
    return os.path.splitext(os.path.basename(str(exe)))[0].lower()


def find_player() -> str | None:
    env = os.environ.get("MINDMAP_PLAYER")
    if env:
        return env if os.path.isfile(env) else (shutil.which(env) or env)
    for name in _CANDIDATES:
        got = shutil.which(name)
        if got:
            return got
    for p in _WIN_PATHS:
        if os.path.isfile(p):
            return p
    return None


def build_cmd(exe, video: str, seconds: float) -> list:
    k = _kind(exe)
    sec = int(max(0, round(seconds)))
    if k == "mpv":
        return [exe, f"--start={sec}", str(video)]
    if k == "ffplay":
        return [exe, "-loglevel", "error", "-ss", str(sec), "-autoexit", str(video)]
    if k == "vlc":
        return [exe, f"--start-time={sec}", str(video)]
    return [exe, str(video)]                       # unknown player: just open


def launch(video, seconds, *, player=None, popen=None, startfile=None) -> dict:
    """Open `video` at `seconds`. Returns {opened, seeked, player, timecode,
    message}. Never raises: an unreachable video reports opened=False."""
    video = str(video)
    seconds = float(seconds or 0)
    tc = format_tc(seconds)
    if not os.path.isfile(video):
        return {"opened": False, "seeked": False, "player": None,
                "timecode": tc, "message": f"video not found: {video}"}
    player = player or find_player()
    spawn = popen or _default_popen
    if player:
        try:
            spawn(build_cmd(player, video, seconds))
            return {"opened": True, "seeked": True, "player": _kind(player),
                    "timecode": tc,
                    "message": f"{_kind(player)} -> {tc} ({os.path.basename(video)})"}
        except Exception as e:                      # noqa: BLE001
            pass                                    # fall through to plain open
    # no seekable player (or it failed): open with the OS default handler
    opener = startfile or (_os_startfile if sys.platform == "win32" else None)
    if opener is not None:
        try:
            opener(video)
            return {"opened": True, "seeked": False, "player": None, "timecode": tc,
                    "message": f"opened {os.path.basename(video)} — seek to {tc} "
                               "manually (no seekable player found)"}
        except Exception:                           # noqa: BLE001
            pass
    return {"opened": False, "seeked": False, "player": None, "timecode": tc,
            "message": f"open {video} at {tc} manually (no player available)"}


def _default_popen(cmd):
    flags = 0
    if sys.platform == "win32":
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | \
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    return subprocess.Popen(cmd, stdin=subprocess.DEVNULL,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, creationflags=flags)


def _os_startfile(path):
    os.startfile(path)                              # Windows default handler

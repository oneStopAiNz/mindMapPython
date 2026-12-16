"""User configuration file (``config/mindmap.json``).

Read once at startup; edit the file and restart the app to apply a change.
``MINDMAP_CONFIG`` may point at another JSON file. A missing file means
defaults; a present file with an invalid value raises ``ValueError`` so a typo
is never silently ignored.

Keys (all optional):
    splat.sh_degree   0..3  spherical-harmonic bands uploaded to the GPU for
                            Gaussian splats. 0 = DC colour only, 1 = 3 coeffs,
                            2 = 8 coeffs, 3 = 15 coeffs (full). Lower degrees
                            shrink the SH texture and skip the higher bands in
                            the shaders. Default 3 = unchanged behaviour.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "config" / "mindmap.json"
SH_DEGREES = (0, 1, 2, 3)
_DEFAULTS = {"splat": {"sh_degree": 3}}


def config_path() -> Path:
    env = os.environ.get("MINDMAP_CONFIG")
    return Path(env) if env else DEFAULT_PATH


def load_config(path: Path | None = None) -> dict:
    """Parsed config merged over the defaults (a missing file is not an error)."""
    p = Path(path) if path is not None else config_path()
    cfg = json.loads(json.dumps(_DEFAULTS))
    if not p.exists():
        return cfg
    try:
        user = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        raise ValueError(f"cannot read config {p}: {ex}") from ex
    if not isinstance(user, dict):
        raise ValueError(f"config {p}: top level must be a JSON object")
    for section, values in user.items():
        if section not in cfg or not isinstance(values, dict):
            continue
        cfg[section].update(values)
    return cfg


def splat_sh_degree(cfg: dict | None = None) -> int:
    """Validated ``splat.sh_degree`` (0..3, default 3)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["sh_degree"]
    if isinstance(value, bool) or value not in SH_DEGREES:
        raise ValueError(
            f"splat.sh_degree must be one of {list(SH_DEGREES)}, got {value!r}")
    return int(value)

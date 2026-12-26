"""User configuration file (``config/mindmap.json``).

Read once at startup; edit the file and restart the app to apply a change.
``MINDMAP_CONFIG`` may point at another JSON file. A missing file means
defaults; a present file with an invalid value raises ``ValueError`` so a typo
is never silently ignored.

Path resolution (2026-12-22): a **frozen** (PyInstaller) build reads
``config/mindmap.json`` beside the launcher (beside ``MindMapApp.app`` on
macOS), because its own ``__file__`` lives in the temp extraction dir — without
this the packaged exe silently ran on defaults and `splat.lod_bundles` (off by
default) made LOD splat scenes fail to load. Dev/source runs read the repo's
``config/mindmap.json``.

Keys (all optional):
    splat.sh_degree   0..3  spherical-harmonic bands uploaded to the GPU for
                            Gaussian splats. 0 = DC colour only, 1 = 3 coeffs,
                            2 = 8 coeffs, 3 = 15 coeffs (full). Lower degrees
                            shrink the SH texture and skip the higher bands in
                            the shaders. Default 3 = unchanged behaviour.
    splat.gpu_cache_gb  0.5..64  VRAM budget (GB) for resident Gaussian splat
                            records (LRU). Default 4. Sized for a 6 GB card.
    splat.lod_budget    "auto" or 100000..20000000  drawn splats of LOD bundles.
                            "auto" (default): detail follows screen size, video
                            memory and, while the camera moves, frame time
                            (app/splat_lod_control.py). A number is an extra
                            CEILING on top of that.
    splat.lod_bundles   true/false  load SOG LOD bundles (lod-meta.json). Off by
                            default; when off, a bundle import is quarantined
                            with the reason. Replaces the old MINDMAP_SPLAT_LOD
                            environment variable.
    splat.lod_cpu_cache_gb  0.25..32  CPU RAM budget (GB) for decoded LOD block
                            records; least-recently-wanted ones are dropped and
                            decoded again on demand. Default 2.
    splat.lod_density   0.05..16  target splats per projected screen pixel for
                            LOD bundles; the finest level at or below it is
                            drawn. Default 1.0.
    splat.lod_behind_penalty  1..10  distance multiplier applied to blocks whose
                            centre is behind the view cone, for LOD SELECTION
                            only (culling stays on the padded boxes). Coarsens
                            detail the viewer is not looking at, cutting the
                            drawn-splat count. 1 = off (old behaviour); 5 = the
                            supersplat-viewer default. Default 5.
    splat.osd_font_px       6..48  font pixel size of the LOD budget OSD text
                            panel (`\\ key, app/viewport_lod_osd.py). Baked at
                            devicePixelRatio scale, so 13 on a 2x display is a
                            26-device-px panel. Default 13.
    ui.theme          "dark" | "light"  application chrome theme (menu bar,
                            header, dialogs, popups, docks, gallery — every
                            surface in app/ui_surfaces.py). Default "dark".
                            Env ``MINDMAP_THEME`` overrides for one run.
    ui.accent         "#rrggbb"  accent colour: buttons, selection, focus
                            rings, nav pills, sliders. Default "#2f7bff".
                            Env ``MINDMAP_ACCENT`` overrides.
    ui.font_family    UI font name. Default "Segoe UI". Empty keeps the Qt
                            platform default. Env ``MINDMAP_FONT_FAMILY``.
    ui.font_px        9..48  base UI font size in device-independent pixels;
                            the whole stylesheet (labels, buttons, tree rows,
                            panel text) scales off it. Default 13.
                            Env ``MINDMAP_FONT_PX`` overrides.
                            Read at boot; Help ▸ Reload Theme applies an edit
                            without restarting.
    splat.atlas         "off" | "draw" | "check"  the global splat atlas
                            (plan redesignSplatRender.md P1/P1.5): bundle
                            records live in ONE shared texture set, are drawn
                            by one global dense survivor sort + one instanced
                            draw per model group with baked attributes, and
                            the per-record copies are not uploaded at all.
                            ``"check"`` keeps drawing per record while the
                            atlas mirrors and verifies uploads; ``"off"`` is
                            the classic path. Default ``"auto"``: ``draw``
                            when ``splat.lod_bundles`` is on, else ``off``.
                            Env ``MINDMAP_SPLAT_ATLAS`` overrides either way.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _default_path() -> Path:
    """config/mindmap.json beside the repo root (dev) or the launcher
    (frozen). A frozen ``__file__`` lives in the temp extraction dir, so the
    parents[2] hop there silently loses the user's splat/LOD config — the
    onefile exe shipped without ``lod_bundles`` until 2026-12-22."""
    if getattr(sys, "frozen", False):
        exe = Path(sys.executable).resolve()
        if exe.parent.parent.name == "Contents":      # macOS .app bundle:
            return exe.parents[3] / "config" / "mindmap.json"   # beside the app
        return exe.parent / "config" / "mindmap.json"
    return Path(__file__).resolve().parents[2] / "config" / "mindmap.json"


DEFAULT_PATH = _default_path()
SH_DEGREES = (0, 1, 2, 3)
GPU_CACHE_GB_RANGE = (0.5, 64.0)
LOD_BUDGET_RANGE = (100_000, 20_000_000)
LOD_DENSITY_RANGE = (0.05, 16.0)
LOD_BEHIND_PENALTY_RANGE = (1.0, 10.0)
LOD_CPU_CACHE_GB_RANGE = (0.25, 32.0)
OSD_FONT_PX_RANGE = (6, 48)
ATLAS_MODES = ("auto", "off", "draw", "check")
UI_THEMES = ("dark", "light")
UI_FONT_PX_RANGE = (9, 48)
_DEFAULTS = {"splat": {"sh_degree": 3, "gpu_cache_gb": 4, "lod_budget": "auto",
                       "lod_density": 1.0, "lod_bundles": False, "lod_cpu_cache_gb": 2,
                       "lod_behind_penalty": 5.0, "atlas": "auto",
                       "stochastic": False, "stochastic_samples": 64,
                       "osd_font_px": 13},
             "ui": {"theme": "dark", "accent": "#2f7bff",
                    "font_family": "Segoe UI", "font_px": 13}}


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


def splat_gpu_cache_bytes(cfg: dict | None = None) -> int:
    """Validated ``splat.gpu_cache_gb`` as bytes (default 4 GB)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["gpu_cache_gb"]
    lo, hi = GPU_CACHE_GB_RANGE
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not lo <= value <= hi:
        raise ValueError(
            f"splat.gpu_cache_gb must be a number from {lo} to {hi}, got {value!r}")
    return int(float(value) * 1024 ** 3)


def splat_lod_budget(cfg: dict | None = None) -> int:
    """Validated ``splat.lod_budget`` ceiling; "auto" = the top of the range."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["lod_budget"]
    lo, hi = LOD_BUDGET_RANGE
    if value == "auto":
        return hi
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(
            f'splat.lod_budget must be "auto" or an integer from {lo} to {hi}, '
            f"got {value!r}")
    return value


def splat_lod_bundles(cfg: dict | None = None) -> bool:
    """Validated ``splat.lod_bundles`` (default False)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["lod_bundles"]
    if not isinstance(value, bool):
        raise ValueError(f"splat.lod_bundles must be true or false, got {value!r}")
    return value


def splat_lod_cpu_cache_bytes(cfg: dict | None = None) -> int:
    """Validated ``splat.lod_cpu_cache_gb`` as bytes (default 2 GB)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["lod_cpu_cache_gb"]
    lo, hi = LOD_CPU_CACHE_GB_RANGE
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not lo <= value <= hi:
        raise ValueError(
            f"splat.lod_cpu_cache_gb must be a number from {lo} to {hi}, got {value!r}")
    return int(float(value) * 1024 ** 3)


def splat_lod_density(cfg: dict | None = None) -> float:
    """Validated ``splat.lod_density`` (splats per projected pixel, default 1.0)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["lod_density"]
    lo, hi = LOD_DENSITY_RANGE
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not lo <= value <= hi:
        raise ValueError(
            f"splat.lod_density must be a number from {lo} to {hi}, got {value!r}")
    return float(value)


def splat_lod_behind_penalty(cfg: dict | None = None) -> float:
    """Validated ``splat.lod_behind_penalty`` (1..10, default 5 = web parity)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"].get("lod_behind_penalty", 5.0)
    lo, hi = LOD_BEHIND_PENALTY_RANGE
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not lo <= value <= hi:
        raise ValueError(
            f"splat.lod_behind_penalty must be a number from {lo} to {hi}, "
            f"got {value!r}")
    return float(value)


def splat_stochastic(cfg: dict | None = None) -> bool:
    """Validated ``splat.stochastic`` (default False — experimental P6 renderer)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"].get("stochastic", False)
    if not isinstance(value, bool):
        raise ValueError(f"splat.stochastic must be true or false, got {value!r}")
    return value


def splat_stochastic_samples(cfg: dict | None = None) -> int:
    """Validated ``splat.stochastic_samples`` (rest accumulation cap, 4..256)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"].get("stochastic_samples", 64)
    if isinstance(value, bool) or not isinstance(value, int) or not 4 <= value <= 256:
        raise ValueError(
            f"splat.stochastic_samples must be an integer from 4 to 256, got {value!r}")
    return value


def splat_osd_font_px(cfg: dict | None = None) -> int:
    """Validated ``splat.osd_font_px`` — the LOD budget OSD (`\\ key) font size
    in css pixels (integer, 6..48, default 13). Read at first OSD use; restart
    the app after editing (same rule as every other config key)."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"].get("osd_font_px", 13)
    lo, hi = OSD_FONT_PX_RANGE
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(
            f"splat.osd_font_px must be an integer from {lo} to {hi}, got {value!r}")
    return value


def splat_atlas(cfg: dict | None = None) -> str:
    """Validated ``splat.atlas``: "auto" | "off" | "draw" | "check". The raw
    config value; ``viewport_splat_atlas.resolve_atlas_mode`` folds in the
    env override and what "auto" means for the active bundle setting."""
    cfg = cfg if cfg is not None else load_config()
    value = cfg["splat"]["atlas"]
    if value not in ATLAS_MODES:
        raise ValueError(
            f"splat.atlas must be one of {list(ATLAS_MODES)}, got {value!r}")
    return str(value)

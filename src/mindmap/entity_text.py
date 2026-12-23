"""The T-popup label transform layer shared by every SceneEntity kind.

Split out of ``entities.py`` (2026-12-23, 500-line gate) — the pure helper
half of the entity model: the clamps, the baked-absolute read/write codec and
the delta-composition the Text popup applies on "Apply". No entity classes, no
Qt; ``entities.py`` re-imports every public name here, so callers and tests
keep importing from ``mindmap.entities`` unchanged.

There are TWO layers (mirrors the original comment in entities.py):
  * the BAKED ABSOLUTE value stored on the entity (saved to scene.json):
      text_size (factor), text_offset (world x,y,z), text_rotation (euler x,y,z
      radians). These may exceed a single slider sweep because Apply composes.
  * a per-drag slider DELTA (live preview only, never stored): the popup opens
      at neutral and "Apply" folds delta -> absolute (size multiplies, offset /
      rotation add), then resets the sliders — so you can grow past 300 % by
      applying repeatedly.
The compose_* helpers are the single source of truth for that fold + its clamps,
shared by the panel (which shows the resulting absolute) and the window.
"""

from __future__ import annotations

import math

TEXT_SIZE_MIN = 0.5            # delta slider range (one sweep)
TEXT_SIZE_MAX = 3.0
TEXT_SIZE_DEFAULT = 1.0
TEXT_SIZE_ABS_MIN = 0.05       # baked absolute guard rails
TEXT_SIZE_ABS_MAX = 50.0
TEXT_OFFSET_LIMIT = 200.0      # delta slider range per axis, world units
TEXT_OFFSET_ABS_LIMIT = 5000.0
TEXT_ROT_LIMIT = 180.0         # delta slider range per axis, degrees


def _f(v, default):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def clamp_size_delta(factor) -> float:
    v = _f(factor, TEXT_SIZE_DEFAULT)
    return max(TEXT_SIZE_MIN, min(TEXT_SIZE_MAX, v))


def clamp_size_abs(factor) -> float:
    v = _f(factor, TEXT_SIZE_DEFAULT)
    return max(TEXT_SIZE_ABS_MIN, min(TEXT_SIZE_ABS_MAX, v))


def clamp_offset_delta(offset, default=(0.0, 0.0, 0.0)) -> tuple:
    if offset is None:
        return default
    vals = [ _f(v, d) for v, d in zip(offset, default) ] if hasattr(offset, '__iter__') else None
    if vals is None or len(vals) != 3:
        return default
    return tuple(max(-TEXT_OFFSET_LIMIT, min(TEXT_OFFSET_LIMIT, v)) for v in vals)


def _clamp_axis(v, lim):
    return max(-lim, min(lim, v))


def clamp_offset_abs(offset, default=(0.0, 0.0, 0.0)) -> tuple:
    if offset is None or not hasattr(offset, '__iter__'):
        return default
    vals = [_f(v, d) for v, d in zip(offset, default)]
    if len(vals) != 3:
        return default
    return tuple(_clamp_axis(v, TEXT_OFFSET_ABS_LIMIT) for v in vals)


def _wrap_rad(v) -> float:
    two = 2.0 * math.pi
    v = math.fmod(v, two)
    if v > math.pi:
        v -= two
    elif v < -math.pi:
        v += two
    return v


def clamp_rot_delta(deg) -> float:
    """Delta slider degrees -> clamped radians (per axis, ±TEXT_ROT_LIMIT°)."""
    v = _f(deg, 0.0)
    v = max(-TEXT_ROT_LIMIT, min(TEXT_ROT_LIMIT, v))
    return math.radians(v)


def clamp_rot_abs(rad) -> float:
    return _wrap_rad(_f(rad, 0.0))


def _three(vals, each, default=(0.0, 0.0, 0.0)):
    """Normalise any iterable to a 3-tuple applying ``each(value, default)``;
    short / non-iterable / bad input falls back to ``default`` per component."""
    if vals is None or not hasattr(vals, "__iter__"):
        return tuple(each(d, d) for d in default)
    got = list(vals)
    if len(got) != 3:
        return tuple(each(d, d) for d in default)
    return tuple(each(g, d) for g, d in zip(got, default))


# --- the baked absolute lives under the plain keys the codec already writes ----
def read_text_size(data, default=TEXT_SIZE_DEFAULT) -> float:
    return clamp_size_abs(data.get("text_size", default))


def write_text_size(data, factor) -> None:
    if factor is not None:
        data["text_size"] = clamp_size_abs(factor)


def read_text_offset(data) -> tuple:
    return clamp_offset_abs(data.get("text_offset"))


def write_text_offset(data, offset) -> None:
    if offset is not None:
        data["text_offset"] = list(clamp_offset_abs(offset))


def read_text_rotation(data) -> tuple:
    return _three(data.get("text_rotation"),
                  lambda v, d: clamp_rot_abs(v if v is not None else d))


def write_text_rotation(data, rad) -> None:
    if rad is not None:
        data["text_rotation"] = list(read_text_rotation({"text_rotation": rad}))


# --- fold a slider delta onto the baked absolute (Apply) / compose for preview --
def compose_text_size(baked, delta) -> float:
    return clamp_size_abs(_f(baked, TEXT_SIZE_DEFAULT) * clamp_size_delta(delta))


def compose_text_offset(baked, delta) -> tuple:
    b = clamp_offset_abs(baked)
    d = clamp_offset_delta(delta)
    return tuple(_clamp_axis(b[i] + d[i], TEXT_OFFSET_ABS_LIMIT) for i in range(3))


def compose_text_rotation(baked, delta) -> tuple:
    b = _three(baked, lambda v, d: clamp_rot_abs(v if v is not None else d))
    # delta is a 3-tuple of radians (from clamp_rot_delta per axis)
    d = _three(delta, lambda v, dd: clamp_rot_abs(v if v is not None else dd))
    return tuple(_wrap_rad(b[i] + d[i]) for i in range(3))

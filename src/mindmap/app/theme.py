"""App theme — dark/light palettes, accent colour, UI font, all from config.

The whole Qt chrome (menu bar, header strip, dialogs, popups, docks, gallery,
progress overlay) is styled by ONE application-wide stylesheet built here, so
every surface in ``app/ui_surfaces.py`` (the manifest) is themed by
construction: a widget inherits the app sheet unless a scoped ``#objectName``
rule overrides it, and those scoped rules are generated from the same palette.

Config keys (``config/mindmap.json``, section ``ui``)::

    ui.theme         "dark" | "light"       (default "dark")
    ui.accent        "#rrggbb"              (default "#2f7bff")
    ui.font_family   font name              (default "Segoe UI")
    ui.font_px       9..48 base UI font px  (default 13)

Env overrides for one run (CI / quick A/B): ``MINDMAP_THEME``,
``MINDMAP_ACCENT``, ``MINDMAP_FONT_PX``. Edit the file + press
Help ▸ Reload Theme (or restart) to apply — same rule as every other key.

``apply(app)`` installs the font + sheet; ``reload()`` re-reads the config and
re-styles every live widget in one shot (Qt re-polishes on setStyleSheet).
Surfaces constructed *after* a reload pick the new palette up automatically;
custom-painted widgets (ProgressOverlay, outliner rows) read ``current()`` at
paint time.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from mindmap import config
from mindmap.app import theme_qss

DEFAULT_ACCENT = "#2f7bff"
DEFAULT_FONT_FAMILY = "Segoe UI"
DEFAULT_FONT_PX = 13
FONT_PX_RANGE = (9, 48)          # ceiling 48 matches splat.osd_font_px's max
THEME_MODES = ("dark", "light")


# --------------------------------------------------------------- colour utils
def _hex(c: str) -> tuple[int, int, int]:
    c = c.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    if len(c) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in c):
        raise ValueError(f"not a #rrggbb colour: {c!r}")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def rgb(h: str) -> tuple[int, int, int]:
    """#rrggbb -> (r,g,b); raises ValueError on a typo (config validation)."""
    return _hex(h)


def to_hex(c: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(
        *(max(0, min(255, round(v))) for v in c))


def mix(a: str, b: str, t: float) -> str:
    """Blend two #rrggbb colours: t=0 -> a, t=1 -> b."""
    ca, cb = _hex(a), _hex(b)
    return to_hex(tuple(x + (y - x) * t for x, y in zip(ca, cb)))


def rgba(h: str, alpha: int) -> str:
    r, g, b = _hex(h)
    return f"rgba({r},{g},{b},{alpha})"


def luminance(h: str) -> float:
    r, g, b = (v / 255.0 for v in _hex(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


# ------------------------------------------------------------------ the spec
@dataclass(frozen=True)
class UiSpec:
    """Validated 'ui' config section — what the user asked for."""
    mode: str = "dark"
    accent: str = DEFAULT_ACCENT
    font_family: str = DEFAULT_FONT_FAMILY
    font_px: int = DEFAULT_FONT_PX


def load_spec(cfg: dict | None = None, env: dict | None = None) -> UiSpec:
    """Read + validate the ``ui`` section (env over file over defaults).
    A typo raises ValueError at startup, never silently ignored; an EXPLICIT
    empty font_family means "keep the Qt platform default"."""
    cfg = cfg if cfg is not None else config.load_config()
    env = os.environ if env is None else env
    ui = cfg.get("ui", {}) or {}

    def pick(var: str, key: str, default):
        got = env.get(var)
        if got is None or got == "":
            got = ui.get(key, default)
        return default if got is None else got

    mode = str(pick("MINDMAP_THEME", "theme", "dark")).strip().lower()
    if mode not in THEME_MODES:
        raise ValueError(f"ui.theme must be one of {list(THEME_MODES)}, got {mode!r}")
    accent = str(pick("MINDMAP_ACCENT", "accent", DEFAULT_ACCENT)).strip()
    try:
        _hex(accent)
    except ValueError as ex:
        raise ValueError(f"ui.accent: {ex}") from ex
    if not accent.startswith("#"):
        accent = "#" + accent
    family = str(pick("MINDMAP_FONT_FAMILY", "font_family", DEFAULT_FONT_FAMILY))
    raw_px = pick("MINDMAP_FONT_PX", "font_px", DEFAULT_FONT_PX)
    try:
        font_px = int(float(raw_px))
        if font_px != float(raw_px):
            raise ValueError
    except (TypeError, ValueError) as ex:
        raise ValueError(f"ui.font_px must be an integer, got {raw_px!r}") from ex
    lo, hi = FONT_PX_RANGE
    if not lo <= font_px <= hi:
        raise ValueError(f"ui.font_px must be from {lo} to {hi}, got {font_px}")
    return UiSpec(mode=mode, accent=accent.lower(), font_family=family.strip(),
                  font_px=font_px)


def config_path():
    """The file the ui.* (and splat.*) section lives in — repo config in dev,
    beside the exe when frozen (mindmap.config resolution)."""
    return config.config_path()


def save_ui(spec: UiSpec, path=None):
    """Merge-write the validated ``ui`` section into the config file,
    preserving every other section verbatim. Returns the written path.
    A corrupt existing file raises ValueError — never clobbered silently."""
    import json
    from pathlib import Path
    p = Path(path) if path is not None else config.config_path()
    doc = {}
    if p.exists():
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError) as ex:
            raise ValueError(f"cannot read {p} to update it: {ex}") from ex
        if not isinstance(doc, dict):
            raise ValueError(f"config {p}: top level must be a JSON object")
    doc["ui"] = {"theme": spec.mode, "accent": spec.accent,
                 "font_family": spec.font_family, "font_px": spec.font_px}
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------- the palette
@dataclass(frozen=True)
class Palette:
    """Every colour + metric a QSS builder or paintEvent needs. Derived from
    UiSpec; dark and light modes share the field names so builders stay mode-
    agnostic. Values are #rrggbb unless noted rgba()."""
    mode: str
    accent: str
    font_family: str
    font_px: int

    # chrome surfaces
    bg: str = ""              # window/root background
    bg_alt: str = ""          # alternate rows, subtle fills
    surface: str = ""         # menubar / header / status / dock title
    elevated: str = ""        # dialogs, menus, popups, cards
    card: str = ""            # group boxes
    input_bg: str = ""        # line edits, spin boxes, text edits
    panel_base: str = ""      # dock/panel body (the #14161a family)
    title_row: str = ""       # header sections / group-title backing
    panel_bg: str = ""        # sliding overlay panel fill (rgba)
    panel_border: str = ""    # sliding overlay panel hairline (rgba)
    tooltip_bg: str = ""
    canvas_bg: str = ""       # gallery image canvas behind pictures

    # lines
    border: str = ""
    border_strong: str = ""

    # text inks
    text: str = ""
    text_muted: str = ""
    text_dim: str = ""
    disabled: str = ""
    on_accent: str = ""

    # accent family (derived from ui.accent)
    accent_hover: str = ""
    accent_pressed: str = ""
    accent_soft: str = ""     # rgba tint: pill fills, hover washes
    accent_ink: str = ""      # accent-tinted text (dark: sky, light: accent)

    # interaction
    hover: str = ""
    selection: str = ""
    selection_text: str = ""
    parent_row: str = ""      # outliner container-row band
    thumb: str = ""           # scrollbar handle
    thumb_hover: str = ""

    # semantic inks (row states, overlay verdicts)
    ok: str = ""
    bad: str = ""

    # progress-overlay card (custom paint, loading.py)
    card_top: str = ""
    card_bottom: str = ""
    card_edge: str = ""       # rgba hairline
    card_ink: str = ""
    card_muted: str = ""
    ring_mid: str = ""        # ring gradient stops 2/3 beside the accent
    ring_end: str = ""
    track_line: str = ""      # rgba ring track / bar background

    def px(self, design: float) -> int:
        """Scale a design-time pixel size (designed at 13px base)."""
        return max(1, int(round(design * self.font_px / 13.0)))


_DARK_DEFAULTS = dict(
    bg="#17181c", bg_alt="#1b1d22", surface="#1e2026", elevated="#23252d",
    card="#191b21", input_bg="#121419", panel_base="#14161a",
    title_row="#1b1e23", panel_bg="rgba(15,17,22,235)",
    panel_border="rgba(255,255,255,80)", tooltip_bg="#24262e",
    canvas_bg="#0b0d10",
    border="#2b2e37", border_strong="#3b414e",
    text="#e8ebf0", text_muted="#a3adbd", text_dim="#707a8a",
    disabled="#59616e", on_accent="#ffffff",
    hover="#262a33", selection="#2c4a73", selection_text="#eaf2ff",
    parent_row="#1d2733", thumb="#3a4150", thumb_hover="#4c5568",
    ok="#78dca0", bad="#ff7a7a",
    card_top="#262a3a", card_bottom="#101218",
    card_edge="rgba(255,255,255,70)", card_ink="#eef2fa",
    card_muted="#8b98ac", ring_mid="#59d8ff", ring_end="#a882ff",
    track_line="rgba(255,255,255,34)",
)

_LIGHT_DEFAULTS = dict(
    bg="#f4f5f8", bg_alt="#eceef3", surface="#ffffff", elevated="#ffffff",
    card="#f7f8fa", input_bg="#ffffff", panel_base="#fbfcfe",
    title_row="#f1f2f6", panel_bg="rgba(252,253,255,240)",
    panel_border="rgba(24,28,36,70)", tooltip_bg="#ffffff",
    canvas_bg="#e8eaef",
    border="#d6dae2", border_strong="#c0c7d2",
    text="#1d2127", text_muted="#5b6472", text_dim="#8a93a2",
    disabled="#aab1bc", on_accent="#ffffff",
    hover="#e9ebf1", selection="#d7e5ff", selection_text="#173a6b",
    parent_row="#e8ecf4", thumb="#c6ccd6", thumb_hover="#a9b2c0",
    ok="#188a42", bad="#c0392b",
    card_top="#ffffff", card_bottom="#eef0f5",
    card_edge="rgba(20,24,32,60)", card_ink="#1d2127",
    card_muted="#5b6472", ring_mid="#59d8ff", ring_end="#a882ff",
    track_line="rgba(20,24,32,40)",
)


def build_palette(spec: UiSpec) -> Palette:
    """Spec -> full palette. The accent tints the whole UI; the neutral ramp
    flips with the mode."""
    base = dict(_LIGHT_DEFAULTS if spec.mode == "light" else _DARK_DEFAULTS)
    a = spec.accent
    base.update(
        accent_hover=mix(a, "#ffffff", 0.16) if spec.mode == "dark"
        else mix(a, "#000000", 0.16),
        accent_pressed=mix(a, "#000000", 0.20),
        accent_soft=rgba(a, 44 if spec.mode == "dark" else 28),
        accent_ink=mix(a, "#ffffff", 0.38) if spec.mode == "dark"
        else mix(a, "#000000", 0.18),
    )
    if luminance(a) > 0.62:
        base["on_accent"] = "#111317"
    # light-mode selection keeps a hint of the accent
    if spec.mode == "light":
        base["selection"] = mix(a, "#ffffff", 0.72)
        base["selection_text"] = mix(a, "#000000", 0.42)
    return Palette(mode=spec.mode, accent=a, font_family=spec.font_family,
                   font_px=spec.font_px, **base)


# ------------------------------------------------------------- active theme
@dataclass
class _Active:
    spec: UiSpec = field(default_factory=UiSpec)
    palette: Palette = field(default_factory=lambda: build_palette(UiSpec()))


_ACTIVE = _Active()
_APPLIED = False


def current() -> Palette:
    """The live palette — safe to call before apply() (returns the default)."""
    return _ACTIVE.palette


def spec() -> UiSpec:
    return _ACTIVE.spec


def global_qss(pal: Palette | None = None) -> str:
    """The one app-wide stylesheet (base + every manifest surface section)."""
    return theme_qss.build(pal or current())


def swatch_qss(color: str) -> str:
    """Own-widget sheet for a live colour swatch (fill tracks the CHOSEN
    colour, not the theme — the only per-widget style kept on purpose)."""
    return theme_qss.swatch_qss(color)


def apply(app=None, spec: UiSpec | None = None) -> Palette:
    """Install font + app-wide stylesheet. Idempotent: call at boot, from
    tests (ensure()) and after every config edit (reload())."""
    global _APPLIED
    if app is None:
        from PySide6.QtWidgets import QApplication
        app = QApplication.instance()
        if app is None:
            return _ACTIVE.palette
    if spec is None:
        spec = load_spec()
    pal = build_palette(spec)
    _ACTIVE.spec = spec
    _ACTIVE.palette = pal
    f = app.font()
    if pal.font_family:
        f.setFamily(pal.font_family)
    f.setPixelSize(pal.font_px)
    app.setFont(f)
    app.setStyleSheet(global_qss(pal))
    # Screen-fit guard (app/fit.py): big ui.font_px dialogs clamp on-screen
    # and overflow into an internal scrollbar instead of off the display.
    from mindmap.app.fit import ScreenFitFilter
    if not getattr(app, "_fit_filter_installed", False):
        fil = ScreenFitFilter(app)
        app.installEventFilter(fil)
        app._fit_filter_installed = True
    _APPLIED = True
    return pal


def ensure(app=None) -> Palette:
    """apply() only when no theme has been installed yet (MainWindow calls it
    so headless/test boots get the same chrome as main.py without styling the
    whole QApplication twice)."""
    if not _APPLIED:
        return apply(app)
    return _ACTIVE.palette


def reload(app=None) -> Palette:
    """Re-read config + env and restyle every live widget in place."""
    return apply(app)

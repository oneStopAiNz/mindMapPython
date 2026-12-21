"""Topic-craft helpers ported from the session-mindmap skill (2026-12-21).

The skill's builder (``.opencode/skills/session-mindmap/scripts/
build_thoughtmap.py``) produces the app's most readable maps, because every
topic gets: a word-wrapped label+detail message, a box sized to FULLY BACKDROP
its text block, a face-centred label anchor, and a contrast colour override
(the world's dim lights/fog render coloured boxes much darker than their hex,
so near-white text is right for dark boxes and orange for pale ones).
``mindmap.ai.tree2scene`` imports those same rules for video-distilled maps.

Constants mirror ``render/textgeom.py`` + ``render/relayout.py`` metrics
(~6.2 world units per drawn char, lines stacked at ~11.6). Qt-free, pure.
"""

from __future__ import annotations

import re

CHAR_W = 6.2              # world units per drawn character (line is centred)
LINE_H = 11.6             # vertical stack pitch of message lines
CAP_H = 9.0               # drawn height of one line's glyphs
WRAP_TITLE = 24           # hard-wrap budget for the title lines
WRAP_NOTE = 30            # ... for the note / summary / detail lines
MAX_LINES = 7             # wall-of-text guard
PAD_X = 14.0              # backdrop margin around the text block
PAD_Y = 16.0
SCALE_PAD = 0.02          # 2% breathing room on every box dimension
V_PAD = 0.05              # FURTHER vertical-only padding for the backdrop
W_MAX = 430.0             # box clamps so one long line cannot tower over the map
H_MAX = 260.0

TEXT_ON_DARK = "#eef3ff"
TEXT_ON_LIGHT = "#ff9100"


def wrap(text, width: int) -> list:
    """Word-wrap into lines <= width chars; over-long words are cut."""
    out: list[str] = []
    for para in re.split(r"\s*\n\s*", str(text or "").strip()):
        words, cur = para.split(), ""
        for w in words:
            while len(w) > width:            # unbreakable run (a long path...)
                if cur:
                    out.append(cur)
                    cur = ""
                out.append(w[:width])
                w = w[width:]
            cand = f"{cur} {w}".strip()
            if len(cand) <= width:
                cur = cand
            else:
                if cur:
                    out.append(cur)
                cur = w
        out.append(cur)
    return [ln for ln in out if ln]


def message(title, note: str = "") -> str:
    """Title + note wrapped into short stacked lines (readable backed text
    beats one long line running past the cube); MAX_LINES guard."""
    lines = wrap(" ".join(str(title or "").split())[:150], WRAP_TITLE)
    note = " ".join(str(note or "").split())
    if note:
        lines += wrap(note[:220], WRAP_NOTE)
    if len(lines) > MAX_LINES:
        lines = lines[:MAX_LINES - 1] + [lines[MAX_LINES - 1][:WRAP_NOTE - 1] + "…"]
    return "\n".join(lines)


def box_scale(msg: str, *, min_w: float = 55.0, min_h: float = 75.0,
              depth: float = 50.0) -> list:
    """Box big enough to fully back the wrapped text block (centred)."""
    lines = msg.split("\n")
    longest = max((len(ln) for ln in lines), default=8)
    w = min(W_MAX, max(min_w, longest * CHAR_W + PAD_X * 2)) * (1.0 + SCALE_PAD)
    h_text = (len(lines) - 1) * LINE_H + CAP_H + PAD_Y * 2
    h = max(h_text, min_h)
    return [w, min(h * (1.0 + SCALE_PAD + V_PAD), H_MAX), depth * (1.0 + SCALE_PAD)]


def text_hexc(color) -> str:
    """Readable 3D-text colour for a box colour: (r,g,b) in 0..1 (or '#rrggbb').
    Near-white on dark boxes; orange on genuinely pale ones, which the fog
    darkens until near-black text on them turns unreadable."""
    if isinstance(color, str):
        c = [int(color.lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    else:
        c = [float(v) for v in color]
    return TEXT_ON_LIGHT if 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2] > 0.85 \
        else TEXT_ON_DARK


def text_size(msg: str, *, cap: float = 1.15, floor: float = 0.5) -> float:
    """Shrink the glyph scale until the longest wrapped line fits inside the
    label budget, keeping short labels generously readable."""
    longest = max((len(ln) for ln in msg.split("\n")), default=8)
    return max(floor, min(cap, WRAP_TITLE / float(max(longest, 10))))

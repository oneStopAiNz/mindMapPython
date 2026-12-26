"""Header quick-action strip — with toolbar overflow (2026-12-26).

The header's twelve buttons (nav pills + quick actions) inside a plain
QHBoxLayout make the WHOLE window's minimum width their sum: at a high
`ui.font_px` that blows past the screen (the Windows report: `Unable to set
geometry 2485x1013 ... minimum size: 1988x320`, on a 1920-wide display).

Electron/VS-Code solve this by letting toolbars overflow; so does this strip:
the buttons live in a widget sized by their layout, wrapped in a
horizontal-only QScrollArea (`#headerScroll`, themed transparent by the app
sheet). Wide windows behave exactly as before — the inner stretch pins the
actions to the right edge; a cramped one gets the slim themed horizontal
scrollbar instead of widening the shell's minimum. Vertical scrolling is
disabled; wheel over the strip scrolls it sideways.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QPushButton, QScrollArea, QWidget

# (caption, MainWindow slot, tooltip)
BUTTONS = (
    ("SHADOW TOGGLE", "act_shadow_toggle", ""),
    ("ADD TOPIC", "act_add_topic", ""),
    ("ADD 3D", "act_add_glb", ""),
    ("IMPORT VIDEO", "act_import_video",
     "Transcribe a video with a local Ollama model and crystallise its topics "
     "into a new mind map (with 3D-asset stubs + prompts)"),
    ("IMAGES", "act_gallery",
     "Image gallery — tag search, slideshow, fullscreen; press i on a "
     "topic/asset to attach pictures"),
    ("SAVE", "act_save", ""),
    ("LOAD", "act_load", ""),
    ("OUTLINER", "act_outliner", ""),
    ("ATTRIBUTES", "act_attributes", ""),
)


def build(window) -> QWidget:
    """Construct the #header strip for a MainWindow (nav pills first —
    SceneNavMixin.install_nav_buttons), then the quick actions."""
    header = QWidget()
    header.setObjectName("header")
    outer = QHBoxLayout(header)
    outer.setContentsMargins(0, 0, 0, 0)
    outer.setSpacing(0)

    sa = QScrollArea(header)
    sa.setObjectName("headerScroll")
    sa.setWidgetResizable(True)                    # stretch = right-aligned
    sa.setFrameShape(QScrollArea.NoFrame)          # actions at the edge
    sa.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
    sa.setFocusPolicy(Qt.NoFocus)                  # viewport-first keyboard

    bar = QWidget()
    bar.setObjectName("headerBar")
    hb = QHBoxLayout(bar)
    hb.setContentsMargins(0, 4, 8, 4)
    window.install_nav_buttons(hb)                 # "‹ Back / ⌂ / Forward ›"
    hb.addStretch(1)
    for caption, slot_name, tip in BUTTONS:
        b = QPushButton(caption)
        b.clicked.connect(getattr(window, slot_name))
        if tip:
            b.setToolTip(tip)
        hb.addWidget(b)
    sa.setWidget(bar)
    outer.addWidget(sa)
    return header

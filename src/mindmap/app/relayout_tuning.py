"""Edit ▸ Re-Arrange Map Tuning… — the networkx spring-knob popup (§6.15).

Modeless dialog for the five layout knobs (render/spring_tuning.py): the
seed, FR iterations, link slack, cluster fan and the de-overlap clearance.
Slider ticks update Viewport.relayout_tuning live (cheap dict write +
status echo); releasing a slider re-runs *Re-Arrange Map* itself, so the
map visibly answers each gesture — one undo step per release, like pressing
Ctrl+R. "Auto-arrange on release" turns that off for very large maps; the
values still take effect on the next manual re-arrange. Reset restores the
code defaults, Shuffle re-rolls the seed.

Tuning is a render-side setting like the clipping planes (§6.16): never an
undo step by itself, never stored in scene.json — each launch starts from
relayout.DEFAULT_SPRING.
"""

from __future__ import annotations

import random

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog,
                               QDialogButtonBox, QGridLayout, QLabel,
                               QPushButton, QSlider)

from mindmap.render import relayout

# key -> (label, lo, hi, scale, hint): slider int = value * scale
KNOBS = (
    ("seed", "Seed", 1, 9999, 1,
     "re-rolls the force-directed embedding (1 = original)"),
    ("iters", "Iterations", 10, 200, 1,
     "Fruchterman-Reingold passes: more untangles tighter"),
    ("edge_pad", "Link slack", 25, 600, 100,
     "starting distance along links, in gap units"),
    ("compass_pad", "Cluster fan", 0, 800, 1,
     "distance of disconnected sub-maps from the root"),
    ("gap", "Clearance", 0, 150, 1,
     "min world units kept between bounding boxes"),
)
SCALE = {item[0]: item[4] for item in KNOBS}


def _fmt(key, v):
    return f"{int(v)}" if SCALE[key] == 1 else f"{v:g}"


class RelayoutTuningDialog(QDialog):
    def __init__(self, viewport, parent=None):
        super().__init__(parent)
        self.viewport = viewport
        self.setWindowTitle("Re-Arrange Map tuning")
        self.setModal(False)
        self._applying = False
        lay = QGridLayout(self)
        self.sliders, self.labels = {}, {}
        for row, (key, name, lo, hi, scale, hint) in enumerate(KNOBS):
            s = QSlider(Qt.Horizontal)
            s.setObjectName(f"spring_{key}")
            s.setRange(lo, hi)
            s.setToolTip(hint)
            s.valueChanged.connect(lambda _v, k=key: self._tick(k))
            s.sliderReleased.connect(self._released)
            lab = QLabel()
            lab.setMinimumWidth(56)
            lay.addWidget(QLabel(name), row, 0)
            lay.addWidget(s, row, 1)
            lay.addWidget(lab, row, 2)
            self.sliders[key], self.labels[key] = s, lab
        self.auto = QCheckBox("auto-arrange on release")
        self.auto.setObjectName("spring_auto")
        self.auto.setChecked(True)
        lay.addWidget(self.auto, len(KNOBS), 0, 1, 3)
        self.shuffle = QPushButton("Shuffle seed")
        self.shuffle.setObjectName("spring_shuffle")
        self.shuffle.clicked.connect(self._shuffle)
        self.mode = QComboBox()
        self.mode.setObjectName("spring_mode")
        self.mode.addItems(["by video time", "scene order"])
        self.now = QPushButton("Re-Arrange now")
        self.now.setObjectName("spring_now")
        self.now.clicked.connect(self._rearrange)
        lay.addWidget(self.shuffle, len(KNOBS) + 1, 0)
        lay.addWidget(self.mode, len(KNOBS) + 1, 1)
        lay.addWidget(self.now, len(KNOBS) + 1, 2)
        hint = QLabel("Every release re-runs Re-Arrange Map with the shown "
                      "values (Ctrl+Z reverts one run at a time).")
        hint.setObjectName("formHint")        # muted colour from the theme sheet
        lay.addWidget(hint, len(KNOBS) + 2, 0, 1, 3)
        bb = QDialogButtonBox(QDialogButtonBox.Reset | QDialogButtonBox.Close)
        bb.button(QDialogButtonBox.Reset).clicked.connect(self.reset)
        bb.rejected.connect(self.reject)        # Close just hides (modeless)
        lay.addWidget(bb, len(KNOBS) + 3, 0, 1, 3)
        self.sync()

    # ------------------------------------------------------------------ state
    def _refresh(self, cur):
        for key, lab in self.labels.items():
            lab.setText(_fmt(key, cur[key]))

    def sync(self):
        """Load the sliders from the viewport's tuning dict (signals blocked,
        so a reopen never re-writes what it merely read)."""
        cur = relayout.spring_settings(
            getattr(self.viewport, "relayout_tuning", None))
        for key, s in self.sliders.items():
            with QSignalBlocker(s):
                s.setValue(int(round(cur[key] * SCALE[key])))
        self._refresh(cur)

    def reset(self):
        """Back to the code defaults (relayout.DEFAULT_SPRING)."""
        self._applying = True
        try:
            for key, s in self.sliders.items():
                s.setValue(int(round(relayout.DEFAULT_SPRING[key]
                                     * SCALE[key])))
        finally:
            self._applying = False
        eff = self.viewport.set_relayout_tuning(**relayout.DEFAULT_SPRING)
        self._refresh(eff)
        self._released()

    # ------------------------------------------------------------------ apply
    def _tick(self, key):
        if self._applying:
            return
        val = self.sliders[key].value() / SCALE[key]
        eff = self.viewport.set_relayout_tuning(**{key: val})
        self.labels[key].setText(_fmt(key, eff[key]))
        self.viewport.on_status("spring tuning: " + " · ".join(
            f"{k} {_fmt(k, eff[k])}" for k, *_ in KNOBS))

    def _released(self):
        if self.auto.isChecked():
            self._rearrange()

    def _rearrange(self):
        """One Re-Arrange Map run = one undo step (record_edit in the mixin)."""
        res = self.viewport.rearrange_map(
            use_time=self.mode.currentIndex() == 0)
        seed = getattr(self.viewport, "relayout_tuning",
                       relayout.DEFAULT_SPRING)["seed"]
        self.viewport.on_status(
            f"re-arranged {res['topics']} topics · seed {seed} "
            f"({'video time' if res['use_time'] else 'scene order'}, "
            "Ctrl+Z reverts)")

    def _shuffle(self):
        s = self.sliders["seed"]
        s.setValue(random.randint(2, 9999))       # 1 = the tuned default
        self._released()

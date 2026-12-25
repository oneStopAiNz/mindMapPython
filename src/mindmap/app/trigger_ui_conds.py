"""Condition form rows for the Scene Triggers dialog (§6.20b, 2026-12-25).

One row per ``when`` gate — the dialog's "conditions get UI" philosophy
extended from the trigger itself to its gates: each row is a small editor
whose widgets swap with the kind, so no one has to remember the JSON spelling:

    [rule fired ▸ intro ▸ has fired ✕]
    [attribute ▸ gate ▸ visible ▸ == ▸ true ✕]

The emitted dicts go through ``mindmap.game.conditions.norm_conds`` at store
time, so a half-filled row simply vanishes (never a crash, never a partial).
Values parse as JSON first (true/false/numbers/lists), falling back to the
raw string; colours may be written '#ff2200' or '[1,0,0]' — the gate compares
them canonically either side.
"""

from __future__ import annotations

import json

from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QVBoxLayout, QWidget)

KINDS = (("rule_fired", "rule fired"), ("rule_unfired", "rule NOT fired"),
         ("attr", "attribute"))
# the set_attr whitelist (app/game.py) read side + identity attrs
ATTRS = ("visible", "message", "name", "color", "text_color", "light_color",
         "glitch", "light_off", "has_light", "light_intensity", "text_size",
         "brightness", "gamma", "contrast", "saturation", "pos", "rot",
         "scale", "half")
OPS = ("==", "!=", "<", "<=", ">", ">=")
DEFAULT_SIZE = (120.0, 120.0, 120.0)


def new_rule(kind: str, uid: str, p, az: float = 0.0, el: float = 0.0,
             size=DEFAULT_SIZE) -> dict:
    """Preset rule dicts for the dialog's Add buttons (§6.20 / §6.20b):
    'zone' = camera zone parked on the live pose (facing cone from the view),
    'button' = click.zone carrying its OWN clickable box, 'event' = plain
    overlay.closed. All stub actions keep the rule legal (Apply validates)."""
    box = {"min": [float(p[i]) - size[i] / 2 for i in range(3)],
           "max": [float(p[i]) + size[i] / 2 for i in range(3)]}
    if kind == "event":
        on, do = {"event": "overlay.closed"}, \
            [{"action": "ambient", "file": "", "volume": 0.6, "fade_ms": 1200}]
    elif kind == "button":
        on = {"event": "click.zone", "bbox": box}
        do = [{"action": "sfx", "file": "assets/audio/click.ogg",
               "volume": 1.0}]
    else:
        on = {"event": "zone", "bbox": box,
              "facing": {"azimuth_deg": round(az, 1), "tolerance_deg": 45.0},
              "dwell_ms": 300, "exit": False}
        do = [{"action": "ambient", "file": "", "volume": 0.6,
               "fade_ms": 1200}]
    return {"uid": uid, "name": uid, "enabled": True, "on": on, "do": do,
            "once": False, "cooldown_ms": 0}


def parse_value(text: str):
    """JSON-first value parse: 'true'->True, '0.5'->0.5, '[1,0,0]'->list,
    anything unparseable stays the typed string."""
    t = (text or "").strip()
    try:
        return json.loads(t)
    except ValueError:
        return t


class _Row(QWidget):
    """One condition editor; widgets shown depend on the kind."""

    def __init__(self, host: "ConditionRows"):
        super().__init__(host)
        self.host = host
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.kind = QComboBox()
        for key, text in KINDS:
            self.kind.addItem(text, key)
        self.kind.currentIndexChanged.connect(self._sync)
        lay.addWidget(self.kind)
        self.rule = QComboBox()            # rule_fired / rule_unfired
        self.rule.setMinimumWidth(110)
        lay.addWidget(self.rule)
        self.target = QLineEdit()          # attr: entity uid / label
        self.target.setPlaceholderText("entity uid or label")
        lay.addWidget(self.target)
        self.attr = QComboBox()
        self.attr.setEditable(True)
        self.attr.addItems(ATTRS)
        lay.addWidget(self.attr)
        self.op = QComboBox()
        self.op.addItems(OPS)
        lay.addWidget(self.op)
        self.value = QLineEdit()
        self.value.setPlaceholderText("value")
        lay.addWidget(self.value)
        rm = QPushButton("\u2715")
        rm.setFixedWidth(22)
        rm.setToolTip("remove this condition")
        rm.clicked.connect(lambda: host._remove(self))
        lay.addWidget(rm)
        self._sync()

    def _sync(self):
        kind = self.kind.currentData()
        self.rule.setVisible(kind != "attr")
        for w in (self.target, self.attr, self.op, self.value):
            w.setVisible(kind == "attr")

    def refresh_rules(self, options, keep: str):
        self.rule.blockSignals(True)
        self.rule.clear()
        for uid, label in options:
            self.rule.addItem(label, uid)
        i = self.rule.findData(keep)
        if i >= 0:
            self.rule.setCurrentIndex(i)
        self.rule.blockSignals(False)

    def data(self):
        kind = self.kind.currentData()
        if kind == "attr":
            return {"cond": "attr", "target": self.target.text().strip(),
                    "attr": self.attr.currentText().strip(),
                    "op": self.op.currentText(),
                    "value": parse_value(self.value.text())}
        uid = self.rule.currentData()
        if not uid:
            return None
        return {"cond": "rule_fired", "rule": str(uid),
                "want": kind == "rule_fired"}


class ConditionRows(QWidget):
    """Stack of _Row editors + an add button (+ header label)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        head = QHBoxLayout()
        head.addWidget(QLabel("Conditions (all must hold at the fire moment):"))
        add = QPushButton("Add condition")
        add.clicked.connect(lambda: self._add_row())
        head.addWidget(add)
        head.addStretch(1)
        lay.addLayout(head)
        self._rows_box = QVBoxLayout()
        lay.addLayout(self._rows_box)
        self._rows: list[_Row] = []
        self.options: list[tuple] = []     # (uid, label) from the dialog

    # ------------------------------------------------------------------ rows
    def _add_row(self, cond=None) -> _Row:
        row = _Row(self)
        self._rows.append(row)
        self._rows_box.addWidget(row)
        if cond:
            self._fill(row, cond)
        return row

    def _remove(self, row: _Row):
        if row in self._rows:
            self._rows.remove(row)
        row.setParent(None)
        row.deleteLater()

    def _fill(self, row: _Row, cond: dict):
        if not isinstance(cond, dict):
            return
        if cond.get("cond") == "rule_fired":
            row.kind.setCurrentIndex(
                0 if cond.get("want", True) else 1)
            row.refresh_rules(self.options, str(cond.get("rule") or ""))
        elif cond.get("cond") == "attr":
            row.kind.setCurrentIndex(2)
            row.target.setText(str(cond.get("target") or ""))
            i = row.attr.findText(str(cond.get("attr") or ""))
            if i >= 0:
                row.attr.setCurrentIndex(i)
            j = row.op.findText(str(cond.get("op") or "=="))
            if j >= 0:
                row.op.setCurrentIndex(j)
            v = cond.get("value")
            row.value.setText(v if isinstance(v, str)
                              else json.dumps(v) if v is not None else "")

    # ------------------------------------------------------------------- api
    def set_rules(self, options):
        """Other rules as (uid, label) candidates for rule_fired rows."""
        self.options = list(options)
        for row in self._rows:
            row.refresh_rules(self.options, row.rule.currentData() or "")

    def set_conds(self, conds):
        while self._rows:
            self._remove(self._rows[-1])
        for c in conds or ():
            self._add_row(c if isinstance(c, dict) else None)

    def conds(self) -> list[dict]:
        out = []
        for row in self._rows:
            d = row.data()
            if d:
                out.append(d)
        return out

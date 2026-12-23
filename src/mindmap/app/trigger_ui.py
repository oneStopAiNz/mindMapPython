"""Scene Triggers authoring dialog (§6.20 UI, added 2026-12-23).

Edit ▸ Scene Triggers… — a modeless manager over the scene's ``triggers``
list: a rule table, a friendly form for the condition (event subject filter,
zone box, look-direction cone, dwell/exit, once/cooldown) and a JSON editor
for the rule's actions (the action set is open-ended; modelling every
parameter widget would fight the schema, so conditions get UI and actions get
validated JSON). Buttons capture from the LIVE camera: "From camera" parks a
zone on the current position, "From view" reads the current look direction
into the facing cone — aim where you want the trigger to listen, click, done.

While the dialog is open the viewport draws every zone as a wireframe box
(colour = live engine state, `ZonePreviewMixin`), so authoring is visual: the
box turns amber as you dwell inside and green when the visit completes.
F7 pins the preview on even with the dialog closed.

Edits land in ``viewport.triggers`` + the running engine IMMEDIATELY (rules
re-arm, no restart needed); scene.json gets them on the next SAVE/Ctrl+U.
"""

from __future__ import annotations

import json
import math

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox,
                               QFormLayout, QGroupBox, QHBoxLayout, QLabel,
                               QLineEdit, QListWidget, QPushButton,
                               QSpinBox, QTextEdit, QVBoxLayout, QWidget)

from mindmap.game.triggers import norm_triggers

EVENT_CHOICES = (("overlay.closed", "overlay closed (video played to the end)"),
                 ("overlay.started", "overlay started (fade done, clip rolls)"),
                 ("scene.loaded", "scene loaded"),
                 ("zone", "camera enters zone (box + look cone)"))
DEFAULT_SIZE = (120.0, 120.0, 120.0)


def _spin(lo: float, hi: float, val: float, step: float = 1.0,
          suffix: str = "") -> QDoubleSpinBox:
    s = QDoubleSpinBox()
    s.setRange(lo, hi)
    s.setDecimals(1)
    s.setSingleStep(step)
    s.setValue(val)
    if suffix:
        s.setSuffix(suffix)
    return s


def look_angles(forward) -> tuple[float, float]:
    """(azimuth_deg 0..360, elevation_deg -90..90) of a world forward vector —
    the exact inverse of game.triggers.facing_angle_deg's convention (azimuth
    0 = toward -Z, CCW-positive)."""
    fx, fy, fz = (float(v) for v in forward[:3])
    n = math.sqrt(fx * fx + fy * fy + fz * fz)
    if n < 1e-9:
        return 0.0, 0.0
    fx, fy, fz = fx / n, fy / n, fz / n
    az = math.degrees(math.atan2(-fx, -fz)) % 360.0
    el = math.degrees(math.asin(max(-1.0, min(1.0, fy))))
    return az, el


class TriggerDialog(QDialog):
    """Modeless editor; parented to MainWindow (needs .viewport/.engine/
    .set_status via the window reference)."""

    def __init__(self, window):
        super().__init__(window)
        self.win = window
        self.setWindowTitle("Scene Triggers")
        self.setModal(False)
        self._loading = False           # guard: programmatic form updates
        self._build_ui()
        self.reload()

    # ------------------------------------------------------------------ ui
    def _build_ui(self):
        root = QVBoxLayout(self)
        top = QHBoxLayout()
        self.list = QListWidget()
        self.list.setMaximumWidth(230)
        self.list.currentRowChanged.connect(self._on_select)
        top.addWidget(self.list)

        form = QVBoxLayout()
        head = QHBoxLayout()
        for label, slot in (("Add zone", self._add_zone),
                            ("Add event", self._add_event),
                            ("Duplicate", self._dup), ("Delete", self._del)):
            b = QPushButton(label)
            b.clicked.connect(slot)
            head.addWidget(b)
        form.addLayout(head)

        f1 = QFormLayout()
        self.name = QLineEdit()
        self.enabled = QCheckBox("enabled")
        self.enabled.setChecked(True)
        self.event = QComboBox()
        for key, text in EVENT_CHOICES:
            self.event.addItem(text, key)
        self.event.currentIndexChanged.connect(self._on_event_choice)
        self.video = QLineEdit()
        self.video.setPlaceholderText("clip basename filter — e.g. intro.mp4, * = any")
        self.once = QCheckBox("once per scene session")
        self.cooldown = QSpinBox()
        self.cooldown.setRange(0, 60000)
        self.cooldown.setSuffix(" ms")
        f1.addRow("Name", self.name)
        f1.addRow(self.enabled)
        f1.addRow("Event", self.event)
        f1.addRow("Video filter", self.video)
        f1.addRow(self.once)
        f1.addRow("Cooldown", self.cooldown)
        form.addLayout(f1)

        self.zone_box = QGroupBox("Zone (camera position + look cone)")
        zf = QFormLayout(self.zone_box)
        self.cx, self.cy, self.cz = (_spin(-100000, 100000, 0),
                                     _spin(-100000, 100000, 0),
                                     _spin(-100000, 100000, 0))
        row = QHBoxLayout()
        for s in (self.cx, self.cy, self.cz):
            row.addWidget(s)
        b = QPushButton("From camera")
        b.clicked.connect(self._cap_center)
        row.addWidget(b)
        zf.addRow("Center", row)
        self.sx, self.sy, self.sz = (_spin(0.1, 100000, DEFAULT_SIZE[0]),
                                     _spin(0.1, 100000, DEFAULT_SIZE[1]),
                                     _spin(0.1, 100000, DEFAULT_SIZE[2]))
        row = QHBoxLayout()
        for s in (self.sx, self.sy, self.sz):
            row.addWidget(s)
        zf.addRow("Size", row)
        self.use_facing = QCheckBox("require look direction")
        self.use_facing.toggled.connect(lambda on: self._sync_sel())
        zf.addRow(self.use_facing)
        self.az = _spin(0, 360, 0, 5, "\u00b0")
        self.tol = _spin(0, 180, 30, 5, "\u00b0")
        self.el = _spin(-89, 89, 0, 5, "\u00b0")
        self.use_el = QCheckBox("pitch")
        row = QHBoxLayout()
        for wdg in (self.az, self.tol, self.use_el, self.el):
            row.addWidget(wdg)
        b = QPushButton("From view")
        b.clicked.connect(self._cap_facing)
        row.addWidget(b)
        zf.addRow("Azimuth / tol", row)
        self.dwell = QSpinBox()
        self.dwell.setRange(0, 60000)
        self.dwell.setSuffix(" ms")
        self.dwell.setValue(300)
        self.exit_rule = QCheckBox("fire on EXIT of the zone (ambience off)")
        zf.addRow("Dwell", self.dwell)
        zf.addRow(self.exit_rule)
        form.addWidget(self.zone_box)

        self.actions = QTextEdit()
        self.actions.setAcceptRichText(False)
        self.actions.setPlaceholderText(
            'actions JSON, e.g.\n[{"action": "set_attr", "target": "drgn",'
            ' "attr": "color", "value": "#ff2200"}]')
        form.addWidget(QLabel("Actions (JSON):"))
        form.addWidget(self.actions, 3)
        top.addLayout(form, 3)
        root.addLayout(top, 4)

        bar = QHBoxLayout()
        self.status = QLabel("select or add a rule")
        bar.addWidget(self.status, 3)
        b = QPushButton("Apply")
        b.clicked.connect(self._apply)
        bar.addWidget(b)
        b = QPushButton("Revert form")
        b.clicked.connect(lambda: self._on_select(self.list.currentRow()))
        bar.addWidget(b)
        root.addLayout(bar)
        for w in (self.name, self.video, self.cx, self.cy, self.cz,
                  self.sx, self.sy, self.sz, self.az, self.tol, self.el):
            w.editingFinished.connect(lambda: self._sync_sel())

    # ------------------------------------------------------------- list io
    def rules(self) -> list:
        return list(getattr(self.win.viewport, "triggers", None) or [])

    def reload(self):
        """Re-read the scene's rule list (scene load / external edit)."""
        sel = self.current_uid()
        self.list.clear()
        for r in self.rules():
            on = r.get("on") or {}
            tag = "zone" if on.get("event") == "zone" else on.get("event", "?")
            self.list.addItem(f"{r.get('name') or r.get('uid')}\u2003[{tag}]")
            item = self.list.item(self.list.count() - 1)
            item.setData(Qt.UserRole, r.get("uid"))
        idx = -1
        if sel:
            for i in range(self.list.count()):
                if self.list.item(i).data(Qt.UserRole) == sel:
                    idx = i
                    break
        if idx >= 0:
            self.list.setCurrentRow(idx)
        else:
            self._on_select(-1)

    def current_uid(self):
        item = self.list.currentItem()
        return item.data(Qt.UserRole) if item else None

    def _rule_by_uid(self, uid):
        return next((r for r in self.rules() if r.get("uid") == uid), None)

    def _on_select(self, row: int):
        r = self._rule_by_uid(self.current_uid()) if row >= 0 else None
        self.win.viewport._zone_sel = r.get("uid") if r else None
        self.win.viewport.update()
        if r is None:
            return
        self._loading = True
        on = r.get("on") or {}
        self.name.setText(r.get("name") or "")
        self.enabled.setChecked(bool(r.get("enabled", True)))
        i = self.event.findData(on.get("event", "overlay.closed"))
        self.event.setCurrentIndex(max(i, 0))
        self.video.setText(on.get("video") or "")
        self.once.setChecked(bool(r.get("once")))
        self.cooldown.setValue(int(r.get("cooldown_ms") or 0))
        bb = on.get("bbox") or {}
        lo, hi = bb.get("min"), bb.get("max")
        if lo and hi:
            self.cx.setValue((lo[0] + hi[0]) / 2)
            self.cy.setValue((lo[1] + hi[1]) / 2)
            self.cz.setValue((lo[2] + hi[2]) / 2)
            self.sx.setValue(hi[0] - lo[0])
            self.sy.setValue(hi[1] - lo[1])
            self.sz.setValue(hi[2] - lo[2])
        self.use_facing.setChecked(on.get("facing") is not None)
        f = on.get("facing") or {}
        self.az.setValue(float(f.get("azimuth_deg") or 0.0))
        self.tol.setValue(float(f.get("tolerance_deg") or 30.0))
        self.use_el.setChecked(f.get("elevation_deg") is not None)
        self.el.setValue(float(f.get("elevation_deg") or 0.0))
        self.dwell.setValue(int(on.get("dwell_ms") or 0))
        self.exit_rule.setChecked(bool(on.get("exit")))
        self.actions.setPlainText(json.dumps(r.get("do") or [], indent=1))
        self._loading = False
        self._on_event_choice()
        self.status.setText(f"editing uid {r.get('uid')}")
        self._sync_sel()

    def _on_event_choice(self):
        zone = self.event.currentData() == "zone"
        self.zone_box.setEnabled(zone)
        self.video.setEnabled(self.event.currentData() != "scene.loaded")

    # ------------------------------------------------------------- capture
    def _camera(self):
        return self.win.viewport.camera

    def _forward(self):
        c = self._camera()
        pos = c.position()
        tgt = list(c.target)
        return (tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2])

    def _cap_center(self):
        p = self._camera().position()
        self.cx.setValue(float(p[0]))
        self.cy.setValue(float(p[1]))
        self.cz.setValue(float(p[2]))

    def _cap_facing(self):
        az, el = look_angles(self._forward())
        self.use_facing.setChecked(True)
        self.az.setValue(round(az, 1))
        self.el.setValue(round(el, 1))

    # -------------------------------------------------------------- edits
    def _add_zone(self):
        p = self._camera().position()
        az, el = look_angles(self._forward())
        uid = f"zone{len(self.rules()) + 1}"
        rule = {"uid": uid, "name": uid, "enabled": True,
                "on": {"event": "zone",
                       "bbox": {"min": [p[0] - DEFAULT_SIZE[0] / 2,
                                        p[1] - DEFAULT_SIZE[1] / 2,
                                        p[2] - DEFAULT_SIZE[2] / 2],
                                "max": [p[0] + DEFAULT_SIZE[0] / 2,
                                        p[1] + DEFAULT_SIZE[1] / 2,
                                        p[2] + DEFAULT_SIZE[2] / 2]},
                       "facing": {"azimuth_deg": round(az, 1),
                                  "tolerance_deg": 45.0},
                       "dwell_ms": 300, "exit": False},
                "do": [{"action": "ambient", "file": "", "volume": 0.6,
                        "fade_ms": 1200}],          # legal stop-ambient stub
                "once": False, "cooldown_ms": 0}
        self._store(rule)
        self.reload()
        self.list.setCurrentRow(self.list.count() - 1)
        self.status.setText("new zone captured at the camera — set its "
                            "actions, then Apply")

    def _add_event(self):
        uid = f"rule{len(self.rules()) + 1}"
        self._store({"uid": uid, "name": uid, "enabled": True,
                     "on": {"event": "overlay.closed"},
                     "do": [{"action": "ambient", "file": "",
                             "volume": 0.6, "fade_ms": 1200}],
                     "once": False, "cooldown_ms": 0})
        self.reload()
        self.list.setCurrentRow(self.list.count() - 1)

    def _dup(self):
        r = self._rule_by_uid(self.current_uid())
        if r is None:
            return
        copy = json.loads(json.dumps(r))
        copy["uid"] = copy["uid"] + "-copy"
        copy["name"] = (copy.get("name") or copy["uid"]) + " copy"
        self._store(copy)
        self.reload()

    def _del(self):
        uid = self.current_uid()
        if uid is None:
            return
        self._store_rules([r for r in self.rules() if r.get("uid") != uid])
        self.reload()
        self.status.setText(f"removed rule {uid} (not an undo step — "
                            "scene not re-saved yet)")

    def _collect_raw(self):
        """Current form -> raw rule dict (pre-sanitise). None + reason on
        bad action JSON."""
        on = {"event": self.event.currentData()}
        if on["event"] == "zone":
            c = (self.cx.value(), self.cy.value(), self.cz.value())
            s = (max(0.1, self.sx.value()), max(0.1, self.sy.value()),
                 max(0.1, self.sz.value()))
            on["bbox"] = {"min": [c[i] - s[i] / 2 for i in range(3)],
                          "max": [c[i] + s[i] / 2 for i in range(3)]}
            if self.use_facing.isChecked():
                on["facing"] = {"azimuth_deg": self.az.value(),
                                "tolerance_deg": self.tol.value(),
                                "elevation_deg": (self.el.value() if
                                                  self.use_el.isChecked()
                                                  else None)}
            on["dwell_ms"] = self.dwell.value()
            on["exit"] = self.exit_rule.isChecked()
        else:
            v = self.video.text().strip()
            if v:
                on["video"] = v
        try:
            do = json.loads(self.actions.toPlainText() or "[]")
        except ValueError as ex:
            return None, f"actions JSON: {ex}"
        if not isinstance(do, list):
            return None, "actions must be a JSON list"
        uid = self.current_uid() or f"rule{len(self.rules()) + 1}"
        return {"uid": uid, "name": self.name.text().strip(),
                "enabled": self.enabled.isChecked(), "on": on, "do": do,
                "once": self.once.isChecked(),
                "cooldown_ms": self.cooldown.value()}, None

    def _apply(self):
        raw, err = self._collect_raw()
        if raw is None:
            self.status.setText(err)
            return
        from mindmap.game.triggers import ACTIONS
        bad = [str(a.get("action")) for a in raw["do"]
               if not isinstance(a, dict) or a.get("action") not in ACTIONS]
        clean = norm_triggers([raw])
        if not clean:
            if bad:
                self.status.setText(f"rule rejected: unknown action(s) "
                                    f"{', '.join(bad)} (valid: "
                                    f"{', '.join(ACTIONS)})")
            else:
                self.status.setText("rule rejected: event/zone condition or "
                                    "actions invalid (see schema, §6.20)")
            return
        if len(clean[0]["do"]) < len(raw["do"]):
            kept = ", ".join(a["action"] for a in clean[0]["do"])
            self.status.setText(f"rule rejected: actions dropped in "
                                f"validation — valid ones: {kept or 'none'}")
            return
        rules = [clean[0] if r.get("uid") == raw["uid"] else r
                 for r in self.rules()]
        if not any(r.get("uid") == raw["uid"] for r in rules):
            rules.append(clean[0])
        self._store_rules(rules)
        self.reload()
        self.status.setText(f"rule {raw['uid']} live — SAVE/Ctrl+U to persist")

    # ------------------------------------------------------------ plumbing
    def _store(self, rule):
        self._store_rules(self.rules() + [rule])

    def _store_rules(self, rules):
        rules = norm_triggers(rules)              # sanitise BEFORE the engine
        self.win.viewport.triggers = rules
        self.win.engine.set_rules(rules)      # re-arms firing state
        self.win.viewport.update()

    def _sync_sel(self):
        if not self._loading:
            self.win.viewport.update()       # live box move while editing

    def showEvent(self, e):
        self.win.viewport._zone_edit = True   # forces the preview paint
        super().showEvent(e)

    def changeEvent(self, e):
        # A gizmo drag (or F7) happens OUTSIDE the dialog: re-read the form
        # whenever it regains focus so the spinboxes show the real box (§6.20).
        from PySide6.QtCore import QEvent
        if e.type() == QEvent.ActivationChange and self.isActiveWindow():
            self.reload()
        super().changeEvent(e)

    def closeEvent(self, e):
        self.win.viewport._zone_edit = False
        self.win.viewport._zone_sel = None
        super().closeEvent(e)


class TriggerUIMixin:
    """MainWindow glue: Edit ▸ Scene Triggers… (modeless, one instance)."""

    def act_triggers(self):
        dlg = getattr(self, "_trigger_dlg", None)
        if dlg is None:
            dlg = self._trigger_dlg = TriggerDialog(self)
        dlg.reload()
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

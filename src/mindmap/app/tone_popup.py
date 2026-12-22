"""Tone popup for GLB + splat assets: key 'b' -> TonePopupMixin.act_tone.

Split from app/dialogs.py (500-line module limit). The panel carries FOUR
independent sliders — Brightness (0.10x..4.00x), Gamma (0.50..2.00),
Contrast (0.00..2.00), Saturation (0.00..2.00) — all NEUTRAL at 1.0, so old
scenes (missing keys) render exactly as before. Undo is scoped PER GESTURE:
grabbing a slider opens one edit scope, releasing commits it as one undo step,
and Apply settles any pending drag too — so tone edits are always in the undo
stack, the scope is never left dangling (an open scope would block undo), and
Cancel reverts only the uncommitted gesture. Apply also refreshes the asset
manifest (scene.json); exports bake the tone quad (§6.13).

Where the values render:
  * GLB   — brightness rides the existing box-tint uniform (part_tint);
            gamma/contrast/saturation run in FRAG_TEX over the lit colour via
            one vec4 uniform u_tone (viewport_assets._paint_assets).
  * splat — the whole vec4 is the splat shader's u_tone (splatshaders.py),
            applied to v_col before fog; bundle chunk pseudo-nodes mirror the
            four keys each frame (viewport_splat_bundle._bundle_node).
  * export — build.py ships "tone" per asset; mm-shaders.js FRAG_TEX/FRAG_SPLAT
            + mm-scene.js/mm-splat.js set the same uniform (viewer parity).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QSignalBlocker
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QPushButton, QSlider,
                               QVBoxLayout, QWidget)

from mindmap.app.dialogs import BTN_QSS, PANEL_BG
from mindmap.entities import AssetEntity, tone_vec

# (label, key, lo, hi) — tick = value x100, neutral 100 everywhere
TONE_SLIDERS = (("Brightness", "brightness", 10, 400),
                ("Gamma", "gamma", 50, 200),
                ("Contrast", "contrast", 0, 200),
                ("Saturation", "saturation", 0, 200))


class TonePanel(QWidget):
    """Sliding left panel: four tone sliders + Apply/Cancel.

    on_change(dict) fires live with the FULL current tone state while a slider
    is dragged. Each slider's press/release are reported via on_press /
    on_release(dict) so the glue can make every completed gesture its own
    undo step (open the edit scope on press, commit it on release).
    Apply/Cancel receive the same snapshot shape."""

    def __init__(self, on_apply, on_cancel, on_change=None,
                 on_press=None, on_release=None, parent=None):
        super().__init__(parent, Qt.Widget)
        self.on_apply, self.on_cancel, self.on_change = on_apply, on_cancel, on_change
        self.on_press, self.on_release = on_press, on_release
        self.sliders, self.vals = {}, {}
        self.setStyleSheet(PANEL_BG)
        lay = QVBoxLayout(self)
        for title, key, lo, hi in TONE_SLIDERS:
            lay.addWidget(QLabel(title))
            row = QHBoxLayout()
            sl = QSlider(Qt.Horizontal)
            sl.setObjectName(key)             # stable hook for tests/QSS
            sl.setRange(lo, hi)
            sl.setValue(100)
            lab = QLabel("1.00")
            sl.valueChanged.connect(lambda v, k=key: self._on_slider(k, v))
            sl.sliderPressed.connect(lambda: self.on_press and self.on_press())
            sl.sliderReleased.connect(lambda: self.on_release
                                       and self.on_release(self.snapshot()))
            row.addWidget(sl, 1)
            row.addWidget(lab)
            lay.addLayout(row)
            self.sliders[key] = sl
            self.vals[key] = lab
        row = QHBoxLayout()
        for name, fn in (("apply", lambda: self.on_apply(self.snapshot())),
                         ("cancel", on_cancel)):
            btn = QPushButton(name.capitalize())
            btn.setObjectName(name)
            btn.setStyleSheet(BTN_QSS)
            btn.clicked.connect(fn)
            row.addWidget(btn)
        lay.addLayout(row)

    def set_tone(self, tone):
        """Load a (brightness, gamma, contrast, saturation) tuple silently."""
        for v, (_, key, _, _) in zip(tone, TONE_SLIDERS):
            with QSignalBlocker(self.sliders[key]):
                self.sliders[key].setValue(int(round(max(0.0, v) * 100)))
            self.vals[key].setText(f"{self.sliders[key].value() / 100.0:.2f}")

    def _on_slider(self, key, v):
        self.vals[key].setText(f"{v / 100.0:.2f}")
        if self.on_change is not None:
            self.on_change(self.snapshot())   # live preview, panel stays open

    def snapshot(self) -> dict:
        return {key: self.sliders[key].value() / 100.0
                for _, key, _, _ in TONE_SLIDERS}


class TonePopupMixin:
    """MainWindow glue for the Tone popup. Relies on the same window members
    the colour popup uses (viewport / keymap / _slide / _close_popups /
    _open_edit / _close_edit / set_status) plus ``tone_panel``."""

    def _tone_target(self):
        vp = self.viewport
        sel = vp._sel
        if sel.get("kind") == "asset" and sel.get("obj") is not None:
            return sel["obj"]                 # the STORED node dict
        return None

    def act_tone(self):
        t = self._tone_target()
        if t is None:
            self.set_status("tone needs a GLB/splat asset selection (c edits "
                            "topic colours instead)")
            return
        self._tone_backup = self._tone_committed = tone_vec(t)
        self.tone_panel.set_tone(self._tone_backup)
        self._popup_open = True
        self.keymap.state["show_text_popup"] = True
        self._slide(self.tone_panel, 33, 66)

    def _write_tone(self, t, tone):
        AssetEntity.of(t).set_tone(**tone)

    def on_tone_press(self):
        """A slider grab opens ONE undo scope, snapshotted while the entity
        still holds the pre-drag tone — so this gesture alone can be reverted."""
        t = self._tone_target()
        if t is not None:
            self._tone_backup = tone_vec(t)
        self._open_edit()

    def on_tone_change(self, tone):
        """Live viewport preview while scrubbing a slider (uniform-only: no
        geometry rebuild, no re-sort, no manifest churn yet). A keyboard nudge
        reaches this without press/release, so ensure a scope is open."""
        t = self._tone_target()
        if t is not None:
            self._open_edit()
            self._write_tone(t, tone)
        self.viewport.update()

    def _tone_settle(self, tone):
        """Commit whatever the entity holds as ONE undo step and close the
        gesture scope (idempotent; nothing pushed when the tone did not move).
        Leaving the scope CLOSED when idle is what stops undo from being
        blocked or leaking when the popup is dismissed without Apply."""
        t = self._tone_target()
        if t is not None:
            self._write_tone(t, tone)
            vp = self.viewport
            vp.asset_manifest = vp.nodes_to_manifest()
        if self._edit_open:
            self._close_edit(True)
        if t is not None:
            self._tone_committed = self._tone_backup = tone_vec(t)

    def on_tone_release(self, tone):
        """Mouse released: the gesture is a done, undoable edit step."""
        self._tone_settle(tone)

    def on_tone_apply(self, tone):
        t = self._tone_target()
        self._tone_settle(tone)
        self._close_popups()
        if t is not None:
            self.set_status("tone applied " + " ".join(
                f"{k}={v:.2f}" for k, v in tone.items())
                + " (one undo step per drag; saved + exported)")
        else:
            self.set_status("nothing selected — tone not applied")

    def on_tone_cancel(self):
        t = self._tone_target()
        backup = getattr(self, "_tone_backup", None)
        if t is not None and backup is not None:
            self._write_tone(t, dict(zip(("brightness", "gamma", "contrast",
                                          "saturation"), backup)))
            vp = self.viewport
            vp.asset_manifest = vp.nodes_to_manifest()
        self._close_popups()
        self._close_edit(False)
        self.set_status("tone changes reverted")

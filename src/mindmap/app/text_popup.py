"""Text-popup glue for MainWindow: the 'T' label editor for topics + GLB assets.

Split out of app/window.py to keep each module focused (and under the 500-line
convention). ``MainWindow`` composes ``TextPopupMixin``; the methods rely only on
attributes the window already owns (``viewport`` / ``text_panel`` / ``keymap`` /
``_slide`` / ``_close_popups`` / ``_color_target`` / ``set_status``).

Baked-absolute model (shared by topics and assets via ``SceneEntity``):
  * the entity stores the absolute transform — ``text_size`` / ``text_offset`` /
    ``text_rotation`` — and that is exactly what the codec writes to scene.json;
  * the popup sliders are a per-drag DELTA on top of that base; ``on_change``
    previews ``base ∘ delta`` by writing the effective absolute onto the live
    entity WITHOUT persisting;
  * **Apply** folds (``on_apply``) → persists the effective absolute (asset
    manifest refresh) and re-bases; **Commit** (Ctrl+Enter) also persists + sets
    the text; **Esc** reverts the entity to ``_text_backup`` (the value at open /
    last Apply). So you can grow font size past one slider sweep by applying
    repeatedly, and the size never bakes as a relative value.

Size/offset/rotation only touch ``text_transform`` — never the text mesh
geometry — so a live preview is a cheap repaint with no rebuild and no GL churn
(D24).
"""

from __future__ import annotations

from mindmap.entities import (read_text_offset, read_text_rotation, read_text_size,
                              write_text_offset, write_text_rotation, write_text_size)


class TextPopupMixin:
    # ---------------------------------------------------------------- open/edit
    def _read_text_state(self, t):
        return {"text_size": read_text_size(t),
                "text_offset": list(read_text_offset(t)),
                "text_rotation": list(read_text_rotation(t))}

    def _apply_text_state(self, t, state):
        """Write the effective absolute transform onto a stored entity dict."""
        write_text_size(t, state.get("text_size"))
        write_text_offset(t, state.get("text_offset"))
        write_text_rotation(t, state.get("text_rotation"))

    def act_text(self):
        self._popup_open = True
        self.keymap.state["show_text_popup"] = True
        self._open_edit()              # undo baseline = state at popup open
        self._slide(self.text_panel, *self.panel_open("text"))   # show-then-focus:
        t = self._color_target()      # begin() on a visible panel edits its label
        base = self._read_text_state(t) if t is not None else {
            "text_size": 1.0, "text_offset": [0.0, 0.0, 0.0],
            "text_rotation": [0.0, 0.0, 0.0]}
        self._text_backup = base             # Esc reverts live previews to this
        self.text_panel.begin(self._color_target_message(), base["text_size"],
                              base["text_offset"], base["text_rotation"])

    def on_text_change(self, state):
        """Live viewport preview while a slider is dragged (colour-popup style).
        Writes the effective absolute onto the entity but does NOT persist or
        touch the backup, so Esc still reverts an un-applied scrub."""
        t = self._color_target()
        if t is not None:
            self._apply_text_state(t, state)
        self.viewport.update()

    def _persist_asset_text(self):
        vp = self.viewport
        if vp._sel.get("kind") == "asset" and vp._sel.get("obj") is not None:
            vp.asset_manifest = vp.nodes_to_manifest()

    def on_text_apply(self, state):
        """Bake button: commit the effective absolute into the stored entity +
        manifest, re-base, and update the revert point (popup stays open)."""
        t = self._color_target()
        if t is not None:
            self._apply_text_state(t, state)
            self._text_backup = self._read_text_state(t)
            self._persist_asset_text()
        self._rebase_edit()            # this Apply = one undo step; re-base scope
        self.viewport.update()

    def on_text_commit(self, value, state=None):
        if value is None:  # Esc: close and revert any un-applied live preview
            self._revert_text_preview()
            self._close_popups()
            self._close_edit(False)    # preview reverted -> nothing to record
            return
        state = state or {}
        self._close_popups()
        self._commit_text_and_transform(value, state)
        self._close_edit(True)         # whole gesture (incl. §7.8 delete+add) = 1 step

    def _revert_text_preview(self):
        t = self._color_target()
        backup = getattr(self, "_text_backup", None)
        if t is not None and backup is not None:
            self._apply_text_state(t, backup)
            self._persist_asset_text()

    def _commit_text_and_transform(self, value, state):
        sel = self.viewport._sel
        if sel["kind"] == "asset" and sel["obj"] is not None:
            # Phase 13: 't' sets / edits the asset's text label (it inherits the
            # topic text behaviour through SceneEntity).
            self.viewport.annotate_asset(
                sel["obj"], message=value,
                text_size=state.get("text_size"),
                text_offset=state.get("text_offset"),
                text_rotation=state.get("text_rotation"))
            name = sel["obj"].get("name", "asset")
            self.set_status(f"text edited on {name}: {value[:24]}{self._state_note(state)}")
        elif sel["kind"] == "topic" and sel["obj"] is not None:
            self.viewport.set_message(sel["uid"], value)   # editText path (rebuilds 3D text)
            self._apply_text_state(sel["obj"], state)
            self._text_backup = self._read_text_state(sel["obj"])
            self.viewport.update()
            self.set_status(f"text edited on {sel['uid']}: {value[:24]}{self._state_note(state)}")
        elif sel["kind"] == "filler" and sel["obj"] is not None:
            # addTopicByKeyboard (spec §7.8): remove the selected FILLER cube,
            # then spawn a topic with a random color at that cube's position + 20y.
            # (Topics are now deletable too, so scope this to a filler explicitly.)
            prev = dict(sel["obj"])
            self.viewport.delete_selected()               # removes the filler cube
            import random
            rgb = (random.random(), random.random(), random.random())
            nt = self.viewport.add_topic(value, rgb, True)
            self._apply_text_state(nt, state)             # shared SceneEntity
            oy = prev.get("_box_y", 0.0)
            nt["pos"] = [prev["pos"][0], prev["pos"][1] + oy + 20.0, prev["pos"][2]]
            self.viewport._rebuild_dynamic()
            self.viewport.update()
            self.set_status(f"created topic {nt['uid']} at removed cube (§7.8){self._state_note(state)}")
        else:
            import random
            rgb = (random.random(), random.random(), random.random())
            nt = self.viewport.add_topic(value, rgb, True)
            self._apply_text_state(nt, state)
            self.set_status(f"created topic {nt['uid']} (nothing was selected){self._state_note(state)}")

    def _state_note(self, state):
        bits = []
        size = state.get("text_size")
        if size is not None and abs(size - 1.0) > 1e-3:
            bits.append(f"size {size:.2f}x")
        off = state.get("text_offset")
        if off and any(abs(v) > 0.5 for v in off):
            bits.append("offset ({:.0f},{:.0f},{:.0f})".format(*off))
        rot = state.get("text_rotation")
        if rot and any(abs(v) > 1e-3 for v in rot):
            import math
            bits.append("rot ({:.0f},{:.0f},{:.0f})".format(*[math.degrees(v) for v in rot]))
        return (" · " + " · ".join(bits)) if bits else ""

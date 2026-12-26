"""Color-popup glue for MainWindow: the 'C' Light/Text/Box colour editor.

Split out of app/window.py to keep each module focused (and under the 500-line
convention — the same reason text_popup.py exists). ``MainWindow`` composes
``ColorPopupMixin``; the methods rely only on attributes the window already
owns (``viewport`` / ``color_panel`` / ``keymap`` / ``_slide`` /
``_close_popups`` / ``_open_edit`` / ``_close_edit`` / ``_popup_open`` /
``_color_backup`` / ``set_status``).

Model (spec §3.5): the panel has THREE independent component rows (Light /
Text / Box); ``on_color_change`` live-previews a row by writing its override
onto the entity, ``on_color_apply`` persists all three and lets the popup's
undo scope close as one step, and ``on_color_cancel`` restores the exact
``_color_backup`` taken at open. A topic OR a GLB asset is edited identically
through ``_color_target`` (returns the STORED dict so edits persist into
save_state()). For ASSETS the Box row is hidden (assets have no box — their
tone lives in the separate Tone popup, ``b`` / app/tone_popup.py).
"""

from __future__ import annotations

from mindmap.io.scene_json import (COLOR_KINDS, as_rgb01, component_colors,
                                   rgb01_to_hex, set_component_color)


class ColorPopupMixin:
    # ------------------------------------------------------------- target
    def _color_target(self):
        """The dict whose Light/Text/Box colours the popup edits — a topic OR, in
        Phase 13, a GLB asset. Returns the STORED object (never a copy) so edits
        persist into save_state()."""
        vp = self.viewport
        sel = vp._sel
        if sel.get("kind") == "asset" and sel.get("obj") is not None:
            return sel["obj"]
        return vp._topic(vp.selected_uid)

    def _color_target_message(self):
        sel = self.viewport._sel
        obj = sel.get("obj")
        if sel.get("kind") in ("topic", "asset") and obj is not None:
            return obj.get("message", "") or ""
        return ""

    # ---------------------------------------------------------------- open
    def act_color(self):
        t = self._color_target()
        if not t:
            return
        # Cancel restores exactly this state (spec §3.5), so snapshot before the
        # live previews start writing overrides. Same snapshot moment opens the
        # undo scope, so previews+Apply form one step and Cancel records nothing.
        self._open_edit()
        is_asset = self.viewport._sel.get("kind") == "asset"
        self._color_backup = (list(as_rgb01(t["color"])),
                              dict(t.get("overrides") or {}))
        self.color_panel.set_mode("asset" if is_asset else "color")
        self.color_panel.set_colors(component_colors(t))
        self._popup_open = True
        self.keymap.state["show_text_popup"] = True
        self._slide(self.color_panel, *self.panel_open("color"))

    # --------------------------------------------------------------- apply
    def _apply_colors(self, t: dict, colors: dict):
        for kind in COLOR_KINDS:
            c = colors.get(kind)
            if c is not None:
                set_component_color(t, kind, c)      # QColor / rgb01 / '#rrggbb'

    def on_color_change(self, kind, color):
        """Live material preview while picking (web handleColor(hex, which))."""
        t = self._color_target()
        if t is not None:
            set_component_color(t, kind, color)
            self.viewport.update()

    def on_color_apply(self, colors: dict):
        t = self._color_target()
        if t:
            self._apply_colors(t, colors)
            self.viewport.asset_manifest = self.viewport.nodes_to_manifest() \
                if self.viewport._sel.get("kind") == "asset" else self.viewport.asset_manifest
            self.viewport.update()      # colours are per-frame uniforms: no
                                        # geometry rebuild (see D24 guard there)
        self._close_popups()
        if t:
            self.set_status("colors applied " + " ".join(
                f"{k}={rgb01_to_hex(as_rgb01(colors[k]))}" for k in COLOR_KINDS
                if k in colors) + " (overrides recorded in save)")
        else:
            self.set_status("nothing selected — colors not applied")
        self._close_edit(True)

    def on_color_cancel(self):
        t = self._color_target()
        if t is not None and self._color_backup is not None:
            t["color"], t["overrides"] = self._color_backup[0], self._color_backup[1]
        self._close_popups()
        self._close_edit(False)
        self.set_status("color changes reverted")

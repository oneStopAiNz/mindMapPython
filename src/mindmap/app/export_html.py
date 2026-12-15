"""Export ▸ HTML Viewer — MainWindow glue around mindmap.htmlexport.

File ▸ "Export HTML Viewer…" (Ctrl+Shift+H): pick a destination .html, then
the LIVE viewport (unsaved edits, glitch topics, moved assets, SAO / helper /
pan state) is packed into a single self-sustaining file together with the
whole 'o' sub-scene graph. The viewer is read-only navigation: o, f, mouse
camera, Alt+Left/Home/Right — no buttons, no edit surfaces, no network.
"""

from __future__ import annotations

from pathlib import Path

from mindmap.htmlexport import export_viewport_html, stats_report


class ExportHtmlMixin:
    """MainWindow helper; needs self.viewport, self.scene_path, self.set_status."""

    def act_export_html(self, path=None, mode="inline"):
        """``path=None`` runs the save dialog (menu entry); the CLI passes the
        path directly. mode="split" also writes a <name>.bin sidecar."""
        from PySide6.QtWidgets import QFileDialog

        vp = self.viewport
        scene_path = getattr(self, "scene_path", None)
        if not path:
            stem = Path(scene_path).stem if scene_path else "scene"
            start = str(Path(scene_path).with_name(stem + ".html")
                        if scene_path else Path.cwd() / f"{stem}.html")
            path, _ = QFileDialog.getSaveFileName(
                self, "Export HTML viewer", start, "HTML (*.html)")
            if not path:
                self.set_status("html export cancelled")
                return None
        # Make sure every queued GLB and splat is parsed so no model is skipped.
        vp._asset_pump(budget=100000)
        for _ in range(64):                    # drain the splat decoders
            vp._splat_pump(budget=32 << 20)
            if not getattr(vp, "_splat_queue", []) and \
                    not getattr(vp, "_splat_decoders", {}):
                break
        self.set_status("exporting HTML viewer…")

        def progress(msg):
            self.set_status(msg)

        try:
            report = export_viewport_html(path, vp, scene_path=scene_path,
                                          mode=mode, log=progress)
        except Exception as ex:                       # surface, never crash
            self.set_status(f"html export failed: {ex}")
            return None
        msg = f"html viewer -> {Path(path).name} — {stats_report(report)}"
        if report.get("warnings"):
            msg += f"; re-seeded {len(report['warnings'])} missing sub-scene(s)"
        self.set_status(msg)
        return report

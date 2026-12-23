"""imagePlane entity — a Maya-style backdrop plane parented to the render camera.

The workflow (2026-12-23): an F9 snapshot PNG is edited with an image model
(nano banana) and loaded as the scene's image plane so GLB assets can be lined
up against the edited pixels while the camera sits at the snapshot pose.

Maya parents the imagePlane to the camera node so it always fills the camera
frame; the snapshot replay (app/video_overlay.py) shows its video as a
screen-locked full-bleed quad in the post chain. Both descriptions are the
SAME geometry, so the plane is implemented as that pass: the identical
VERT_OVERLAY/FRAG_OVERLAY full-screen quad, painted from the post chain just
BEFORE the overlay hook — pixel-exact "fits how the video overlay would play",
always glued to the camera (child semantics), never occluded by post-fx
(fog/SAO/glitch cannot touch it), and included in F9 grabs exactly like the
replay is.

Deliberate v1 choices:
  * ONE plane at a time — self.image_plane is a record dict (or None); loading
    another PNG replaces it with a FRESH uid, which forces the texture reload;
  * NOT pickable: the record lives outside asset_nodes, so viewport pick(),
    gizmo, duplicate and focus ignore it by construction. The only selection
    path is its outliner row under the "Camera" group
    (PickMixin._select_at kind "plane" -> _sel.obj stays None => no gizmo);
  * pixels are decoded at PAINT time only (D24: the GL context is current there).
    The texture is cached per uid — a uid change releases the old one right in
    paint (never deferred to an event handler), and an unreadable file warns
    ONCE (self._plane_failed) instead of re-decoding every frame;
  * scene persistence rides the additive "image_plane" key (io/scene_json.
    norm_plane); undo covers add / opacity / visible / delete through
    HistoryMixin's plane snapshot.
"""

from __future__ import annotations

import uuid
from pathlib import Path

import moderngl
import numpy as np

from mindmap.app.history import record_edit
from mindmap.io.scene_json import PLANE_OPACITY_DEFAULT, norm_plane


class ImagePlaneMixin:
    """Viewport side of the imagePlane entity; mixed into Viewport.
    Needs self.update, self.on_status, self.camera and — lazily — self.ctx
    (GL). self.scene_dir may be "". Attributes are initialised lazily
    (_plane_init) so bare mixin stubs need no constructor."""

    image_plane = None            # record dict | None (class default)

    # ------------------------------------------------------------- record paths
    def plane_source(self, rec) -> str:
        """Stored 'file' -> openable path. Same contract as
        AssetMixin._asset_source: absolute / cwd-relative paths load as-is,
        scene-relative ones fall back to the opened scene's folder."""
        f = str(rec.get("file") or "")
        p = Path(f)
        if p.is_absolute() or p.exists():
            return f
        scene_dir = getattr(self, "scene_dir", "") or ""
        if scene_dir:
            cand = Path(scene_dir) / f
            if cand.exists():
                return str(cand)
        return f

    def _plane_store_path(self, path) -> str:
        """Chosen on-disk path -> the posix string persisted in the record:
        scene-relative when the PNG lives under the scene folder (documents/
        assets convention), absolute posix otherwise."""
        p = Path(str(path))
        scene_dir = getattr(self, "scene_dir", "") or ""
        if scene_dir:
            try:
                return p.resolve().relative_to(Path(scene_dir).resolve()).as_posix()
            except ValueError:
                pass
        return str(p).replace("\\", "/")

    # ------------------------------------------------------------------ model api
    @record_edit
    def add_image_plane(self, path, opacity=None, visible=True):
        """Create — REPLACE, v1 keeps a single plane — the scene's imagePlane
        from a PNG/image file. Header-decodes for the pixel size; the RGBA
        upload happens in paint. Returns the record, None on a broken file
        (the status line reports it)."""
        from PIL import Image
        p = Path(str(path))
        try:
            with Image.open(str(p)) as img:
                w, h = img.width, img.height
        except Exception as ex:
            self.on_status(f"image plane: cannot read {p.name}: {ex}")
            return None
        rec = norm_plane({"uid": str(uuid.uuid4()), "name": p.name,
                          "file": self._plane_store_path(p),
                          "opacity": (PLANE_OPACITY_DEFAULT if opacity is None
                                      else float(opacity)),
                          "visible": bool(visible), "w": int(w), "h": int(h)})
        if rec is None:                         # norm_plane guard (no file)
            self.on_status(f"image plane: {p.name} is not usable as a plane")
            return None
        self.image_plane = rec
        self.update()
        return rec

    @record_edit
    def set_plane_opacity(self, value) -> float | None:
        """Adjustable plane alpha 0..1 (undoable; the manager dialog live-previews
        by writing the record inside one edit scope instead)."""
        rec = self.image_plane
        if rec is None:
            return None
        try:
            rec["opacity"] = max(0.0, min(1.0, float(value)))
        except (TypeError, ValueError):
            return rec["opacity"]
        self.update()
        return rec["opacity"]

    @record_edit
    def set_plane_visible(self, on) -> bool | None:
        rec = self.image_plane
        if rec is None:
            return None
        rec["visible"] = bool(on)
        self.update()
        return rec["visible"]

    @record_edit
    def delete_image_plane(self):
        """Remove the plane (outliner Del / manager Remove button). Returns
        ("plane", name) for the window's status formatting, None when absent."""
        rec = self.image_plane
        if rec is None:
            return None
        self.image_plane = None
        s = getattr(self, "_sel", None) or {}
        if s.get("kind") == "plane":
            self._set_selection(None, None, None, None)
        if getattr(self, "nodes_selected", None):
            self.nodes_selected = [x for x in self.nodes_selected
                                   if not (isinstance(x, tuple) and len(x) == 2
                                           and x[0] == "plane")]
        self.update()
        return ("plane", rec.get("name") or "image plane")

    def set_plane_state(self, rec):
        """Scene-load hook (ActionsMixin.iter_load_state): apply the decoded
        record (or None). No undo scope — a load resets history anyway."""
        self.image_plane = norm_plane(rec)
        self.update()

    # ------------------------------------------------------------------- gl pass
    def _plane_init(self):
        if getattr(self, "_plane_tex_state", None) is None:
            self._plane_tex_state = (None, None)   # (uid, texture | None)
            self._plane_prog = self._plane_vao = None
            self._plane_failed = None              # uid whose file failed once

    @staticmethod
    def _plane_release(tex):
        """Textures are only ever dropped FROM _paint_planes (context current,
        D24), so a direct release is safe here."""
        try:
            tex.release()
        except Exception:
            pass

    def _plane_program(self, ctx):
        if self._plane_prog is None:
            from mindmap.app.overlay_session import FRAG_OVERLAY, VERT_OVERLAY
            self._plane_prog = ctx.program(vertex_shader=VERT_OVERLAY,
                                           fragment_shader=FRAG_OVERLAY)
            quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
            self._plane_vao = ctx.vertex_array(
                self._plane_prog, [(quad, "2f", "in_xy")])

    def _plane_texture(self, ctx, rec):
        """Live-record texture, decoded once per uid. A uid change releases the
        old texture (we are inside paint, D24-safe); a failed file is remembered
        so paint does not re-read it every frame."""
        uid = str(rec.get("uid") or "")
        cur_uid, tex = self._plane_tex_state
        if cur_uid == uid:
            return tex
        if tex is not None:
            self._plane_release(tex)
            tex = None
        if uid and uid != self._plane_failed:
            try:
                from mindmap.app.snapshot import load_rgba
                w, h, data = load_rgba(self.plane_source(rec))
                tex = ctx.texture((w, h), 4, data)
                tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
                tex.repeat_x = tex.repeat_y = False
            except Exception as ex:
                self._plane_failed = uid
                self.on_status(f"image plane: {rec.get('name', 'plane')} "
                               f"failed to load ({ex})")
        self._plane_tex_state = (uid, tex)
        return tex

    def _paint_planes(self, ctx, w: int, h: int) -> None:
        """Post-chain hook (viewport_postfx calls it right before the video
        overlay, so a running replay covers the plane). Mirrors
        SnapshotOverlay.paint exactly: depth off, SRC_ALPHA blend, flip-V in
        the shared FRAG_OVERLAY, edge-to-edge quad."""
        self._plane_init()
        rec = self.image_plane
        if rec is None:
            _uid, tex = self._plane_tex_state
            if tex is not None:
                self._plane_release(tex)
            self._plane_tex_state = (None, None)
            return
        if not rec.get("visible", True):
            return
        try:
            alpha = float(rec.get("opacity", PLANE_OPACITY_DEFAULT))
        except (TypeError, ValueError):
            alpha = PLANE_OPACITY_DEFAULT
        if alpha <= 0.0:
            return
        tex = self._plane_texture(ctx, rec)
        if tex is None:
            return
        self._plane_program(ctx)
        self._plane_prog["uTex"].value = 0
        self._plane_prog["uAlpha"].value = alpha
        ctx.disable(moderngl.DEPTH_TEST)
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        tex.use(0)
        self._plane_vao.render(moderngl.TRIANGLES)
        ctx.disable(moderngl.BLEND)
        ctx.enable(moderngl.DEPTH_TEST)

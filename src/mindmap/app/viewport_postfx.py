"""Offscreen render targets and the post chain (Phase 9 SAO + present).

Split out of app/viewport.py; composed into Viewport. Owns the FBO lifecycle
(_ensure_rt), the SAO mask -> blur V -> blur H -> composite passes, the
present blit into Qt's framebuffer, the pending frame-grab and the Phase-12
perf accounting — all of which read the same RT set, so they stay together.
"""

from __future__ import annotations

import moderngl
import numpy as np

from mindmap.render.matrix import mb
from mindmap.spec_constants import WORLD


class PostFxMixin:
    """Viewport render targets + post chain; needs self.p_sao/_vblur/_hblur/_comp."""

    def _ensure_rt(self, w: int, h: int):
        """Explicit render-target FBO. We render OFFSCREEN then blit into whatever
        framebuffer Qt bound for the widget, so screen + grab read the SAME buffer
        (QOpenGLWidget's internal FBOs are not reliably readable in-paint on all
        drivers; the standalone diag proved the scene code itself is correct)."""
        if getattr(self, "_rt_size", None) == (w, h):
            return
        for attr in ("_rt_fbo", "_rt_tex", "_rt_cov_tex", "_rt_cov_clear",
                     "_rt_depth_tex", "_sao_rt", "_sao_tex",
                     "_blur_rt", "_blur_tex", "_final_rt", "_final_tex",
                     "_sel_mask_tex", "_sel_mask_rt"):
            obj = getattr(self, attr, None)
            if obj is not None:
                try:
                    obj.release()
                except Exception:
                    pass
        ctx = self.ctx
        self._rt_tex = ctx.texture((w, h), 4)
        # attachment 1: splat coverage (R = accumulated splat alpha, "is a
        # splat the visible surface here"). Must be an UNORM (dtype "f1") or
        # float target — moderngl's dtype "u1" is an INTEGER texture that
        # samples as 0 through sampler2D, silently disabling the composite's
        # AO-fade (the bug this avoids). Opaque passes declare only `out frag`
        # (location 0) so this channel stays exactly where the per-frame clear
        # left it until the splat pass blends into it.
        self._rt_cov_tex = ctx.texture((w, h), 1, dtype="f1")
        self._rt_cov_clear = ctx.framebuffer(color_attachments=[self._rt_cov_tex])
        self._rt_depth_tex = ctx.depth_texture((w, h))
        self._rt_fbo = ctx.framebuffer(color_attachments=[self._rt_tex,
                                                         self._rt_cov_tex],
                                       depth_attachment=self._rt_depth_tex)
        self._sao_tex = ctx.texture((w, h), 4)
        self._sao_rt = ctx.framebuffer(color_attachments=[self._sao_tex])
        self._blur_tex = ctx.texture((w, h), 4)
        self._blur_rt = ctx.framebuffer(color_attachments=[self._blur_tex])
        self._final_tex = ctx.texture((w, h), 4)
        self._final_rt = ctx.framebuffer(color_attachments=[self._final_tex])
        # selection silhouette mask (R = active pick, G = additional picks) —
        # no depth attachment: the mask pass ignores scene depth, and the two
        # channels keep the picks separate.
        # CLAMP wrap: the stroke pass samples the mask at +-stroke-width
        # offsets; with the default REPEAT wrap, a silhouette near one
        # viewport edge smears its dilation ring onto the opposite edge
        # (visible as a yellow line hugging the frame).
        self._sel_mask_tex = ctx.texture((w, h), 2)
        self._sel_mask_tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self._sel_mask_tex.repeat_x = False
        self._sel_mask_tex.repeat_y = False
        self._sel_mask_rt = ctx.framebuffer(color_attachments=[self._sel_mask_tex])
        self._rt_size = (w, h)

    def _paint_post(self, ctx, w, h, proj, qt_fb, t0):
        """Post chain (Phase 9): SAO mask -> blur V -> blur H -> composite."""
        import time as _t
        ctx.disable(moderngl.DEPTH_TEST)
        if self.sao_enabled:
            self._sao_rt.use()
            ctx.clear(1.0, 1.0, 1.0, 1.0)
            self._rt_depth_tex.use(0)
            self.p_sao["uProj"].write(mb(proj))
            self.p_sao["uInvProj"].write(mb(np.linalg.inv(proj).astype("f4")))
            self.p_sao["uNear"].value = self.camera.near
            self.p_sao["uFar"].value = self.camera.far
            self.p_sao["uSize"].value = (w, h)
            self.p_sao["uScale"].value = WORLD.sao["saoScale"]
            self.p_sao["uIntensity"].value = WORLD.sao["saoIntensity"]
            self.p_sao["uBias"].value = WORLD.sao["saoBias"]
            self.p_sao["uKernelRadius"].value = WORLD.sao["saoKernelRadius"]
            self._quad_vaos[id(self.p_sao)].render(moderngl.TRIANGLES)

            cutoff = 0.01 * (self.camera.far - self.camera.near)   # saoBlurDepthCutoff
            for prog, src_tex, dst_rt in ((self.p_vblur, self._sao_tex, self._blur_rt),
                                          (self.p_hblur, self._blur_tex, self._sao_rt)):
                dst_rt.use()
                ctx.clear(1.0, 1.0, 1.0, 1.0)
                src_tex.use(0)
                self._rt_depth_tex.use(1)
                prog["uSize"].value = (w, h)
                prog["uNear"].value = self.camera.near
                prog["uFar"].value = self.camera.far
                prog["uDepthCutoff"].value = cutoff
                self._quad_vaos[id(prog)].render(moderngl.TRIANGLES)

        # composite into the scratch target (not final): the selection-stroke
        # pass below reads it plus the silhouette mask and writes _final_rt
        self._blur_rt.use()
        ctx.clear(0.0, 0.0, 0.0, 1.0)
        self._rt_tex.use(0)
        self._sao_tex.use(1)
        self._rt_cov_tex.use(2)
        self.p_comp["uUseMask"].value = 1.0 if self.sao_enabled else 0.0
        self._quad_vaos[id(self.p_comp)].render(moderngl.TRIANGLES)

        self._final_rt.use()
        self._blur_tex.use(0)
        self._sel_mask_tex.use(1)
        self._quad_vaos[id(self.p_seloutline)].render(moderngl.TRIANGLES)
        ctx.enable(moderngl.DEPTH_TEST)

        # image planes (app/image_plane.py §6.19) under the replay: the same
        # screen-locked pass, so a playing snapshot video covers the plane and
        # grabs capture it
        ph = getattr(self, "_paint_planes", None)
        if ph is not None:
            ph(ctx, w, h)

        # snapshot/video overlay playback (app/video_overlay.py) on top of the
        # final buffer, so screen AND the grab below see exactly the same frame
        hook = getattr(self, "_paint_overlay", None)
        if hook is not None:
            hook(ctx, w, h)

        # LOD budget OSD (\ key, app/viewport_lod_osd.py): topmost, screen-locked,
        # so frame grabs capture the numbers beside the very hole they explain
        osd = getattr(self, "_paint_lod_osd", None)
        if osd is not None:
            osd(ctx, w, h)

        # present: blit final -> Qt's bound framebuffer
        ctx.copy_framebuffer(qt_fb, self._final_rt)

        # pending frame grab (CI smoke / golden harness / F9 snapshot) — reads
        # the final buffer, i.e. exactly what was blitted to screen this frame
        grab = getattr(self, "_grab", None)
        if grab:
            path, on_done, meta = grab
            self._grab = None
            try:
                data = self._final_tex.read()
                arr = np.frombuffer(data, np.uint8).reshape(h, w, 4)[::-1]
                if meta:
                    from mindmap.app import snapshot as _snap
                    meta = dict(meta)
                    meta.update(width=w, height=h,
                                device_pixel_ratio=float(self.devicePixelRatio()))
                    ok = _snap.save_rgba_png(
                        path, np.ascontiguousarray(arr).tobytes(), w, h, meta)
                else:
                    from PySide6.QtGui import QImage
                    img = QImage(arr.tobytes(), w, h, 4 * w,
                                 QImage.Format_RGBA8888).copy()
                    ok = img.save(path, "PNG")
            except Exception as ex:
                print(f"[grab] {ex}")
                ok = False
            if on_done:
                on_done(path, ok)

        # perf accounting (Phase 12 CI gate): run N frames, then report + quit
        if self.perf_frames:
            self._perf_count += 1
            self._perf_ms += (_t.perf_counter() - t0) * 1000.0
            if self._perf_count >= self.perf_frames:
                stats = dict(self.asset_stats)
                stats.update(cache=self._asset_gpu.stats(),
                             splat_cache=self._splat_gpu.stats(),
                             frame_ms_avg=round(self._perf_ms / self._perf_count, 3),
                             frames=self._perf_count,
                             visible_nodes=len(self.asset_nodes))
                if self.on_perf:
                    self.on_perf(stats)
                self.perf_frames = 0

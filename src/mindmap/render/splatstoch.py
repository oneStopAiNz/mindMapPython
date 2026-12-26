"""Experimental stochastic splat renderer (P6, redesignSplatRender.md).

Opt-in (``splat.stochastic`` / ``MINDMAP_SPLAT_STOCH=1``); the shipped sorted
path is the reference and is untouched. Replaces the blend-sort draw with:

  1. a sort-free compaction (``GpuDenseSorter.compact_only`` — prep bake + count,
     identity order, NO radix);
  2. an opaque, depth-tested stochastic-coverage draw into a private colour+depth
     target (each fragment kept with probability = its gaussian alpha);
  3. exponential temporal accumulation into a history target;
  4. a composite that normalises history and blends it over the scene at the
     splat pass slot, clipping splats behind opaque geometry by depth comparison
     and writing the SAO coverage channel like the sorted pass.

Hardware depth orders the kept samples, so no depth permutation is needed and the
radix chain (the orbit frame's dominant GPU cost) is skipped. At rest the history
converges to the alpha composite; moving uses a short accumulation window.
"""

from __future__ import annotations

import numpy as np

import moderngl

from mindmap.render.fog import set_fog_uniforms
from mindmap.render.matrix import mb
from mindmap.render.splatgpu import _depth_mask, _set
from mindmap.render.splatshaders import VERT_SPLAT_ATTR
from mindmap.render.sao import VERT_QUAD
from mindmap.render.splatstoch_shaders import (FRAG_STOCH, FRAG_STOCH_ACCUM,
                                               FRAG_STOCH_COMP, FRAG_STOCH_COPY)


class StochRenderer:
    """Owns the stochastic targets/programs/history; one per viewport. The dense
    prep bake + atlas source are reused from the sorted path (P1/P2)."""

    def __init__(self, ctx: moderngl.Context, rest_samples: int = 64,
                 move_samples: int = 8):
        self.ctx = ctx
        self.rest_samples = max(2, int(rest_samples))
        self.move_samples = max(2, int(move_samples))
        self.p_stoch = ctx.program(vertex_shader=VERT_SPLAT_ATTR,
                                   fragment_shader=FRAG_STOCH)
        self.p_stoch["u_tex_attr"].value = 0
        self.p_accum = ctx.program(vertex_shader=VERT_QUAD,
                                   fragment_shader=FRAG_STOCH_ACCUM)
        self.p_comp = ctx.program(vertex_shader=VERT_QUAD,
                                  fragment_shader=FRAG_STOCH_COMP)
        self.p_copy = ctx.program(vertex_shader=VERT_QUAD,
                                  fragment_shader=FRAG_STOCH_COPY)
        self.quad = ctx.buffer(np.array([-1, -1, 3, -1, -1, 3], "f4").tobytes())
        self.vao_accum = ctx.simple_vertex_array(self.p_accum, self.quad, "in_xy")
        self.vao_comp = ctx.simple_vertex_array(self.p_comp, self.quad, "in_xy")
        self.vao_copy = ctx.simple_vertex_array(self.p_copy, self.quad, "in_xy")
        self._size = None
        self._vao_order = None        # (order buffer id, vao) bound to p_stoch
        self.seed = 0.0
        self._prev_view = None
        self._static_frames = 0       # consecutive still frames (rest convergence)
        self._accum_weight = 0.0      # geometric sum of decay^i (coverage normaliser)
        self.stoch_tex = self.hist_tex = self.scene_tex = None
        self.stoch_depth = None
        self.stoch_fbo = self.hist_fbo = self.scene_fbo = None

    # ------------------------------------------------------------- targets
    def ensure(self, w: int, h: int):
        if self._size == (w, h):
            return
        self.release_targets()
        ctx = self.ctx
        self.stoch_tex = ctx.texture((w, h), 4, dtype="f2")
        self.stoch_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.stoch_depth = ctx.depth_texture((w, h))
        self.stoch_fbo = ctx.framebuffer(color_attachments=[self.stoch_tex],
                                         depth_attachment=self.stoch_depth)
        self.hist_tex = ctx.texture((w, h), 4, dtype="f2")
        self.hist_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.hist_fbo = ctx.framebuffer(color_attachments=[self.hist_tex])
        self.scene_tex = ctx.texture((w, h), 4)
        self.scene_tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.scene_fbo = ctx.framebuffer(color_attachments=[self.scene_tex])
        self._size = (w, h)
        self.reset()

    def reset(self):
        if self.hist_fbo is not None:
            self.hist_fbo.clear(0.0, 0.0, 0.0, 0.0)
        self._prev_view = None
        self._accum_weight = 0.0
        self._static_frames = 0

    def release_targets(self):
        for obj in (self.stoch_fbo, self.hist_fbo, self.scene_fbo,
                    self.stoch_tex, self.hist_tex, self.scene_tex,
                    self.stoch_depth):
            if obj is not None:
                try:
                    obj.release()
                except Exception:               # noqa: BLE001
                    pass
        self.stoch_tex = self.hist_tex = self.scene_tex = None
        self.stoch_depth = None
        self.stoch_fbo = self.hist_fbo = self.scene_fbo = None
        self._size = None

    def release(self):
        self.release_targets()
        for obj in (self.vao_accum, self.vao_comp, self.vao_copy, self.quad,
                    self.p_stoch, self.p_accum, self.p_comp, self.p_copy):
            try:
                obj.release()
            except Exception:                   # noqa: BLE001
                pass
        if self._vao_order is not None:
            try:
                self._vao_order[1].release()
            except Exception:                   # noqa: BLE001
                pass
            self._vao_order = None

    def _stoch_vao(self, draw):
        """VAO over the atlas draw's corner + order buffers, bound to p_stoch
        (same attribute layout as the slim VERT_SPLAT_ATTR)."""
        if self._vao_order is not None and self._vao_order[0] == id(draw.buf_order):
            return self._vao_order[1]
        if self._vao_order is not None:
            self._vao_order[1].release()
        vao = self.ctx.vertex_array(self.p_stoch,
                                    [(draw.corners, "2f", "in_corner")])
        vao.bind(self.p_stoch["in_ord"].location, "i4", draw.buf_order,
                 "1i", 0, 0, 1, False)
        self._vao_order = (id(draw.buf_order), vao)
        return vao

    # ------------------------------------------------------------- frame
    def render(self, vp, draw, atlas, view, mvp, model, vw, vh, focal, eye,
               has_sh, tone, fade_ranges, refresh=False):
        """Run the stochastic pass + accumulate + composite into vp._rt_fbo.
        Called instead of AtlasDraw.draw when the mode is on; the caller has
        already run compact_only (identity order + survivor count). ``refresh``
        (the sort was stale) forces a re-draw even at rest. Once a still view has
        accumulated ``rest_samples`` frames the draw+accumulate are SKIPPED and
        only the composite re-runs over the fresh scene — a converged static view
        costs one composite, not a full splat draw."""
        ctx = self.ctx
        w, h = int(vw), int(vh)
        self.ensure(w, h)
        view_np = np.asarray(view, "f8")
        # camera cut/teleport -> drop history (no smear); small moves accumulate
        # with the short moving window, rest with the long one.
        if self._prev_view is not None:
            delta = float(np.max(np.abs(view_np - self._prev_view)))
            if delta > 0.5:
                self.reset()
            moving = delta > 1e-7
        else:
            moving = True
        if moving or refresh:
            self._static_frames = 0
        else:
            self._static_frames += 1
        converged = (not moving and not refresh
                     and self._static_frames >= self.rest_samples)
        n = self.move_samples if moving else self.rest_samples
        decay = 1.0 - 1.0 / n
        if not converged:
            # 1. stochastic coverage draw into the private target (depth orders it)
            vao = self._stoch_vao(draw)
            p = self.p_stoch
            _set(p, "u_viewport", value=(float(vw), float(vh)))
            _set(p, "u_w_attr", value=atlas.w_attr)
            _set(p, "u_seed", value=float(self.seed))
            set_fog_uniforms(p, vp)         # full fog set (render/fog.py)
            _set(p, "u_tone", value=tuple(float(t) for t in tone))
            draw.fade_uniform(p, sorted(fade_ranges, key=lambda r: r[0]))
            self.stoch_fbo.use()
            ctx.clear(0.0, 0.0, 0.0, 0.0, depth=1.0)
            ctx.enable(moderngl.DEPTH_TEST)
            _depth_mask(ctx, True)
            ctx.disable(moderngl.BLEND)
            atlas.tex_attr.use(0)
            vao.render_indirect(draw.buf_cmd, moderngl.TRIANGLE_STRIP, 1)
            # 2. exponential accumulation into history
            ctx.disable(moderngl.DEPTH_TEST)
            self.hist_fbo.use()
            self.stoch_tex.use(0)
            self.hist_tex.use(1)
            _set(self.p_accum, "u_stoch", value=0)
            _set(self.p_accum, "u_hist", value=1)
            _set(self.p_accum, "u_decay", value=float(decay))
            self.vao_accum.render(moderngl.TRIANGLES)
            self._accum_weight = decay * self._accum_weight + 1.0
        # 3. copy scene colour, then composite history over it into the scene RT
        ctx.disable(moderngl.DEPTH_TEST)
        self.scene_fbo.use()
        vp._rt_tex.use(0)
        _set(self.p_copy, "u_src", value=0)
        self.vao_copy.render(moderngl.TRIANGLES)
        vp._rt_fbo.use()
        self.scene_tex.use(0)
        self.hist_tex.use(1)
        self.stoch_depth.use(2)
        vp._rt_depth_tex.use(3)
        _set(self.p_comp, "u_scene", value=0)
        _set(self.p_comp, "u_hist", value=1)
        _set(self.p_comp, "u_stoch_depth", value=2)
        _set(self.p_comp, "u_scene_depth", value=3)
        _set(self.p_comp, "u_n", value=max(self._accum_weight, 1.0))
        self.vao_comp.render(moderngl.TRIANGLES)
        _depth_mask(ctx, True)
        self._prev_view = view_np.copy()
        self.seed += 1.0
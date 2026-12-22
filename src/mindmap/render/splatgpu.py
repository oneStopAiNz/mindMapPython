"""GPU resources + draw wrapper for one Gaussian splat payload (M2).

Qt-free: takes a moderngl context and the VERT_SPLAT/FRAG_SPLAT program, so
both scripts/diag_splat_standalone.py (now) and app/viewport_splats.SplatMixin
(M3) share one implementation of the texture layout and instance plumbing.

Texture layout (2D-tiled RGBA, texelFetch — random access without SSBO, the
same trick the WebGL splat viewers use, which is why the shaders stay
#version 330) — the packers and tile-width rules now live in
render/splatpack.py, shared verbatim with the HTML exporter:

    u_tex_core   RGBA32F, 1 texel/splat : (center.xyz, alpha)   — f32 centers
                                          keep precision for big captures
    u_tex_shape  RGBA16F, 3 texels/splat: [quat wxyz][scale pad][rgb pad]
    u_tex_sh     RGBA16F, 16 texels/splat: coefficient-major vec3 RGB per SH
                                          band slot (slot 0 unused: DC is in
                                          shape.rgb). PLY stores f_rest
                                          channel-major (15R|15G|15B); the
                                          CUDA rasterizer indexes per-
                                          coefficient vec3s, so the packer
                                          below interleaves — that is the
                                          one place this conversion happens.

    in_ord       u32 per-instance draw permutation from render/splatsort
                 (CPU now, SSBO copy in M4). Bound explicitly with divisor=1
                 — moderngl 5.13 silently ignores a "/v" content token.

    F3 adds tex_attr    2 packed RGBA32F texels/splat (render/splatattr.py) — the
                 packed 32 B per-splat draw attributes written by the compute
                 pre-pass; when filled (vao_attr + _attr_valid) the record
                 draws with the slim VERT_SPLAT_ATTR program instead of the
                 fat one.
    F1/step-1 adds buf_cmd: a DrawArraysIndirect record whose instanceCount
                 is the survivor count (sorted head; tail is CULL_SLOT anyway),
                 written by the GPU sort or set_draw_count, drawn with
                 render_indirect.
"""

from __future__ import annotations

import time

import numpy as np

import moderngl

from mindmap.render.matrix import mb

# texture layout + packers live in render/splatpack.py so the Qt/GL-free HTML
# exporter can bake identical bytes; re-exported here for existing imports.
from mindmap.render.splatpack import (MAX_DIM as _MAX_DIM,
                                      TEX_SHAPE as _TEX_SHAPE, pack_core,
                                      pack_sh, pack_shape, sh_stride,
                                      tile_width as _tile_width)
from mindmap.render.splatattr import TEX_ATTR
from mindmap.render.splatsort import draw_command

__all__ = ["SplatGpu", "pack_core", "pack_shape", "pack_sh"]


def _depth_mask(ctx, on: bool):
    """glDepthMask is not exposed by moderngl 5.13 — call it through the same
    opengl32/libGL the moderngl backend loads. The context is already current
    on this thread (Qt paintGL or the standalone ctx), so no wgl plumbing.
    Prefers ctx.depth_mask if a future moderngl adds it."""
    fn = getattr(ctx, "depth_mask", None)
    if fn is not None:
        fn(bool(on))
        return
    global _glDepthMask
    if _glDepthMask is None:
        import ctypes
        try:
            _glDepthMask = ctypes.windll.opengl32.glDepthMask
        except (AttributeError, OSError):
            _glDepthMask = ctypes.CDLL("libGL.so.1").glDepthMask
        _glDepthMask.argtypes = [ctypes.c_uint8]   # GLboolean = unsigned char
    _glDepthMask(1 if on else 0)


_glDepthMask = None


def _set(prog, name, raw=None, value=None):
    """Write a uniform that a shader variant may have optimised away (the splat
    program's uniform set depends on which features the source enables)."""
    try:
        u = prog[name]
    except KeyError:
        return
    if raw is not None:
        u.write(raw)
    else:
        u.value = value


class SplatGpu:
    """One decoded payload on the GPU + its instance draw. release() when the
    owning cache evicts (GpuCache accounting uses .gpu_bytes).

    A 5M capture is ~850 MB of textures: uploaded in one go that is a ~1.4 s
    freeze inside paintGL (measured), so the viewport asks for a slice per
    frame (``upload_bytes``) and the record reports ``ready`` only once every
    row landed. With upload_bytes=None the whole payload goes up immediately —
    the standalone tools and the GPU tests use that path."""

    def __init__(self, ctx: moderngl.Context, prog: moderngl.Program, payload,
                 upload_bytes=None, prog_attr=None, sh_degree: int = 3):
        self.ctx, self.prog = ctx, prog
        self.payload = payload
        self.n = int(payload["n"])
        # config splat.sh_degree: texels per splat shrink with the degree, so a
        # lower degree uploads fewer bytes (see splatpack.sh_stride)
        self.sh_degree = int(sh_degree)
        self.sh_stride = sh_stride(self.sh_degree)
        self.has_sh = bool(payload.get("has_sh")) and self.sh_degree > 0
        self.w_core = _tile_width(max(self.n, 1))
        self.w_shape = _tile_width(max(self.n * _TEX_SHAPE, 1))
        self.w_sh = _tile_width(self.n * self.sh_stride if self.has_sh
                                else self.sh_stride)
        self._rows = ((self.n + self.w_core - 1) // self.w_core,
                      (self.n * _TEX_SHAPE + self.w_shape - 1) // self.w_shape,
                      ((self.n * self.sh_stride + self.w_sh - 1) // self.w_sh
                       if self.has_sh else 1))
        self._sizes = ((self.w_core, self._rows[0], "f4"),
                       (self.w_shape, self._rows[1], "f2"),
                       (self.w_sh, self._rows[2], "f2"))
        # F3 attribute texture (render/splatattr.py): 2 packed RGBA32F texels/splat
        # (the P2c 32 B row), allocated only by the GPU-sort path
        # (ensure_attr), but always budgeted so cache accounting matches the
        # worst case.
        self.w_attr = _tile_width(max(self.n * TEX_ATTR, TEX_ATTR))
        self.rows_attr = (self.n * TEX_ATTR + self.w_attr - 1) // self.w_attr
        # Allocated by the first slice that needs them: three big glTexImage2D
        # calls in one paint are part of what made the load hitch.
        self.tex_core = self.tex_shape = self.tex_sh = None
        self.tex_attr = None
        self._curs = [0, 0, 0]
        self.gpu_bytes = self._rows[0] * self.w_core * 16 + \
            self._rows[1] * self.w_shape * 8 + self._rows[2] * self.w_sh * 8 + \
            self.rows_attr * self.w_attr * 16
        self.ready = False
        self.upload((1 << 62) if upload_bytes is None else upload_bytes)
        corners = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self._order = np.arange(self.n, dtype="u4") if self.n else \
            np.zeros(1, "u4")
        self.buf_order = ctx.buffer(self._order.tobytes())
        # DrawArraysIndirect: instanceCount is written by the GPU sort (scan
        # pass) or by set_draw_count; until the first sort it draws everything.
        self.buf_cmd = ctx.buffer(draw_command(self.n))
        # moderngl 5.13 ignores a "/v" token in content strings — bind the
        # per-instance order explicitly (divisor=1, integer, unnormalized).
        self.vao = ctx.vertex_array(prog, [(corners, "2f", "in_corner")])
        self.vao.bind(prog["in_ord"].location, "i4", self.buf_order,
                      "1i", 0, 0, 1, False)
        self._corners = corners
        p = prog
        p["u_tex_core"].value = 0
        p["u_tex_shape"].value = 1
        p["u_tex_sh"].value = 2
        # F3: second VAO against the slim attribute program (GPU-sort path
        # only; the viewport passes prog_attr=None on pre-4.3 drivers).
        self.prog_attr = prog_attr
        self.vao_attr = None
        self._attr_valid = False
        if prog_attr is not None:
            self.vao_attr = ctx.vertex_array(
                prog_attr, [(corners, "2f", "in_corner")])
            self.vao_attr.bind(prog_attr["in_ord"].location, "i4",
                               self.buf_order, "1i", 0, 0, 1, False)
            prog_attr["u_tex_attr"].value = 0

    def _alloc(self, size, dtype):
        tex = self.ctx.texture(size, 4, dtype=dtype)
        tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        tex.repeat_x = tex.repeat_y = False
        return tex

    def ensure_attr(self):
        """F3 attribute texture (2 packed RGBA32F texels/splat — the P2c
        32 B row, words bit-cast via intBitsToFloat), allocated on the
        first attribute sort; the caller sets _attr_valid once the compute
        pre-pass has actually filled it."""
        if self.tex_attr is None and self.n:
            self.tex_attr = self._alloc((self.w_attr, self.rows_attr), "f4")
        return self.tex_attr

    def _sub(self, i0, i1):
        """Payload view of splats [i0, i1) — the packers need only n + arrays."""
        pl = self.payload
        out = dict(pl)
        out["n"] = i1 - i0
        for k in ("center", "quat", "scale", "color", "alpha", "sh"):
            a = pl.get(k)
            if a is not None and getattr(a, "ndim", 0) >= 1 and len(a) == self.n:
                out[k] = a[i0:i1]
        return out

    def upload(self, budget: int, deadline: float | None = None) -> bool:
        """Pack + write up to `budget` bytes of texture rows (and never past the
        `deadline` from time.perf_counter); True when the record is complete.

        Packing is the expensive part — a full pack_sh on 5M splats allocates
        ~1 GB of numpy temporaries — so it happens slice by slice here, which
        also caps the transient RAM a load needs. Textures are allocated by the
        first slice that writes them, so no single frame pays the whole
        ~850 MB glTexImage2D either."""
        streams = (
            ("tex_core", 1, 16, pack_core),
            ("tex_shape", _TEX_SHAPE, 8, pack_shape),
            ("tex_sh", self.sh_stride, 8,
             lambda p: pack_sh(p, self.sh_degree)),
        )
        start = int(budget)
        for t, (attr, tps, bpt, packer) in enumerate(streams):
            rows = self._rows[t]
            if self._curs[t] >= rows or budget <= 0:
                continue
            if deadline is not None and time.perf_counter() > deadline:
                break
            w = self._sizes[t][0]
            tex = getattr(self, attr)
            if tex is None:
                tex = self._alloc((w, rows), self._sizes[t][2])
                setattr(self, attr, tex)
            r0 = self._curs[t]
            dr = max(1, min(rows - r0, int(budget) // (w * bpt)))
            i0, i1 = (r0 * w) // tps, min(self.n, ((r0 + dr) * w + tps - 1) // tps)
            if i0 >= i1:
                self._curs[t] = rows
                continue
            flat = packer(self._sub(i0, i1)).reshape(-1, 4)
            base = r0 * w - i0 * tps          # texels of splat i0 already written
            need = dr * w
            out = np.zeros((need, 4), flat.dtype)
            take = min(need, len(flat) - base)
            if take > 0:
                out[:take] = flat[base:base + take]
            tex.write(out.tobytes(), viewport=(0, r0, w, dr))
            self._curs[t] = r0 + dr
            budget -= dr * w * bpt
        self.ready = all(c >= r for c, r in zip(self._curs, self._rows))
        self.last_written = max(0, start - int(budget))
        return self.ready

    def progress(self) -> float:
        """Uploaded fraction (0..1), for the status line while a capture loads."""
        tot = sum(self._rows) or 1
        return sum(self._curs) / tot

    def update_order(self, order: np.ndarray):
        assert order.dtype == "u4" and order.size >= self.n
        self.buf_order.write(np.ascontiguousarray(order[:self.n], "u4").tobytes())

    def set_draw_count(self, k: int):
        """CPU-sorter path: the instance count of the next draw (the GPU sorter
        writes the same field itself)."""
        self.buf_cmd.write(draw_command(min(self.n, int(k))))

    def draw(self, view, viewproj, model, viewport_px, focal_px, cam_pos,
             alpha_cut=0.008, max_radius=512.0, attr=False, fade=1.0,
             tone=(1.0, 1.0, 1.0, 1.0)):
        if not self.n or not self.ready:
            return
        slim = (attr and self.vao_attr is not None and
                self.tex_attr is not None and self._attr_valid)
        p = self.prog_attr if slim else self.prog
        M = np.ascontiguousarray(model, "f4")
        V = np.ascontiguousarray(view, "f4")
        _set(p, "u_model", mb(M))
        _set(p, "u_view", mb(V))
        _set(p, "u_viewproj", mb(np.ascontiguousarray(viewproj, "f4")))
        _set(p, "u_viewport", value=tuple(float(v) for v in viewport_px))
        _set(p, "u_focal", value=tuple(float(v) for v in focal_px))
        _set(p, "u_cam_pos", value=tuple(float(v) for v in cam_pos))
        _set(p, "u_w_core", value=self.w_core)
        _set(p, "u_w_shape", value=self.w_shape)
        _set(p, "u_w_sh", value=self.w_sh)
        _set(p, "u_w_attr", value=self.w_attr)
        _set(p, "u_has_sh", value=1 if self.has_sh else 0)
        _set(p, "u_sh_stride", value=self.sh_stride)
        _set(p, "u_sh_deg", value=self.sh_degree)
        _set(p, "u_alpha_cut", value=float(alpha_cut))
        _set(p, "u_max_radius", value=float(max_radius))
        _set(p, "u_fade", value=float(fade))
        _set(p, "u_tone", value=tuple(float(v) for v in tone))  # tone popup
        # the atlas draw (shared p_splat) may have left a fade-range table
        # bound; the per-record path fades through u_fade alone
        _set(p, "u_n_ranges", value=0)
        if slim:
            self.tex_attr.use(0)
        else:
            self.tex_core.use(0)
            self.tex_shape.use(1)
            self.tex_sh.use(2)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.ctx.enable(moderngl.BLEND)
        _depth_mask(self.ctx, False)      # transparent pass: no depth write
        (self.vao_attr if slim else self.vao).render_indirect(
            self.buf_cmd, moderngl.TRIANGLE_STRIP, 1)
        _depth_mask(self.ctx, True)
        self.ctx.disable(moderngl.BLEND)

    def release(self):
        for obj in (self.tex_core, self.tex_shape, self.tex_sh, self.tex_attr,
                    self.buf_order, self.buf_cmd, self._corners, self.vao,
                    self.vao_attr):
            if obj is None:                   # a slice never reached this stream
                continue
            try:
                obj.release()
            except Exception:
                pass

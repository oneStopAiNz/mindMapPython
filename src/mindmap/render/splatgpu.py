"""GPU resources + draw wrapper for one Gaussian splat payload (M2).

Qt-free: takes a moderngl context and the VERT_SPLAT/FRAG_SPLAT program, so
both scripts/diag_splat_standalone.py (now) and app/viewport_splats.SplatMixin
(M3) share one implementation of the texture layout and instance plumbing.

Texture layout (2D-tiled RGBA, texelFetch — random access without SSBO, the
same trick the WebGL splat viewers use, which is why the shaders stay
#version 330):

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
"""

from __future__ import annotations

import numpy as np

import moderngl

from mindmap.render.matrix import mb

_MAX_DIM = 16000          # stay under GL_MAX_TEXTURE_SIZE=16384 comfortably
_TEX_SHAPE = 3
_TEX_SH = 16


def _tile_width(texels: int) -> int:
    w = 2048
    while (texels + w - 1) // w > _MAX_DIM:
        w *= 2
    return w


def pack_core(payload) -> np.ndarray:
    """(n,4) f4 — center.xyz|alpha."""
    n = int(payload["n"])
    out = np.empty((n, 4), "f4")
    out[:, :3] = payload["center"]
    out[:, 3] = payload["alpha"].astype("f4")
    return out


def pack_shape(payload) -> np.ndarray:
    """(n,12) f2 — quat(4) | scale.xyz+pad | rgb+pad."""
    n = int(payload["n"])
    out = np.zeros((n, 12), "f2")
    out[:, 0:4] = payload["quat"]
    out[:, 4:7] = payload["scale"]
    out[:, 8:11] = np.clip(payload["color"], -6.0, 6.0)
    return out


def pack_sh(payload) -> np.ndarray:
    """(n,64) f2 — fifteen coefficient vec3s at texel slots 1..15, interleaved
    from the ply's channel-major f_rest; zeros when the file has no SH."""
    n = int(payload["n"])
    shp = np.zeros((n, _TEX_SH, 4), "f2")
    sh = payload["sh"]
    if sh is not None:
        # f_rest channel-major (15R|15G|15B) -> per-coefficient vec3 (RGB)
        shp[:, 1:16, :3] = np.asarray(sh, "f2").reshape(n, 3, 15).transpose(0, 2, 1)
    return shp.reshape(n, _TEX_SH * 4)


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


class SplatGpu:
    """One decoded payload on the GPU + its instance draw. release() when the
    owning cache evicts (GpuCache accounting uses .gpu_bytes)."""

    def __init__(self, ctx: moderngl.Context, prog: moderngl.Program, payload):
        self.ctx, self.prog = ctx, prog
        self.n = int(payload["n"])
        self.has_sh = bool(payload.get("has_sh"))
        core = pack_core(payload)
        shape = pack_shape(payload)
        sh = pack_sh(payload) if self.has_sh else np.zeros((1, _TEX_SH * 4), "f2")
        self.w_core = _tile_width(max(self.n, 1))
        self.w_shape = _tile_width(max(self.n * _TEX_SHAPE, 1))
        self.w_sh = _tile_width(self.n * _TEX_SH if self.has_sh else _TEX_SH)
        h_core = (self.n + self.w_core - 1) // self.w_core
        h_shape = (self.n * _TEX_SHAPE + self.w_shape - 1) // self.w_shape
        h_sh = ((self.n * _TEX_SH + self.w_sh - 1) // self.w_sh
                if self.has_sh else 1)
        self.tex_core = self._tex(core, (self.w_core, h_core), "f4")
        self.tex_shape = self._tex(shape, (self.w_shape, h_shape), "f2")
        self.tex_sh = self._tex(sh, (self.w_sh, h_sh), "f2")
        self.gpu_bytes = core.nbytes + shape.nbytes + sh.nbytes
        corners = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self._order = np.arange(self.n, dtype="u4") if self.n else \
            np.zeros(1, "u4")
        self.buf_order = ctx.buffer(self._order.tobytes())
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

    def _tex(self, flat, size, dtype):
        w, h = size
        tex = self.ctx.texture((w, h), 4, dtype=dtype)
        need = w * h * 4
        arr = flat.reshape(-1)
        if arr.size < need:                       # tile rows rounded up
            arr = np.concatenate([arr, np.zeros(need - arr.size, arr.dtype)])
        tex.write(arr[:need].tobytes())
        tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
        tex.repeat_x = tex.repeat_y = False
        return tex

    def update_order(self, order: np.ndarray):
        assert order.dtype == "u4" and order.size >= self.n
        self.buf_order.write(np.ascontiguousarray(order[:self.n], "u4").tobytes())

    def draw(self, view, viewproj, model, viewport_px, focal_px, cam_pos,
             alpha_cut=0.008, max_radius=512.0):
        if not self.n:
            return
        p = self.prog
        p["u_model"].write(mb(np.ascontiguousarray(model, "f4")))
        p["u_view"].write(mb(np.ascontiguousarray(view, "f4")))
        p["u_viewproj"].write(mb(np.ascontiguousarray(viewproj, "f4")))
        p["u_viewport"].value = tuple(float(v) for v in viewport_px)
        p["u_focal"].value = tuple(float(v) for v in focal_px)
        p["u_cam_pos"].value = tuple(float(v) for v in cam_pos)
        p["u_w_core"].value = self.w_core
        p["u_w_shape"].value = self.w_shape
        p["u_w_sh"].value = self.w_sh
        p["u_has_sh"].value = 1 if self.has_sh else 0
        p["u_alpha_cut"].value = float(alpha_cut)
        p["u_max_radius"].value = float(max_radius)
        self.tex_core.use(0)
        self.tex_shape.use(1)
        self.tex_sh.use(2)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.ctx.enable(moderngl.BLEND)
        _depth_mask(self.ctx, False)      # transparent pass: no depth write
        self.vao.render(moderngl.TRIANGLE_STRIP, instances=self.n)
        _depth_mask(self.ctx, True)
        self.ctx.disable(moderngl.BLEND)

    def release(self):
        for obj in (self.tex_core, self.tex_shape, self.tex_sh,
                    self.buf_order, self._corners, self.vao):
            try:
                obj.release()
            except Exception:
                pass

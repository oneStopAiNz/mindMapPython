"""Pure-numpy splat texture packers — shared by the GL upload and the export.

The GPU layout lives here instead of render/splatgpu.py so the Qt/GL-free
HTML exporter (htmlexport/bake.py) can bake the SAME texel-packed arrays into
the export bin byte-for-byte; the viewer then uploads them verbatim. The
moderngl wrapper re-exports these names for back-compat.

Texture layout (2D-tiled RGBA, texelFetch — random access without SSBO, the
same trick the WebGL splat viewers use, which is why the shaders stay
GL 3.3 / ES 3.0 compatible):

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
"""

from __future__ import annotations

import numpy as np

MAX_DIM = 16000           # stay under GL_MAX_TEXTURE_SIZE=16384 comfortably
TEX_SHAPE = 3
TEX_SH = 16


def tile_width(texels: int) -> int:
    w = 2048
    while (texels + w - 1) // w > MAX_DIM:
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
    shp = np.zeros((n, TEX_SH, 4), "f2")
    sh = payload["sh"]
    if sh is not None:
        # f_rest channel-major (15R|15G|15B) -> per-coefficient vec3 (RGB)
        shp[:, 1:16, :3] = np.asarray(sh, "f2").reshape(n, 3, 15).transpose(0, 2, 1)
    return shp.reshape(n, TEX_SH * 4)

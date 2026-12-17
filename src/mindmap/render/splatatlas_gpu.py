"""Splat atlas textures (plan phase 4, step 2): ONE texture set (core / shape /
SH) that holds many (block, level) records, each in its own slot, so a later
single draw can follow one global depth order. The packers are the per-record
ones (render/splatpack.py); only the destination texel index differs.

Texel index of splat s, texel j of a stream with k texels per splat, is
t = (slot + s) * k + j, stored at x = t % w, y = t // w of that stream's texture.
"""

from __future__ import annotations

import numpy as np

import moderngl

from mindmap.assets.splat_atlas import SlotAtlas
from mindmap.render.matrix import mb
from mindmap.render.splatgpu import _depth_mask, _set
from mindmap.render.splatpack import (TEX_SHAPE, pack_core, pack_sh, pack_shape,
                                      sh_stride, tile_width)
from mindmap.render.splatsort import draw_command

__all__ = ["SplatAtlasGpu", "AtlasDraw", "texel_runs", "bytes_per_splat",
           "live_words"]


def live_words(ranges, capacity: int) -> np.ndarray:
    """u32 words, bit i set when slot i lies in one of (start, length) ranges:
    the live mask the global sort reads (GpuSplatSorter.sort_into(live=...))."""
    bits = np.zeros(-(-int(capacity) // 32) * 32, bool)
    for start, length in ranges:
        bits[int(start):int(start) + int(length)] = True
    return np.packbits(bits, bitorder="little").view("<u4").copy()


def texel_runs(first: int, count: int, width: int):
    """Rectangles (x, y, w, h, src) that cover texels [first, first + count) of a
    texture `width` texels wide. src is the offset of the rectangle's first texel
    inside the flat source, counted from `first`. At most three rectangles."""
    out = []
    t, end = first, first + count
    if t % width and t < end:
        w = min(width - t % width, end - t)
        out.append((t % width, t // width, w, 1, 0))
        t += w
    full = (end - t) // width
    if full:
        out.append((0, t // width, width, full, t - first))
        t += full * width
    if t < end:
        out.append((0, t // width, end - t, 1, t - first))
    return out


def bytes_per_splat(sh_degree: int) -> int:
    """GPU bytes of one atlas splat: core RGBA32F + shape and SH RGBA16F."""
    return 16 + TEX_SHAPE * 8 + sh_stride(sh_degree) * 8


def _sub(payload, i0: int, i1: int):
    n = int(payload["n"])
    out = dict(payload)
    out["n"] = i1 - i0
    for k in ("center", "quat", "scale", "color", "alpha", "sh"):
        a = payload.get(k)
        if a is not None and getattr(a, "ndim", 0) >= 1 and len(a) == n:
            out[k] = a[i0:i1]
    return out


class SplatAtlasGpu:
    """Atlas of splat slots. Capacity is in splats, fixed at construction; a record
    is placed by SlotAtlas (LRU eviction of records not used this frame) and
    filled slice by slice with ``upload``. Records are never drawn from here in
    step 2; the atlas only mirrors what the per-record path holds."""

    def __init__(self, ctx: moderngl.Context, capacity: int, sh_degree: int = 3):
        self.ctx = ctx
        self.capacity = max(1, int(capacity))
        self.sh_degree = int(sh_degree)
        self.stride = sh_stride(self.sh_degree)
        self.atlas = SlotAtlas(self.capacity)
        self._k = (1, TEX_SHAPE, self.stride)        # texels per splat per stream
        self._bpt = (16, 8, 8)                       # bytes per texel
        self._dtype = ("f4", "f2", "f2")
        self.w = [tile_width(self.capacity * k) for k in self._k]
        self._h = [-(-self.capacity * k // w) for k, w in zip(self._k, self.w)]
        self.tex = []
        for w, h, dt in zip(self.w, self._h, self._dtype):
            t = ctx.texture((w, h), 4, dtype=dt)
            t.filter = (moderngl.NEAREST, moderngl.NEAREST)
            t.repeat_x = t.repeat_y = False
            self.tex.append(t)
        self._fbos = [None, None, None]
        self._rec = {}                               # key -> [splats written, n]
        self.gpu_bytes = sum(w * h * b for w, h, b in
                             zip(self.w, self._h, self._bpt))

    def place(self, key, n: int, frame: int):
        """Slot start for record `key` (n splats), or None when the atlas is full."""
        fresh = key not in self.atlas
        r = self.atlas.alloc(key, n, frame)
        if r is None:
            return None
        if fresh:                                    # only a new record can evict
            for k in [k for k in self._rec if k not in self.atlas]:
                del self._rec[k]
            self._rec[key] = [0, int(n)]
        return r[0]

    def ready(self, key) -> bool:
        rec = self._rec.get(key)
        return rec is not None and rec[0] >= rec[1]

    def upload(self, key, payload, budget: int) -> int:
        """Write as many splats of `key` as `budget` bytes allow; returns the bytes
        written. The record must have been placed."""
        start = self.atlas.range_of(key)[0]
        rec = self._rec[key]
        bps = bytes_per_splat(self.sh_degree)
        written = 0
        while rec[0] < rec[1] and written + bps <= budget:
            i0 = rec[0]
            m = min(rec[1] - i0, max(1, (budget - written) // bps))
            sub = _sub(payload, i0, i0 + m)
            packs = (pack_core(sub), pack_shape(sub),
                     pack_sh(sub, self.sh_degree))
            for s in range(3):
                flat = np.ascontiguousarray(packs[s].reshape(-1, 4))
                first = (start + i0) * self._k[s]
                for x, y, w, h, src in texel_runs(first, m * self._k[s], self.w[s]):
                    data = flat[src:src + w * h].tobytes()
                    self.tex[s].write(data, viewport=(x, y, w, h))
            rec[0] = i0 + m
            written += m * bps
        return written

    def _fbo(self, s):
        if self._fbos[s] is None:
            self._fbos[s] = self.ctx.framebuffer(color_attachments=[self.tex[s]])
        return self._fbos[s]

    def read_splats(self, key, idx) -> np.ndarray:
        """Core and shape texels of splat `idx` of `key`, as the packers wrote
        them, read back from the GPU through a framebuffer (debug check, not used
        per frame; textures themselves have no sub-rect read in moderngl)."""
        start = self.atlas.range_of(key)[0] + int(idx)
        out = []
        for s in (0, 1):
            first = start * self._k[s]
            parts = []
            for x, y, w, h, _ in texel_runs(first, self._k[s], self.w[s]):
                raw = self._fbo(s).read(viewport=(x, y, w, h), components=4,
                                        dtype="f4")
                parts.append(np.frombuffer(raw, "f4").reshape(-1, 4))
            out.append(np.concatenate(parts))
        return out

    def check(self, key, payload) -> bool:
        """True when splat 0 and the last splat read back equal the packers' output."""
        n = int(payload["n"])
        for idx in sorted({0, n - 1}):
            sub = _sub(payload, idx, idx + 1)
            want = (pack_core(sub).reshape(-1, 4).astype("f4"),
                    pack_shape(sub).reshape(-1, 4).astype("f4"))
            got = self.read_splats(key, idx)
            for g, w in zip(got, want):
                if not np.allclose(g, w, atol=1e-2, rtol=1e-2):
                    return False
        return True

    def release(self):
        for obj in [*self._fbos, *self.tex]:
            if obj is None:
                continue
            try:
                obj.release()
            except Exception:
                pass
        self.tex = []
        self._fbos = [None, None, None]


class AtlasDraw:
    """One instanced draw over the atlas (plan phase 4 step 3): the order buffer
    holds atlas slot indices written by the global sort, the live mask says which
    slots take part, and the indirect command's instanceCount is the survivor
    count. Drawn with the fat splat program, which fetches by slot index."""

    def __init__(self, ctx: moderngl.Context, prog, capacity: int):
        self.ctx, self.prog = ctx, prog
        cap = max(1, int(capacity))
        self.corners = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self.buf_order = ctx.buffer(reserve=cap * 4)
        self.buf_live = ctx.buffer(reserve=-(-cap // 32) * 4)
        self.buf_cmd = ctx.buffer(draw_command(0))
        self.vao = ctx.vertex_array(prog, [(self.corners, "2f", "in_corner")])
        self.vao.bind(prog["in_ord"].location, "i4", self.buf_order, "1i", 0, 0, 1, False)

    def draw(self, atlas: SplatAtlasGpu, view, viewproj, model, viewport_px,
             focal_px, cam_pos, has_sh: bool, alpha_cut=0.008, max_radius=512.0):
        p = self.prog
        _set(p, "u_model", mb(np.ascontiguousarray(model, "f4")))
        _set(p, "u_view", mb(np.ascontiguousarray(view, "f4")))
        _set(p, "u_viewproj", mb(np.ascontiguousarray(viewproj, "f4")))
        _set(p, "u_viewport", value=tuple(float(v) for v in viewport_px))
        _set(p, "u_focal", value=tuple(float(v) for v in focal_px))
        _set(p, "u_cam_pos", value=tuple(float(v) for v in cam_pos))
        _set(p, "u_w_core", value=atlas.w[0])
        _set(p, "u_w_shape", value=atlas.w[1])
        _set(p, "u_w_sh", value=atlas.w[2])
        _set(p, "u_has_sh", value=1 if has_sh else 0)
        _set(p, "u_sh_stride", value=atlas.stride)
        _set(p, "u_sh_deg", value=atlas.sh_degree)
        _set(p, "u_alpha_cut", value=float(alpha_cut))
        _set(p, "u_max_radius", value=float(max_radius))
        _set(p, "u_fade", value=1.0)
        atlas.tex[0].use(0)
        atlas.tex[1].use(1)
        atlas.tex[2].use(2)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.ctx.enable(moderngl.BLEND)
        _depth_mask(self.ctx, False)
        self.vao.render_indirect(self.buf_cmd, moderngl.TRIANGLE_STRIP, 1)
        _depth_mask(self.ctx, True)
        self.ctx.disable(moderngl.BLEND)

    def release(self):
        for obj in (self.corners, self.buf_order, self.buf_live, self.buf_cmd, self.vao):
            try:
                obj.release()
            except Exception:
                pass

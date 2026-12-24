"""Splat atlas textures (plan phase 4, step 2): ONE texture set (core / shape /
SH) that holds many (block, level) records, each in its own slot, so a later
single draw can follow one global depth order. The packers are the per-record
ones (render/splatpack.py); only the destination texel index differs.

Texel index of splat s, texel j of a stream with k texels per splat, is
t = (slot + s) * k + j, stored at x = t % w, y = t // w of that stream's texture.
"""

from __future__ import annotations

import os as _os

import numpy as np

import moderngl

from mindmap.assets.splat_atlas import SlotAtlas
from mindmap.render.glinfo import vram_slots
from mindmap.render.matrix import mb
from mindmap.render.splatattr import TEX_ATTR, fade_array
from mindmap.render.splatgpu import _depth_mask, _set
from mindmap.render.splatpack import (TEX_SHAPE, pack_core, pack_sh, pack_shape,
                                      sh_stride, tile_width)
from mindmap.render.splatsort import draw_command

__all__ = ["SplatAtlasGpu", "AtlasDraw", "ATTR_W", "bytes_per_splat",
           "live_words", "texel_runs"]

#: P1.5 dense attribute texture width (texels). Fixed so growing rows never
#: changes u_w_attr; 8192 keeps every row's 2 texels inside one texture tile.
ATTR_W = 8192


def live_words(ranges, capacity: int) -> np.ndarray:
    """u32 words, bit i set when slot i lies in one of (start, length) ranges:
    the live mask the global sort reads (GpuSplatSorter.sort_into(live=...)).
    Built word-wise (range boundaries + two slice fills), never a bool array
    per slot: a 16 M-slot rebuild must not allocate 16 MB per paint."""
    cap = max(0, int(capacity))
    nw = -(-cap // 32)
    out = np.zeros(nw, "<u4")
    if not nw:
        return out
    for start, length in ranges:
        s, e = max(0, int(start)), min(cap, int(start) + int(length))
        if s >= e:
            continue
        ws, we = s // 32, -(-e // 32)
        if we - ws == 1:                                   # one word, partial bits
            out[ws] |= np.uint32((((1 << (e - s)) - 1) << (s - ws * 32)) & 0xFFFFFFFF)
            continue
        lo = s - ws * 32
        if lo:                                             # left boundary word
            out[ws] |= np.uint32((0xFFFFFFFF << lo) & 0xFFFFFFFF)
            ws += 1
        hi = e - (we - 1) * 32                             # bits in the right word
        top = we if hi == 32 else we - 1                   # right word: full or partial
        if top > ws:                                       # full interior words
            out[ws:top] = np.uint32(0xFFFFFFFF)
        if hi < 32:
            out[we - 1] |= np.uint32((1 << hi) - 1)
    return out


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
    is placed by SlotAtlas (LRU eviction of records not used in the frame) and
    filled slice by slice with ``upload``. In ``draw`` mode (plan
    redesignSplatRender.md P1) the atlas is the record's ONLY GPU copy: the
    viewport's bundle paths gate readiness on ``ready``/``all_ready`` here and
    age out stranded partial uploads with ``age_out`` (the mirror of the
    per-record cache's stall-gated prune — a re-visible record re-places and
    re-uploads, it never draws a half-written slot)."""

    def __init__(self, ctx: moderngl.Context, capacity: int, sh_degree: int = 3):
        self.ctx = ctx
        self.sh_degree = int(sh_degree)
        self.stride = sh_stride(self.sh_degree)
        # VRAM reality check: an oversized splat.lod_budget must not demand
        # more physical memory than the driver reports free (TDR guard —
        # render/glinfo.py). The atlas is the biggest eager allocation in
        # the app, so it keeps an extra-wide 768 MiB margin for the attr
        # texture growth, per-record uploads and the compositor. A clamped
        # capacity is business-as-usual for the mirror: the pressure
        # throttle + age_out simply run tighter.
        # +28: the order buffer and the sorter's six per-slot work arrays
        slots = vram_slots(bytes_per_splat(self.sh_degree) + 28, floor=1_000_000,
                           margin_kib=768 * 1024)
        self.vram_clamped = 0
        if slots is not None and slots < int(capacity):
            self.vram_clamped = int(capacity)      # surfaced as a perf stat
            capacity = slots
        self.capacity = max(1, int(capacity))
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
        self._seen = {}                              # key -> frame last placed
        self.gpu_bytes = sum(w * h * b for w, h, b in
                             zip(self.w, self._h, self._bpt))
        # P1.5: slot-indexed attribute texture (the P2c 32 B packed row:
        # 2 packed RGBA32F texels per splat, the F3
        # layout) written by the global sort's prep dispatch, read by the
        # slim draw program. Allocated lazily; a GL allocation failure keeps
        # the fat path (ensure_attr returns None once).
        self.tex_attr = None
        self.w_attr = 0
        self.rows_attr = 0
        self.attr_rows = 0
        self._attr_off = False
        self.attr_err = ""

    def place(self, key, n: int, frame: int):
        """Slot start for record `key` (n splats), or None when the atlas is full."""
        fresh = key not in self.atlas
        r = self.atlas.alloc(key, n, frame)
        if r is None:
            return None
        self._seen[key] = int(frame)
        if fresh:                                    # only a new record can evict
            for k in [k for k in self._rec if k not in self.atlas]:
                del self._rec[k]
                self._seen.pop(k, None)
            self._rec[key] = [0, int(n)]
        return r[0]

    def ready(self, key) -> bool:
        rec = self._rec.get(key)
        return rec is not None and rec[0] >= rec[1]

    def range_ready(self, key) -> bool:
        """True when the record is placed in the atlas AND fully uploaded —
        the draw gate (an unplaced record still takes the per-record path)."""
        return self.atlas.range_of(key) is not None and self.ready(key)

    def ensure_attr(self, rows: int = 4_000_000):
        """P1.5 DENSE attribute texture (2 packed RGBA32F texels per SURVIVOR row —
        the P2c packed 32 B F3 layout, indexed by the rank the prep claims,
        not by slot): allocated/grown on demand; None once allocation failed
        hard (the draw then keeps the fat vertex program).

        TDR guard (2026-12-19): ctx.texture() memory is UNINITIALIZED, and a
        stale order buffer reading garbage rows decodes to absurd quad sizes
        -> fill-rate GPU hang -> driver reset (the crash class of that
        incident). Two rules here: allocate BEFORE releasing (a failed
        growth keeps the old texture usable), and zero-fill new textures (a
        zero row decodes to e1=e2=0/alpha=0 — an invisible degenerate quad,
        never garbage). The caller re-sorts on the same paint after growth,
        so every drawn row is freshly baked regardless."""
        rows = max(1, int(rows))
        if self._attr_off and self.tex_attr is None:
            return None
        if self.tex_attr is not None and self.attr_rows >= rows:
            return self.tex_attr
        try:
            w = ATTR_W
            h = -(-(rows * TEX_ATTR) // w)
            tex = self.ctx.texture((w, h), 4, dtype="f4")
            # moderngl does NOT raise when glTexImage2D fails (it leaves a
            # GL error and an invalid texture object) — check explicitly, or
            # a silently broken attr texture is used by the next draws.
            err = getattr(self.ctx, "error", "GL_NO_ERROR")
            if err != "GL_NO_ERROR":
                raise RuntimeError(f"attr texture alloc rejected: {err}")
            tex.filter = (moderngl.NEAREST, moderngl.NEAREST)
            tex.repeat_x = tex.repeat_y = False
            try:                    # GL-side zero-fill (FakeCtx has no fbo)
                self.ctx.framebuffer(color_attachments=[tex]).clear()
            except Exception:                       # noqa: BLE001 — doubles
                pass
            old, old_w, old_h = self.tex_attr, self.w_attr, self.rows_attr
            self.tex_attr = tex
            self.w_attr, self.rows_attr, self.attr_rows = w, h, rows
            self.gpu_bytes += w * h * 16
            if old is not None:
                old.release()
                self.gpu_bytes -= old_w * old_h * 16
            self.attr_err = ""
        except Exception as ex:               # noqa: BLE001 — VRAM fit
            try:
                tex.release()                 # the rejected object, if made
            except Exception:                 # noqa: BLE001
                pass
            if self.tex_attr is None:         # first alloc failed: go fat
                self._attr_off = True
            self.attr_err = f"{type(ex).__name__}: {ex}"
        return self.tex_attr

    def pin(self, key) -> None:
        """Keep a placed record resident for good (the coarse fallback set)."""
        self.atlas.pin(key)

    def all_ready(self, keys) -> bool:
        """True when every listed key is a complete atlas record."""
        return all(self.ready(k) for k in keys)

    def partial_count(self) -> int:
        """Records placed but not fully uploaded — the mirror's intake window."""
        return sum(1 for v in self._rec.values() if v[0] < v[1])

    def pressure(self) -> float:
        """Used slots / capacity — the mirror's intake throttle input."""
        return self.atlas.used() / max(1, self.capacity)

    @property
    def layout(self) -> int:
        """Placement version: any new range, eviction or free bumps it. The
        global sort's order buffer is only valid for the layout it ran on."""
        return self.atlas.version

    def age_out(self, frame: int, stalls: int, keep_below: float = 0.0) -> int:
        """Release records not PLACED for ``stalls`` paints — partial or
        complete. This is the atlas's LRU teeth: without the complete-record
        half, records abandoned by a level switch (or a dropped blend
        partner) squat their slots forever, pressure creeps to 100 %, the
        intake throttle starves every prefetch, and refinement dead-locks
        (measured on the 8 M BASE: pressure 98.5 %, 130 blocks refining,
        never). Fresh partials still ride out a frustum flicker: re-referenced
        records are re-stamped by ``place`` every paint. A re-visible aged
        record re-places and re-uploads from zero — the same recovery the
        per-record prune path has always had. Complete records go oldest first
        and only while pressure is above ``keep_below``: with room to spare they
        stay warm, so a block returning to a level needs no second upload."""
        gone = 0
        seen = {k: int(self._seen.get(k, -10 ** 9)) for k in self._rec}
        stale = [k for k in seen if frame - seen[k] >= int(stalls)
                 and not self.atlas.is_pinned(k)]
        # partial records first (False < True), then by age
        for key in sorted(stale, key=lambda k: (self.ready(k), seen[k])):
            if self.ready(key) and self.pressure() <= keep_below:
                break
            self.atlas.free(key)
            self._rec.pop(key, None)
            self._seen.pop(key, None)
            gone += 1
        return gone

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
            # Pre-packed on the decode worker; the CPU packers serve payloads
            # without a pre-pack (byte-identical either way).
            pk = payload.get("_pk_degree") == self.sh_degree
            if pk and "_pk_core" in payload:      # everything packed on the worker
                flats = [payload["_pk_core"][i0:i0 + m]]
            else:
                sub = _sub(payload, i0, i0 + m)
                flats = [np.ascontiguousarray(pack_core(sub).reshape(-1, 4))]
            if pk and "_pk_shape" in payload:
                flats.append(payload["_pk_shape"][i0 * 3:(i0 + m) * 3])
                flats.append(payload["_pk_sh"][i0 * self.stride:(i0 + m) * self.stride])
            else:
                flats.append(np.ascontiguousarray(pack_shape(sub).reshape(-1, 4)))
                flats.append(np.ascontiguousarray(
                    pack_sh(sub, self.sh_degree).reshape(-1, 4)))
            for s in range(3):
                flat = flats[s]
                first = (start + i0) * self._k[s]
                for x, y, w, h, src in texel_runs(first, m * self._k[s], self.w[s]):
                    self.tex[s].write(np.ascontiguousarray(flat[src:src + w * h]),
                                      viewport=(x, y, w, h))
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

    def read_texel(self, s, lin):
        """One texel of stream s by linear texel index (FBO readback: probe only)."""
        x, y, w, h, _ = texel_runs(int(lin), 1, self.w[s])[0]
        raw = self._fbo(s).read(viewport=(x, y, w, h), components=4, dtype="f4")
        return np.frombuffer(raw, "f4").reshape(-1, 4)[0]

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
        for obj in [self.tex_attr, *self._fbos, *self.tex]:
            if obj is None:
                continue
            try:
                obj.release()
            except Exception:
                pass
        self.tex = []
        self.tex_attr = None
        self._fbos = [None, None, None]


def live_patches(ranges, prev, capacity: int):
    """[(first word, words)] turning the live mask of ``prev`` into that of
    ``ranges`` (both sets of (start, length)): only words under a range that came
    or went. Rebuilding and comparing the whole mask cost 3.5 ms per paint on a
    24 M-slot atlas, for a change that touches a few blocks."""
    if prev is None:
        return [(0, live_words(ranges, capacity))]
    out, spans = [], []
    for s, n in sorted(set(ranges) ^ set(prev)):
        a, b = int(s) // 32, -(-(int(s) + int(n)) // 32)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    for a, b in spans:
        near = [(s - a * 32, n) for s, n in ranges if s < b * 32 and s + n > a * 32]
        out.append((a, live_words(near, (b - a) * 32)))
    return out


class AtlasDraw:
    """One instanced draw over the atlas (plan phase 4 step 3, P1/P1.5 of
    redesignSplatRender.md): the order buffer holds atlas slot indices written
    by the global sort, the live mask says which slots take part, and the
    indirect command's instanceCount is the survivor count. Two programs: the
    fat splat vertex program (fetches core/shape/SH by slot), or — P1.5, the
    default once the sort's prep dispatch has baked the slot-space attribute
    texture — the SLIM VERT_SPLAT_ATTR (two packed fetches), the same
    pre-bake that makes the per-record path cheap. Per-slot cross-fade
    weights ride the
    ``u_fade_ranges`` uniform table either way."""

    def __init__(self, ctx: moderngl.Context, prog, capacity: int, prog_attr=None):
        self.ctx, self.prog = ctx, prog
        cap = max(1, int(capacity))
        self.capacity = cap
        self.corners = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self.buf_order = ctx.buffer(reserve=cap * 4)
        self.buf_live = ctx.buffer(reserve=-(-cap // 32) * 4)
        self.buf_cmd = ctx.buffer(draw_command(0))
        self.vao = ctx.vertex_array(prog, [(self.corners, "2f", "in_corner")])
        self.vao.bind(prog["in_ord"].location, "i4", self.buf_order, "1i", 0, 0, 1, False)
        # P1.5: the slim attr VAO over the same order buffer (moderngl 5.13
        # ignores "/v" content tokens — bind the divisor explicitly, as in
        # render/splatgpu.py)
        self.prog_attr = prog_attr
        self.vao_attr = None
        if prog_attr is not None:
            self.vao_attr = ctx.vertex_array(
                prog_attr, [(self.corners, "2f", "in_corner")])
            self.vao_attr.bind(prog_attr["in_ord"].location, "i4",
                               self.buf_order, "1i", 0, 0, 1, False)
        self._prev_live = None                       # last range set, for the patches
        self.mask_pop = self.ranges_sum = 0          # diagnostics (set_live)

    def set_live(self, ranges) -> int:
        """Update the live-mask buffer from (start, length) slot ranges,
        uploading only the words that changed since the last call.
        Returns the bytes written (0 when the mask is unchanged)."""
        self.ranges_sum = self.mask_pop = sum(int(n) for _s, n in ranges)
        if _os.environ.get("MINDMAP_SPLAT_PROFILE") == "1":
            # diagnostic: count the bits instead of trusting the sum
            self.mask_pop = int(np.unpackbits(
                live_words(ranges, self.capacity).view(np.uint8)).sum())
        sent = 0
        for first, words in live_patches(ranges, self._prev_live, self.capacity):
            self.buf_live.write(words.tobytes(), offset=first * 4)
            sent += words.nbytes
        self._prev_live = frozenset(ranges)
        return sent

    def fade_uniform(self, p, fade_ranges) -> int:
        """Write the (slot_start, slot_end, weight) cross-fade table into the
        drawn program (slot-indexed draws only: the dense path bakes the
        weights into alpha); returns entries written."""
        n, arr = fade_array(fade_ranges)
        # moderngl exposes the array uniform under its plain name: one raw
        # write covers all FADE_MAX entries.
        _set(p, "u_fade_ranges", raw=arr.tobytes())
        _set(p, "u_n_ranges", value=int(n))
        return n

    def draw(self, atlas: SplatAtlasGpu, view, viewproj, model, viewport_px,
             focal_px, cam_pos, has_sh: bool, alpha_cut=0.008, max_radius=512.0,
             fade_ranges=(), slim=False, tone=(1.0, 1.0, 1.0, 1.0)):
        slim = slim and self.vao_attr is not None and atlas.tex_attr is not None
        p = self.prog_attr if slim else self.prog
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
        _set(p, "u_tone", value=tuple(float(v) for v in tone))  # tone popup
        self.fade_uniform(p, sorted(fade_ranges, key=lambda r: r[0]))
        if slim:
            _set(p, "u_w_attr", value=atlas.w_attr)
            atlas.tex_attr.use(0)
            vao = self.vao_attr
        else:
            atlas.tex[0].use(0)
            atlas.tex[1].use(1)
            atlas.tex[2].use(2)
            vao = self.vao
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
        self.ctx.enable(moderngl.BLEND)
        _depth_mask(self.ctx, False)
        vao.render_indirect(self.buf_cmd, moderngl.TRIANGLE_STRIP, 1)
        _depth_mask(self.ctx, True)
        self.ctx.disable(moderngl.BLEND)

    def release(self):
        for obj in (self.corners, self.buf_order, self.buf_live, self.buf_cmd,
                    self.vao, self.vao_attr):
            try:
                obj.release()
            except Exception:
                pass

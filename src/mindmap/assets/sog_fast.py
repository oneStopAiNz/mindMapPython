"""Table-driven decoder for LOD bundle records in atlas draw mode (pool workers).

``sog_lod.decode_slices`` is the reference: it builds every intermediate array
in f8, slice by slice, then packs. A bundle record only ever needs the three
GPU streams, so this one fills those directly. Every quantised SOG channel is a
lookup, so each chunk carries small tables (position 65536 entries per axis,
scale / colour / opacity 256, the SH palette already interleaved) and a splat
costs one gather per stream. Output equals the reference packers' (tests/unit/
test_sog_fast.py). The bundle pivot is applied here too, which leaves the paint
thread nothing to do but copy bytes.
"""

from __future__ import annotations

import hashlib

import numpy as np

from mindmap.assets.sog_lod import SH_C0, SH_COEFFS, _QUAT_IDX, _inv_log, open_chunk
from mindmap.assets.splat_math import _bbox_and_percentiles, _quant_scale

#: records above this many splats take their robust box from an even sample
STATS_SAMPLE = 65_536
_H = np.float32(np.sqrt(0.5))
#: output slot j of a quaternion whose dropped component is m reads column
#: _QUAT_SRC[m, j] of (rebuilt, packed0, packed1, packed2)
_QUAT_SRC = np.zeros((4, 4), np.int64)
for _m in range(4):
    for _k, _slot in enumerate(_QUAT_IDX[_m]):
        _QUAT_SRC[_m, _slot] = _k + 1
_PACKED = ((np.arange(256) / 255.0 * 2.0 - 1.0) / np.sqrt(2.0)).astype("f4")


class _Tables:
    def __init__(self, ch, degree: int):
        code = np.arange(65536) / 65535.0
        ax = [_inv_log(ch.mins[k] + ((ch.maxs[k] - ch.mins[k]) or 1.0) * code)
              for k in range(3)]
        # Rx(-90) world fix, as every splat path
        self.pos = [(0, ax[0].astype("f4")), (2, ax[2].astype("f4")),
                    (1, (-ax[1]).astype("f4"))]
        self.scale = _quant_scale(ch.scale_code)
        self.color = np.clip((0.5 + SH_C0 * ch.sh0_code).astype("f2"), -6.0, 6.0)
        b = np.arange(256, dtype="f8")
        op = (b / 204.0) ** 2 if ch.v3 else b / 255.0
        self.alpha = np.clip(op, 0.0, 1.0).astype("f2").astype("f4")
        self.sh = None
        k = SH_COEFFS.get(min(degree, ch.bands), 0) if ch.shn is not None else 0
        if k:
            lab = np.arange(ch.palette_count)
            cy, cx = lab // 64, (lab % 64)[:, None] * 15 + np.arange(k)[None, :]
            ok = (cy < ch.cen_h)[:, None] & (cx < ch.cen_w)
            flat = np.where(ok, cy[:, None] * ch.cen_w + cx, 0)
            # last row = zeros, for labels outside the palette
            t = np.zeros((ch.palette_count + 1, 1 + SH_COEFFS[degree], 4), "f2")
            for c in range(3):
                t[:-1, 1:1 + k, c] = np.where(
                    ok, ch.shn_code[ch.cen_planes[c][flat]], 0.0)
            self.sh = t.reshape(len(t), -1)


def _tables(ch, degree: int) -> _Tables:
    cache = ch.__dict__.setdefault("_fast", {})
    t = cache.get(degree)
    if t is None:                       # two workers may both build it: harmless
        t = cache[degree] = _Tables(ch, degree)
    return t


def _quats(ch, sl, out) -> None:
    if ch.v3:
        out[:] = ch._quats(sl)
        return
    q = ch.quats[sl]
    n = len(q)
    p = np.empty((n, 4), "f4")
    p[:, 1:] = _PACKED[q[:, :3]]
    ss = np.einsum("ij,ij->i", p[:, 1:], p[:, 1:])
    p[:, 0] = np.sqrt(np.maximum(0.0, 1.0 - ss))
    p /= np.sqrt(np.maximum(ss, 1.0))[:, None]
    tag = q[:, 3]
    src = _QUAT_SRC[np.maximum(tag, 252) - 252]
    src += np.arange(n)[:, None] * 4
    r = np.take(p.ravel(), src)
    r[tag < 252] = (1.0, 0.0, 0.0, 0.0)
    w, x, y, z = r[:, 0], r[:, 1], r[:, 2], r[:, 3]
    out[:, 0], out[:, 1] = _H * (w + x), _H * (x - w)       # Rx(-90) * r
    out[:, 2], out[:, 3] = _H * (y + z), _H * (z - y)


def _runs(refs):
    """Neighbouring slices of one chunk merged: [(chunk, offset, count)], in the
    reference decoder's order."""
    out = []
    for r in sorted(refs, key=lambda r: r.chunk):           # stable: tree order
        if out and out[-1][0] == r.chunk and out[-1][1] + out[-1][2] == r.offset:
            out[-1][2] += r.count
        else:
            out.append([r.chunk, r.offset, r.count])
    return out


def decode_record(index, refs, degree: int, key: str, pivot=None) -> dict:
    """GPU-ready payload of one (block, level) record; shifted onto ``pivot``
    (and marked ``_shifted``) when the bundle already has one."""
    n = sum(r.count for r in refs)
    stride = 1 + SH_COEFFS.get(degree, 0)
    core = np.empty((n, 4), "f4")
    shape = np.zeros((n, 12), "f2")
    sh = np.zeros((n, stride * 4), "f2")
    at, has_sh = 0, False
    for chunk, offset, count in _runs(refs):
        ch = open_chunk(index.chunk_meta(chunk))
        if offset < 0 or offset + count > ch.n:
            ch.decode(offset, count, degree)                # raises the typed error
        t = _tables(ch, degree)
        sl, o = slice(offset, offset + count), slice(at, at + count)
        lo, hi = ch.lo[sl], ch.hi[sl]
        for dst, (src, lut) in enumerate(t.pos):
            core[o, dst] = lut[lo[:, src] | (hi[:, src].astype("u2") << 8)]
        sh0 = ch.sh0[sl]
        core[o, 3] = t.alpha[sh0[:, 3]]
        _quats(ch, sl, shape[o, 0:4])
        shape[o, 4:7] = t.scale[ch.scales[sl, :3]]
        shape[o, 8:11] = t.color[sh0[:, :3]]
        if t.sh is not None:
            has_sh = True
            lab = ch.labels[sl]
            label = lab[:, 0].astype("i4") | (lab[:, 1].astype("i4") << 8)
            if ch.v3:
                label |= lab[:, 2].astype("i4") << 16
            np.take(t.sh, np.minimum(label, len(t.sh) - 1), axis=0, out=sh[o])
        at += count
    if pivot is not None:
        core[:, :3] -= np.asarray(pivot).astype("f4")
    center = core[:, :3]
    step = max(1, n // STATS_SAMPLE)
    mn, mx = center.min(0), center.max(0)
    _a, _b, p01, _mid, p99 = _bbox_and_percentiles(center[::step])
    return {
        "kind": "splat", "fmt": "sog", "file": str(index.path),
        "sha": hashlib.sha1(key.encode()).hexdigest(), "n": n,
        # views into the packed streams: picking, culling and stats read these
        "center": center, "alpha": core[:, 3], "quat": shape[:, 0:4],
        "scale": shape[:, 4:7], "color": shape[:, 8:11],
        "sh": None, "has_sh": has_sh, "approx_shape": False,
        "bbox_min": mn.astype("f4"), "bbox_max": mx.astype("f4"),
        "robust_min": p01.astype("f4"), "robust_max": p99.astype("f4"),
        "half": ((mx - mn) * 0.5).astype("f4"),
        "robust_extent": float((p99 - p01).max()),
        "_pk_core": core, "_pk_shape": shape.reshape(-1, 4),
        "_pk_sh": sh.reshape(-1, 4), "_pk_degree": int(degree),
        "_shifted": pivot is not None,
        "bytes_cpu": int(core.nbytes + shape.nbytes + sh.nbytes),
    }

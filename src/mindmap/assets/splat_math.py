"""Pure-math helpers of the splat decoder (quaternions, sigmoid, quantised
scales, the exact one-pass robust bbox/percentile stats). Split out of
assets/splat.py to keep that module under the 500-line rule; splat.py re-exports
the public names, so ``from mindmap.assets.splat import qmul_wxyz`` still works."""

from __future__ import annotations

import math

import numpy as np

_F16 = np.float16

# ------------------------------------------------------------------- math

def qmul_wxyz(a, b):
    """Hamilton product of (w,x,y,z) quaternions; a may be a single (4,)."""
    aw, ax, ay, az = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    bw, bx, by, bz = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([aw * bw - ax * bx - ay * by - az * bz,
                     aw * bx + ax * bw + ay * bz - az * by,
                     aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw], axis=-1)


def qrot_wxyz(q, v):
    """Rotate vector(s) v by unit quaternion(s) q (w,x,y,z). Test helper."""
    qv = np.concatenate([np.zeros(v.shape[:-1] + (1,), "f8"),
                         np.asarray(v, "f8")], axis=-1)
    qc = np.stack([q[..., 0], -q[..., 1], -q[..., 2], -q[..., 3]], axis=-1)
    return qmul_wxyz(qmul_wxyz(np.asarray(q, "f8"), qv), qc)[..., 1:]


# World fix for Y-down captures: Rx(-90deg) -> (x,y,z) becomes (x,z,-y).
_QX90 = np.array([math.sqrt(0.5), -math.sqrt(0.5), 0.0, 0.0], "f4")


def _sigmoid(x):
    return np.clip(1.0 / (1.0 + np.exp(-np.clip(x, -60.0, 60.0))), 0.0, 1.0)


def _normalize_quat(q):
    n = np.linalg.norm(q, axis=-1)
    bad = n < 1e-9
    out = q / np.where(bad, 1.0, n)[:, None]
    out[bad] = (1.0, 0.0, 0.0, 0.0)
    return out


def _quant_scale(log_scale):
    """exp(log) clamped to f16-safe, sane capture units."""
    return np.exp(np.clip(log_scale, -20.0, 11.0)).astype(_F16)


#: quantiles the payload's robust box + pivot are taken at (see _finalize)
ROBUST_QS = (1.0, 50.0, 99.0)


def _bbox_and_percentiles(c, qs=ROBUST_QS):
    """(min, max, q_lo, q_mid, q_hi) of an (n,3) cloud — exact, one pass/axis.

    The same numbers as c.min/c.max plus np.percentile(c, qs, axis=0) with the
    default 'linear' interpolation, but obtained from ONE introselect per axis
    instead of three full strided reductions. On a 5M-splat capture those cost
    ~350 ms together and landed inside paintGL (the pump finishes a decode in
    the frame it completes), which is a visible hitch; this costs ~90 ms.
    """
    n = len(c)
    if n == 0:
        z = np.zeros(3, "f8")
        return z.copy(), z.copy(), z.copy(), z.copy(), z.copy()
    last = n - 1
    spans = []                                     # (i0, i1, frac) per quantile
    kth = {0, last}
    for q in qs:
        f = (q / 100.0) * last
        i0 = int(f)
        i1 = min(i0 + 1, last)
        spans.append((i0, i1, f - i0))
        kth.update((i0, i1))
    order = sorted(kth)
    out = [np.empty(3, "f8") for _ in range(5)]
    for ax in range(3):
        p = np.partition(c[:, ax], order)
        # partition places the j-th smallest value at index j for every j in
        # `order`; the other positions are simply unordered.
        val = lambda j: float(p[j])                # noqa: E731
        out[0][ax] = val(0)
        out[1][ax] = val(last)
        for i, (a, b, fr) in enumerate(spans):
            out[2 + i][ax] = val(a) + fr * (val(b) - val(a))
    return tuple(out)


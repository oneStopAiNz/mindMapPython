"""CPU twins of the GPU quad maths for the splat PROFILE probes
(MINDMAP_SPLAT_PROFILE=1, plan redesignSplatRender.md P1). Kept out of the
app modules so those stay under the 500-line rule; nothing here runs unless
the env flag is set."""

from __future__ import annotations

import os as _os
from contextlib import contextmanager

import numpy as np


@contextmanager
def span(vpt, enabled, key):
    """EMA wall-time of the wrapped block into asset_stats[key]; when enabled
    the GL queue is drained first, so the number is true GPU-bound cost."""
    import time
    t0 = time.perf_counter()
    yield
    if enabled:
        vpt.ctx.finish()
    from mindmap.app.viewport_splats import _ema
    vpt.asset_stats[key] = round(_ema(vpt.asset_stats.get(key),
                                      (time.perf_counter() - t0) * 1000.0), 2)


def perrec_rpx(rec, M, view, focal, max_radius, sample: int = 16):
    """On-screen quad radii (the VERT_SPLAT formula) for `sample` survivors
    spread across one record's sorted order buffer. None if unusable."""
    try:
        ic = int(np.frombuffer(rec.buf_cmd.read(size=4, offset=4), "u4")[0])
        if ic <= sample:
            return None
        idx = np.linspace(0, ic - 1, sample).astype("u8")
        sl = np.frombuffer(rec.buf_order.read(), "u4", count=rec.n)[idx]
        pl = rec.payload
        cen = np.asarray(pl["center"], "f8")[sl]
        sc = np.asarray(pl["scale"], "f8")[sl]
        mm = np.asarray(M, "f8")
        vv = np.asarray(view, "f8")
        wp = cen @ mm[:3, :3].T + mm[:3, 3]
        d = np.maximum(-(wp @ vv[2, :3] + vv[2, 3]), 1e-6)
        smax = np.abs(sc) @ np.linalg.norm(mm[:3, :3], axis=0)
        return [round(float(x), 1) for x in
                np.minimum(2.6 * smax * float(focal) / d, float(max_radius))]
    except Exception:                       # noqa: BLE001 — probe only
        return None


def record_paint(vpt, sorted_recs, view, focal, max_radius):
    """PROFILE=1 tail probe for ``_paint_splats``: total GPU-side survivor
    count across ready records + a quad-radius sample of the last sorted one."""
    try:
        vpt.asset_stats["perrec_ic"] = sum(
            vpt._splat_kept_read(e["rec"])
            for e in vpt._splat_gpu.entries.values()
            if e["resident"] and e["rec"] is not None and e["rec"].ready)
    except Exception:                       # noqa: BLE001 — probe only
        pass
    if sorted_recs:
        rpx = perrec_rpx(sorted_recs[-1][0], sorted_recs[-1][1],
                         view, focal, max_radius)
        if rpx:
            vpt.asset_stats["perrec_rpx16"] = rpx


def atlas_rpx(atlas, order_buf, slots, M, view, focal, max_radius,
              sample: int = 16):
    """Same twin for atlas slots (texel reads through SplatAtlasGpu.read_texel)."""
    try:
        mm = np.asarray(M, "f8")
        vv = np.asarray(view, "f8")
        scl = np.linalg.norm(mm[:3, :3], axis=0)
        out = []
        for si in slots[:sample]:
            c = atlas.read_texel(0, int(si))
            sd = atlas.read_texel(1, int(si) * 3 + 1)
            wp = mm[:3, :3] @ c[:3] + mm[:3, 3]
            d = max(-(vv[2, :3] @ wp + vv[2, 3]), 1e-6)
            smax = max(abs(float(sd[0])) * scl[0], abs(float(sd[1])) * scl[1],
                       abs(float(sd[2])) * scl[2])
            out.append(round(float(min(2.6 * smax * float(focal) / d,
                                       float(max_radius))), 1))
        return out
    except Exception:                       # noqa: BLE001 — probe only
        return None


def atlas_probe(atlas, draw, st, M, view, focal, max_radius):
    """PROFILE=1 atlas-side probe (moved out of viewport_splat_atlas for the
    500-line rule): indirect instanceCount + the quad-radius twin at both ends
    of the survivor list (why does fill blow?). Silent unless the env is set."""
    if _os.environ.get("MINDMAP_SPLAT_PROFILE") != "1":
        return
    try:
        ic = int(np.frombuffer(draw.buf_cmd.read(size=4, offset=4), "u4")[0])
        st["atlas_ic"] = ic
        if ic > 32:
            head = np.frombuffer(draw.buf_order.read(size=64), "u4", count=16)
            tail = np.frombuffer(
                draw.buf_order.read(size=64, offset=(ic - 16) * 4),
                "u4", count=16)
            st["atlas_rpx_far"] = atlas_rpx(atlas, draw.buf_order, head,
                                            M, view, focal, max_radius)
            st["atlas_rpx_near"] = atlas_rpx(atlas, draw.buf_order, tail,
                                             M, view, focal, max_radius)
    except Exception:                       # noqa: BLE001 — probe only
        pass

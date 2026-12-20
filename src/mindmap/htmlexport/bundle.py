"""SOG LOD bundle -> one static splat payload for the HTML export.

The viewer is a single self-sustaining file with no fetches, so in-browser
chunk streaming of a bundle is not possible (the heavy bundle's seven levels
hold ~107 M splats). Instead the export bakes ONE LOD level — by default the
COARSEST, the set the app always loads first (Stage A in
``app/viewport_splat_bundle.py``) — as a regular splat payload the existing
viewer pass draws verbatim.

Placement replicates ``_bundle_place`` exactly: pivot and robust box come from
the bounded LEVEL-0 percentile sample (262k splats, fixed seed, so CLI and
GUI exports are identical), the hard bbox unions in the coarse splats' own
extremes, and ``seat_min_y`` is that sample's p01 floor — the same numbers the
viewport seats the bundle on. Decimation prunes the sparse tails p1/p99
measure, so the placement is never calibrated on the coarse level itself.

SH is deliberately OFF (``sh_degree=0`` decode): the 16-texel SH stream is
about two thirds of a bundle's bin bytes and buys only view-dependent shimmer
in a static viewer. ``level`` (``--lod``) selects the baked level, clamped to
the bundle's own count.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from mindmap.assets.glb import AssetError
from mindmap.assets.sog_lod import decode_slices, sample_positions
from mindmap.assets.sog_lod_tree import load_lod_index
from mindmap.assets.splat_math import _bbox_and_percentiles


def bake_bundle_payload(path, level: int | None = None) -> dict:
    """``.../lod-meta.json`` -> a PLY-contract splat payload (raises AssetError
    exactly like the viewport's bundle pump, so the baker's quarantine path
    stays uniform)."""
    real = Path(path).resolve()
    index = load_lod_index(real)
    want = index.lod_levels - 1 if level is None else int(level)
    lod = max(0, min(want, index.lod_levels - 1))
    refs = [ref for _, ref in index.slices(lod)]
    if not refs:
        raise AssetError(str(real), "parse",
                         f"bundle has no splats at LOD level {lod}")
    payload = decode_slices(index, refs, 0, f"bundle|{real}|L{lod}")

    # _bundle_place twin: placement stats from the level-0 sample, hard bbox
    # unioned with the coarse splats, everything shifted onto one pivot so the
    # exported bytes sit in the same pivot frame the app's records use.
    centers = np.asarray(payload["center"], "f4")
    mn_c, mx_c = centers.min(0), centers.max(0)
    try:                                    # sample failure never sinks a load
        src = sample_positions(index)
    except Exception:                       # noqa: BLE001 — coarse fallback
        src = None
    if src is None or len(src) < 64:
        src = centers                       # pre-fix path, as the viewport
    mn, mx, p01, _mid, p99 = _bbox_and_percentiles(src)
    bbox_mn = np.minimum(mn, mn_c)
    bbox_mx = np.maximum(mx, mx_c)
    piv = np.median(src, axis=0).astype("f8")

    payload["center"] = (centers - piv).astype("f4")
    payload["bbox_min"] = (bbox_mn - piv).astype("f4")
    payload["bbox_max"] = (bbox_mx - piv).astype("f4")
    payload["robust_min"] = (p01 - piv).astype("f4")
    payload["robust_max"] = (p99 - piv).astype("f4")
    payload["half"] = ((bbox_mx - bbox_mn) * 0.5).astype("f4")
    payload["seat_min_y"] = float(p01[1] - piv[1])
    payload["robust_extent"] = float((p99 - p01).max())
    payload["fmt"] = "sog-lod"
    payload["has_sh"] = False
    payload["sh"] = None
    payload["approx_shape"] = False
    payload["lod"] = lod
    payload["lod_requested"] = want
    return payload

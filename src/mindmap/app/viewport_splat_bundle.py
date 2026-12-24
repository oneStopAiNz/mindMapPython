"""SOG LOD bundle support for the viewport (plan splatLODimplmentation.md).

A bundle is one manifest node (kind "splat", file = .../lod-meta.json). The
tree's leaves are grouped into spatial BLOCKS (``assets/sog_lod_blocks.py``), and
a record is (block, level). Stage A loads every block at the COARSEST level, so
the whole scene is on screen as a fallback (View ▸ Max Splat LOD caps how FAR
refinement goes the other way — never finer than the selected level); then the
placement is computed from a
bounded stride SAMPLE of the bundle's LEVEL-0 data (``sog_lod.sample_positions``)
— exactly as the PLY path computes its pivot/seat/extent from the full capture.
Calibrating on the coarsest level instead mis-scales and floats the asset, because
decimation drops the sparse tail the percentiles measure (see the module docstring
in ``assets/sog_lod.py``). Every later record is decoded on demand
(``_bundle_request``, also used by the Stage B refinement in ``viewport_splat_refine``)
and shifted by the SAME pivot and seat, so a finer record lines up with the parent
and never moves it.

Only the main thread touches GL: pool workers return plain arrays, and the
paint path reads them (``_bundle_poll`` runs once per paint).

Measured on the heavy 53.7 M bundle (chunk-keyed version): Stage A is 838,717
splats, ~1.2 s on the CPU. (Placing from the tree's leaf boxes instead was tried
first and put the bundle ~1,900 units off the scene: leaf boxes are much larger
than the splats they hold.)

Gated by config ``splat.lod_bundles`` (default off until phase 6).
"""

from __future__ import annotations

import hashlib
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from mindmap.assets.glb import AssetError
from mindmap.assets.sog_fast import decode_record
from mindmap.assets.sog_lod import decode_slices, sample_positions
from mindmap.assets.sog_lod_blocks import build_blocks
from mindmap.assets.sog_lod_tree import is_bundle_path, load_lod_index
from mindmap.assets.splat_math import _bbox_and_percentiles
from mindmap.entities import AssetEntity
from mindmap.render.matrix import trs

BUNDLE_WORKERS = 8      # Stage B decode pool (was 4; the 2026-12-24 flight
                        # replay showed the queue, not GL, was the catch-up
                        # bottleneck during budget refits)
#: a block that changes level cross-fades old -> new over this many seconds
FADE_SECONDS = 0.25
_PAYLOAD_SHIFT = ("bbox_min", "bbox_max", "robust_min", "robust_max")


class _Bundle:
    """Runtime state of one bundle path. A record (block, level) moves through
    ``futures`` (decoding) -> ``raw`` (decoded, not yet shifted) -> ``chunks``
    (placed on the bundle pivot). ``drawn``/``prev``/``used``/``cpu_bytes`` are
    the Stage B state, owned by ``viewport_splat_refine``."""

    def __init__(self, key, real, index, blocks, level, sh_degree):
        self.key = key                       # the manifest "file" string
        self.real = real                     # resolved path, seeds the record keys
        self.index = index
        self.blocks = blocks
        self.level = level                   # coarsest level: Stage A, always drawn
        self.sha = hashlib.sha1(f"bundle|{real}".encode()).hexdigest()  # parent cache key
        self.sh_degree = sh_degree
        self.counts = blocks.counts
        self.coarse = {(b, level) for b in range(blocks.n) if blocks.counts[b, level] >= 0}
        self.total = blocks.n
        self.futures = {}                    # (block, level) -> Future
        self.place_fut = None                # level-0 placement sample Future
        self.place_pts = None                # its (m,3) result, consumed at place
        self.raw = {}                        # (block, level) -> payload, before shift
        self.failed = set()                  # finer records that could not decode
        self.summary = None                  # set once Stage A is in
        self.piv = None                      # pivot shared by every level
        self.chunks = {}                     # (block, level) -> placed payload
        self.cpu_bytes = {}                  # (block, level) -> payload bytes on the CPU
        self.pseudo = {}                     # (parent uid, block[, 'pf']) -> draw node
        self.drawn = np.full(blocks.n, level, np.int64)   # level drawn per block
        self.prefetch = {}                   # block -> level placed, not yet on the GPU
        self.blend = {}                      # block -> (coarser level, weight) cross-fading in
        self.blend_prefetch = {}             # block -> level of a placed, not-yet-resident blend
        self.r_ref = None                    # (B,) median splat radius per block at the coarse level
        self.ramp_q = None                   # last frame's fitted ramp offset (hysteresis)
        self.pin_slack = 0.0                 # last frame's near-pin relaxation (fit_ramp_budget)
        self.ring_d = None                   # level-boundary sphere radii (ring overlay)
        self.prio = None                     # (B,) decode/upload rank per block (viewport_splat_refine.block_priority)
        self.prev = None                     # last selection (hysteresis)
        self.visible = None                  # per block, last frame's frustum + depth test
        self.box_mn = self.box_mx = None     # (B, 3) robust box per block, pivot-shifted
        self.cull_mn = self.cull_mx = None   # (B, 3) padded cull box (bbox + 3σ)
        self.seen = None                     # (B,) paint each block was last on screen
        self.fade = {}                       # block -> (old level, start time)
        self.budget = 0                      # splats the last fit was given
        self.used = {}                       # (block, level) -> frame last wanted / drawn
        self.error = None

    def progress(self) -> float:
        done = sum(1 for k in self.coarse if k in self.raw or k in self.chunks)
        return done / self.total if self.total else 1.0

    def complete(self) -> bool:
        return self.error is None and self.summary is not None


class SplatBundleMixin:
    """Viewport mixin: LOD bundle lifecycle and the per-block draw nodes.
    Needs: asset_nodes, _splat_payloads, _splat_files, _splat_bundles,
    _asset_source, _asset_mark_ready, _asset_pending_sync, _splat_fail,
    _splat_gpu, splat_sh_degree, splat_lod_bundles,
    asset_stats, update."""

    _bundle_pool = None
    splat_lod_bundles = False        # set from config splat.lod_bundles at startup

    @classmethod
    def _pool(cls):
        if cls._bundle_pool is None:
            cls._bundle_pool = ThreadPoolExecutor(BUNDLE_WORKERS,
                                                  thread_name_prefix="splat-lod")
        return cls._bundle_pool

    def bundles_busy(self) -> bool:
        return any(st.futures or st.place_fut is not None
                   for st in self._splat_bundles.values())

    def _bundle_open(self, path):
        """Pump entry for a bundle path (main thread). Raises AssetError."""
        if not self.splat_lod_bundles:
            raise AssetError(str(path), "parse",
                             "LOD bundles are off; set splat.lod_bundles to true "
                             "in config/mindmap.json and restart")
        old = self._splat_bundles.get(str(path))
        if old is not None and (old.complete() or old.futures
                                or old.place_fut is not None):
            if old.complete():
                self._bundle_mark_parents(old)
            return
        real = self._asset_source(path)
        index = load_lod_index(real)
        blocks = build_blocks(index)
        level = index.lod_levels - 1
        st = _Bundle(str(path), str(real), index, blocks, level, self.splat_sh_degree)
        if not st.coarse:
            raise AssetError(str(path), "parse", "bundle has no splats at its coarsest level")
        self._splat_bundles[str(path)] = st
        for key in sorted(st.coarse):
            self._bundle_request(st, *key)
        # placement stats from a bounded level-0 sample (positions only), in
        # parallel with Stage A: decimation biases the coarsest level's own
        # percentiles, and placing from it floats/mis-scales the asset
        try:
            st.place_fut = self._pool().submit(sample_positions, index)
        except Exception:                         # noqa: BLE001 — sample optional
            st.place_fut = None
        self.update()

    def _bundle_request(self, st, block, level) -> bool:
        """Queue one (block, level) record on the pool. A finer level needs the
        Stage A pivot, so it is refused until the parent is placed. Returns
        False when the record cannot be queued (not yet, or failed before)."""
        key = (block, level)
        if key in st.futures or key in st.raw or key in st.chunks:
            return True
        if st.error is not None or key in st.failed:
            return False
        if st.summary is None and key not in st.coarse:
            return False
        refs = st.blocks.refs.get(key)
        if not refs:
            return False
        seed = f"{st.real}|{block}|{level}|{st.sh_degree}"
        if self._atlas_mode() == "draw":     # GPU-ready bytes, shifted on the worker
            st.futures[key] = self._pool().submit(
                _decode_ready, st.index, refs, st.sh_degree, seed, st.piv)
        else:
            st.futures[key] = self._pool().submit(
                decode_slices, st.index, refs, st.sh_degree, seed)
        return True

    def _bundle_record(self, st, block, level):
        """The placed payload of (block, level), or None while it is decoding."""
        return st.chunks.get((block, level))

    def _bundle_poll(self):
        """Collect finished decodes; place Stage A once all of it is in, then
        shift every later record onto the pivot (once per paint)."""
        for st in list(self._splat_bundles.values()):
            if st.error is not None:
                continue
            for key, fut in list(st.futures.items()):
                if not fut.done():
                    continue
                del st.futures[key]
                try:
                    st.raw[key] = fut.result()
                except Exception as ex:                  # noqa: BLE001 — quarantine
                    if key not in st.coarse:
                        st.failed.add(key)               # drop the finer record only
                        continue
                    err = ex if isinstance(ex, AssetError) \
                        else AssetError(st.key, "parse", str(ex))
                    self._bundle_fail(st, err)
                    break
            if st.error is not None:
                continue
            if st.summary is None:
                if st.place_fut is not None and st.place_fut.done():
                    try:
                        st.place_pts = st.place_fut.result()
                    except Exception:           # noqa: BLE001 — coarse fallback
                        st.place_pts = None
                    st.place_fut = None
                if (st.place_fut is None
                        and all(k in st.raw for k in st.coarse)):
                    self._bundle_place(st)
            else:
                for key in list(st.raw):
                    self._bundle_shift(st, key)

    def _bundle_place(self, st):
        """Pivot, seat and extent from a level-0 sample (as the PLY path on the
        full capture), then shift every Stage A record onto that pivot and make
        the parent ready. Without a usable sample (no level-0 slices, or a
        decode failure) fall back to the Stage A coarse splats — the previous
        behaviour. The sample fixes placement only; Stage A still provides the
        hard bbox extremes (it is the full coarse set) and the record set."""
        centers = np.concatenate([st.raw[k]["center"] for k in sorted(st.coarse)])
        mn_c, mx_c = centers.min(0), centers.max(0)
        src = st.place_pts
        if src is None or len(src) < 64:
            src = centers                        # coarse fallback (pre-fix path)
            mn, mx, p01, _mid, p99 = _bbox_and_percentiles(src)
            bbox_mn, bbox_mx = mn, mx
        else:
            # placement percentiles/pivot from the level-0 sample; keep the
            # union bbox (coarse extremes ∪ sample) for the hard min/max
            mn, mx, p01, _mid, p99 = _bbox_and_percentiles(src)
            bbox_mn, bbox_mx = np.minimum(mn, mn_c), np.maximum(mx, mx_c)
        piv = np.median(src, axis=0).astype("f8")
        st.piv = piv
        st.summary = {
            "kind": "splat", "fmt": "sog-lod", "file": st.key, "sha": st.sha,
            "n": int(len(centers)), "has_sh": True, "sh": None,
            "pivot": piv, "bytes_cpu": 0,
            "robust_min": (p01 - piv).astype("f4"), "robust_max": (p99 - piv).astype("f4"),
            "bbox_min": (bbox_mn - piv).astype("f4"), "bbox_max": (bbox_mx - piv).astype("f4"),
            "half": ((bbox_mx - bbox_mn) * 0.5).astype("f4"),
            "seat_min_y": float(p01[1] - piv[1]),
            "robust_extent": float((p99 - p01).max()),
        }
        self._splat_payloads[st.sha] = st.summary
        st.place_pts = None                      # the sample has done its job
        for key in list(st.raw):
            self._bundle_shift(st, key)
        st.box_mn = np.array([st.chunks[(b, st.level)]["robust_min"]
                              for b in range(st.blocks.n)], "f8")
        st.box_mx = np.array([st.chunks[(b, st.level)]["robust_max"]
                              for b in range(st.blocks.n)], "f8")
        st.cull_mn = np.array([st.chunks[(b, st.level)]["cull_mn"]
                               for b in range(st.blocks.n)], "f8")
        st.cull_mx = np.array([st.chunks[(b, st.level)]["cull_mx"]
                               for b in range(st.blocks.n)], "f8")
        st.r_ref = np.array([_median_splat_radius(st.chunks[(b, st.level)])
                             for b in range(st.blocks.n)], "f8")
        self._bundle_mark_parents(st)

    def _bundle_shift(self, st, key):
        """Move one decoded record onto the bundle pivot and seat it."""
        payload = st.raw.pop(key)
        piv = st.piv
        if not payload.get("_shifted"):
            if "_pk_core" in payload:            # center is a view into the stream
                payload["center"] -= piv.astype("f4")
            else:
                payload["center"] = (payload["center"] - piv.astype("f4")).astype("f4")
            for k in _PAYLOAD_SHIFT:
                payload[k] = (payload[k] - piv).astype("f4")
        if "cull_mn" not in payload:
            _pad_cull_box(payload)
        payload["seat_min_y"] = st.summary["seat_min_y"]
        payload["sha"] = f"{st.sha}:{key[0]}:{key[1]}"
        self._splat_payloads[payload["sha"]] = payload
        st.chunks[key] = payload
        st.cpu_bytes[key] = int(payload["bytes_cpu"])

    def _bundle_mark_parents(self, st):
        """Every pending node for this bundle becomes ready (the 100 % moment)."""
        for node in self.asset_nodes:
            if node.get("kind") == "splat" and node.get("file") == st.key \
                    and node["state"] == "pending":
                self._asset_mark_ready(node, st.sha)
        self._splat_files[st.key] = st.sha
        self._asset_pending_sync()
        self.update()

    def _bundle_fail(self, st, ex):
        st.error = str(ex)
        for fut in st.futures.values():
            fut.cancel()
        st.futures.clear()
        if st.place_fut is not None:
            st.place_fut.cancel()
            st.place_fut = None
        self.asset_stats["quarantined"].append(str(ex))
        self._splat_fail(st.key)
        self.update()

    def _bundle_model(self, parent, st):
        """World model of a parent node, seated like _asset_effective_pos (ready)."""
        tr = parent["transform"]
        seat = -float(st.summary["seat_min_y"]) * float(tr["scale"][1])
        pos = [tr["position"][0], tr["position"][1] + seat, tr["position"][2]]
        return trs(position=pos, rotation_euler=tr["rotation"], scale=tr["scale"])

    def _bundle_draw_nodes(self) -> list:
        """One draw node per (visible parent, block) at the level the block is
        drawn at, plus the spatial-blend partner of a block inside its ring's
        fade band (both weighted so the boundary reads as a gradient); plus a
        prefetch node (not drawn, only uploaded) for a record that is placed
        but not yet on the GPU."""
        out = []
        live = set()
        for parent in self.asset_nodes:
            if parent.get("kind") != "splat" or not parent.get("visible", True):
                continue
            st = self._splat_bundles.get(parent.get("file"))
            if st is None or not st.complete():
                continue
            uid = parent.get("uid")
            live.add(uid)
            model = np.asarray(self._bundle_model(parent, st), "f8")
            mk = model.tobytes()
            # only blocks the refinement pass found on screen (the paint pass
            # culls the same way; building the rest is wasted per-frame work)
            seen = range(st.blocks.n) if st.visible is None else np.flatnonzero(st.visible)
            for b in seen:
                payload = st.chunks.get((b, int(st.drawn[b])))
                if payload is not None:
                    out.extend(self._bundle_blend(
                        st, parent, model, mk, uid, b,
                        self._bundle_fade(st, parent, model, mk, uid, b, payload)))
            for b, lv in st.prefetch.items():
                payload = st.chunks.get((b, lv))
                if payload is not None:
                    node = self._bundle_node(st, parent, model, mk, (uid, b, "pf"),
                                             payload, True)
                    node["_down"] = lv > int(st.drawn[b])    # frees memory: never gated
                    out.append(node)
            for b, lv in st.blend_prefetch.items():
                payload = st.chunks.get((b, lv))
                if payload is not None:
                    out.append(self._bundle_node(st, parent, model, mk, (uid, b, "bpf"),
                                                 payload, True))
        for st in self._splat_bundles.values():
            for key in [k for k in st.pseudo if k[0] not in live]:
                del st.pseudo[key]
        return out

    def _bundle_blend(self, st, parent, model, mk, uid, b, nodes):
        """Apply the spatial ring blend to one block's draw nodes: when the block
        sits in its ring's fade band (``st.blend``) the coarser record is drawn
        alongside the primary one, the two weighted by the blend factor so the
        ring boundary sweeps past as a gradient instead of popping. Suppressed
        while a temporal level-switch fade is running (that already cross-fades)."""
        blend = st.blend.get(int(b))
        if blend is None or len(nodes) != 1:
            return nodes
        lv, w = blend
        if w <= 0.0:
            return nodes
        payload = st.chunks.get((b, lv))
        if payload is None:
            return nodes
        node = nodes[0]
        node["_fade"], partner = opaque_cross_fade(w)
        node["_fading"] = True
        sec = self._bundle_node(st, parent, model, mk, (uid, b, "fb"), payload, False)
        sec["_fade"], sec["_fading"] = partner, True
        return [node, sec]

    def _bundle_fade(self, st, parent, model, mk, uid, b, payload):
        """Draw nodes of one visible block: its drawn record, and during a level
        switch (``st.fade``) also the record it replaces, cross-faded by ``_fade``."""
        now = time.perf_counter()
        fade = getattr(st, "fade", {}).get(b)
        new = self._bundle_node(st, parent, model, mk, (uid, b), payload, False)
        new["_fade"], new["_fading"] = 1.0, False
        if fade is None or now - fade[1] >= FADE_SECONDS:
            return [new]
        old = st.chunks.get((b, fade[0]))
        if old is None:
            return [new]
        t = (now - fade[1]) / FADE_SECONDS
        old_w, new_w = opaque_cross_fade(t)
        new["_fade"], new["_fading"] = new_w, True
        old_node = self._bundle_node(st, parent, model, mk, (uid, b, "fo"), old, False)
        old_node["_fade"], old_node["_fading"] = old_w, True
        return [old_node, new]

    def _bundle_node(self, st, parent, model, mk, key, payload, prefetch):
        node = st.pseudo.get(key)
        if node is None:
            node = st.pseudo[key] = {"kind": "splat", "name": f"{parent.get('name')}#{key[1]}"}
        node["_model"] = model
        node["_owner"] = parent              # click-select resolves chunk -> asset
        node["_prefetch"] = prefetch
        node["_bundle"] = True
        # atlas priority class (app/viewport_splat_atlas.py): the block's drawn
        # record ("draw") always uploads; partners and prefetched upgrades
        # ("fo"/"fb"/"pf"/"bpf") are SECONDARY — the atlas sheds their intake
        # first when VRAM pressure rises so the drawn set can't be thrashed.
        node["_role"] = key[2] if len(key) > 2 else "draw"
        p = getattr(st, "prio", None)
        node["_lod_prio"] = float(p[key[1]]) if p is not None else 0.0
        node["cullable"] = bool(parent.get("cullable", True))
        # The tone keys (brightness/gamma/contrast/saturation) live on the real
        # node; the chunk pseudo-node is what the draw passes read for u_tone,
        # so mirror all four every frame (2026-12-22: LOD chunks stayed dark).
        for k in AssetEntity.TONE_KEYS:
            node[k] = float(parent.get(k, 1.0))
        if node.get("sha") == payload["sha"] and node.get("_mk") == mk:
            return node                                   # geometry unchanged since last frame
        A, t = model[:3, :3], model[:3, 3]
        # cull on the PADDED box (hard centre bbox + 3 sigma): the robust
        # p1-p99 box leaves coarse splats painting outside it, so culling on it
        # pops chunks at the screen edge while their content is still in frame
        mn = np.asarray(payload.get("cull_mn", payload["robust_min"]), "f8")
        mx = np.asarray(payload.get("cull_mx", payload["robust_max"]), "f8")
        node["sha"] = payload["sha"]
        node["_mk"] = mk
        node["center"] = (A @ ((mn + mx) * 0.5) + t).tolist()
        node["half"] = (np.abs(A) @ ((mx - mn) * 0.5)).tolist()
        return node


def _decode_ready(index, refs, degree, seed, piv) -> dict:
    """Pool worker: everything a record needs before its upload."""
    payload = decode_record(index, refs, degree, seed, piv)
    if piv is not None:
        _pad_cull_box(payload)
    return payload


def _pad_cull_box(payload) -> None:
    pad = _cull_pad(payload)
    payload["cull_mn"] = (payload["bbox_min"] - pad).astype("f4")
    payload["cull_mx"] = (payload["bbox_max"] + pad).astype("f4")


def _cull_pad(payload) -> float:
    """World-unit pad a record's culling box needs beyond the hard centre bbox:
    a splat paints a quad reaching ~3 sigma past its centre. p95 of the
    geometric-mean sigma (same measure as ``_median_splat_radius``) keeps one
    outlier splat from inflating the block's box past usefulness; the AABB
    test is conservative on top."""
    sc = np.asarray(payload["scale"], "f8")
    if not len(sc):
        return 0.0
    sig = np.cbrt(np.maximum(sc, 1e-9).prod(1))
    return 3.0 * float(np.percentile(sig, 95))


def opaque_cross_fade(t: float) -> tuple:
    """(outgoing, incoming) weights at ``t`` in [0, 1]: the incoming record fades
    in OVER the still opaque outgoing one, which only then fades away. Weights
    of ``1 - t`` and ``t`` let the background through: two half-weight layers of
    a solid surface cover 75 % of it, a flash on every level switch."""
    return min(1.0, 2.0 * (1.0 - t)), min(1.0, 2.0 * t)


def _median_splat_radius(payload) -> float:
    """Median geometric-mean sigma of a coarse record's splats (bundle frame).
    The ramp oracle calibrates each block's detail need by this: levels halve the
    count, so a coarser level's splats are ~sqrt(2) wider and hit one pixel at a
    predictable distance."""
    sc = np.asarray(payload["scale"], "f8")
    if not len(sc):
        return 1e-3
    return float(np.median(np.cbrt(np.maximum(sc, 1e-9).prod(1))))

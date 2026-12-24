"""SOG chunk decoder for LOD bundles: one slice of one chunk -> splat payload.

Decodes the V2 and V3 SOG layouts written by splat-transform (``read-sog.ts``):
WebP attribute textures plus 256-entry codebooks and a 3-band SH palette. V3
differs in the quaternion (exp map), opacity (``(b/204)^2``) and SH label (24-bit).
The output
is the same payload dict the PLY decoder produces (``assets/splat.py``), so the
existing GPU record, shaders and packers consume it unchanged.

Frame and transforms match the PLY path: positions are log-space on disk
(``invLog``), then the same Rx(-90) fix; quaternions are smallest-three,
then ``qmul(QX90, q)``; scales are codebook logs, exponentiated; colour is the
DC codebook value through ``0.5 + SH_C0*f_dc``; opacity is linear. The frame
was verified against the source PLY in phase 0 (plan section 2a).

Payloads are in the bundle's own frame (no per-slice pivot shift); the bundle
node carries the placement. Chunk textures are decoded once and cached, so the
LOD levels of one chunk share the work.
"""

from __future__ import annotations

import hashlib
import json
import threading
from collections import OrderedDict
from pathlib import Path

import numpy as np
from PIL import Image

from mindmap.assets.glb import AssetError
from mindmap.assets.splat import SH_C0
from mindmap.assets.splat_math import (_F16, _QX90, _bbox_and_percentiles,
                                       _normalize_quat, _quant_scale, qmul_wxyz)
from mindmap.assets.sog_lod_tree import SliceRef

#: SH coefficients per channel kept for each degree (file holds 15 for 3 bands)
SH_COEFFS = {1: 3, 2: 8, 3: 15}
#: smallest-three quaternion: which output slots the three packed values fill,
#: for each dropped (largest) component index 0..3 (read-sog.ts QUAT_IDX)
_QUAT_IDX = np.array([[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]])
#: Decoded chunk textures kept for the next records, in bytes. Records are
#: decoded in view-priority order across the scene, and a fine chunk holds up to
#: ~500 k splats for a ~40 k record: with room for only a few chunks nearly
#: every record paid the WebP decode again (over half of the load time).
CHUNK_CACHE_BYTES = 1 << 30
_opening: dict = {}                     # key -> lock of the worker opening it
_chunks: "OrderedDict[str, ChunkTextures]" = OrderedDict()
_lock = threading.Lock()


def _fail(path, detail, kind="parse"):
    raise AssetError(str(path), kind, detail)


def _inv_log(v):
    return np.sign(v) * (np.exp(np.abs(v)) - 1.0)


def _load_rgba(path: Path, need: int):
    """Flat (w*h, 4) uint8 RGBA of a WebP texture; must cover ``need`` texels."""
    try:
        with Image.open(path) as im:
            arr = np.asarray(im.convert("RGBA"), dtype=np.uint8)
    except FileNotFoundError:
        _fail(path, "texture not found", "not-found")
    except (OSError, ValueError) as ex:
        _fail(path, f"cannot decode texture: {ex}")
    h, w = arr.shape[:2]
    if w * h < need:
        _fail(path, f"texture holds {w * h} texels, chunk needs {need}")
    return arr.reshape(-1, 4), w, h


class ChunkTextures:
    """The decoded textures and codebooks of one SOG chunk (``meta.json``)."""

    def __init__(self, meta_path):
        self.path = Path(meta_path)
        try:
            meta = json.loads(self.path.read_text(encoding="utf-8"))
        except FileNotFoundError:
            _fail(self.path, "chunk meta not found", "not-found")
        except (OSError, ValueError) as ex:
            _fail(self.path, f"cannot read chunk meta: {ex}")
        if not isinstance(meta, dict) or meta.get("version") not in (2, 3):
            _fail(self.path, "only SOG meta versions 2 and 3 are supported")
        n = meta.get("count")
        if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
            _fail(self.path, "chunk count must be a positive integer")
        self.meta = meta
        self.v3 = meta["version"] == 3
        self.n = n
        base = self.path.parent
        try:
            means = meta["means"]
            self.mins = np.asarray(means["mins"], "f8")
            self.maxs = np.asarray(means["maxs"], "f8")
            self.lo, _, _ = _load_rgba(base / means["files"][0], n)
            self.hi, _, _ = _load_rgba(base / means["files"][1], n)
            self.quats, _, _ = _load_rgba(base / meta["quats"]["files"][0], n)
            self.scales, _, _ = _load_rgba(base / meta["scales"]["files"][0], n)
            self.scale_code = np.asarray(meta["scales"]["codebook"], "f8")
            self.sh0, _, _ = _load_rgba(base / meta["sh0"]["files"][0], n)
            self.sh0_code = np.asarray(meta["sh0"]["codebook"], "f8")
            self._load_sh(base, meta.get("shN"), n)
        except KeyError as ex:
            _fail(self.path, f"chunk meta is missing {ex}")

    def _load_sh(self, base: Path, shn, n: int):
        self.shn = None
        if shn is None:
            return
        bands = shn.get("bands")
        if bands not in (1, 2, 3):
            _fail(self.path, f"unsupported SH bands {bands!r}")
        self.bands = bands
        self.palette_count = int(shn["count"])
        self.shn_code = np.asarray(shn["codebook"], "f4")
        centroids, self.cen_w, self.cen_h = _load_rgba(base / shn["files"][0], 0)
        if self.cen_w != 64 * 15:
            _fail(self.path, "SH centroid texture has an unexpected width")
        # one contiguous plane per colour channel: the palette gather then reads
        # 1-D memory instead of strided columns of the RGBA texture
        self.cen_planes = [np.ascontiguousarray(centroids[:, c]) for c in range(3)]
        self.labels, _, _ = _load_rgba(base / shn["files"][1], n)
        self.shn = True

    @property
    def nbytes(self) -> int:
        arrays = [self.lo, self.hi, self.quats, self.scales, self.sh0]
        if self.shn is not None:
            arrays += [self.labels, *self.cen_planes]
        return sum(a.nbytes for a in arrays)

    # ------------------------------------------------------------ decoding
    def decode(self, offset: int, count: int, sh_degree: int = 3) -> dict:
        """Payload for splats ``[offset, offset+count)`` of this chunk."""
        if count <= 0 or offset < 0 or offset + count > self.n:
            _fail(self.path, f"slice [{offset}, {offset + count}) outside chunk of {self.n}")
        sl = slice(offset, offset + count)

        lo = self.lo[sl].astype(np.int64)
        hi = self.hi[sl].astype(np.int64)
        pos = np.empty((count, 3), "f8")
        for k in range(3):
            v = lo[:, k] | (hi[:, k] << 8)
            span = (self.maxs[k] - self.mins[k]) or 1.0
            pos[:, k] = _inv_log(self.mins[k] + span * (v / 65535.0))
        center = np.empty((count, 3), "f4")
        center[:, 0] = pos[:, 0]
        center[:, 1] = pos[:, 2]              # Rx(-90) world fix, as the PLY path
        center[:, 2] = -pos[:, 1]

        quat = self._quats(sl)
        scale = _quant_scale(self.scale_code[self.scales[sl, :3]])
        f_dc = self.sh0_code[self.sh0[sl, :3]]
        color = (0.5 + SH_C0 * f_dc).astype(_F16)     # UNCLAMPED, as the PLY path
        alpha = np.clip(self._opacity(sl), 0.0, 1.0).astype(_F16)

        sh = None
        if self.shn is not None and sh_degree > 0:
            sh = self._sh(sl, min(sh_degree, self.bands))
        key = f"{self.path}|{offset}|{count}|{sh_degree}"
        return make_payload(str(self.path), key, center, quat, scale.astype(_F16),
                            color, alpha, sh)

    def _opacity(self, sl):
        b = self.sh0[sl, 3].astype("f8")
        if self.v3:
            return (b / 204.0) ** 2
        return b / 255.0

    def _quats(self, sl):
        q = self.quats[sl].astype("f8")
        if self.v3:
            return qmul_wxyz(_QX90, _expmap_unit(q[:, :3])).astype(_F16)
        tag = q[:, 3].astype(np.int64)
        valid = (tag >= 252) & (tag <= 255)
        packed = (q[:, :3] / 255.0 * 2.0 - 1.0) / np.sqrt(2.0)
        m = np.clip(tag - 252, 0, 3)
        rows = np.arange(len(q))
        rot = np.zeros((len(q), 4))
        rot[rows[:, None], _QUAT_IDX[m]] = packed
        rot[rows, m] = np.sqrt(np.maximum(0.0, 1.0 - np.sum(packed * packed, axis=1)))
        rot[~valid] = (1.0, 0.0, 0.0, 0.0)
        return qmul_wxyz(_QX90, _normalize_quat(rot)).astype(_F16)

    def _sh(self, sl, degree: int):
        """Channel-major f_rest (n, 3*k) through the label -> palette -> codebook path."""
        k = SH_COEFFS[degree]
        lab = self.labels[sl]
        label = lab[:, 0].astype(np.int32) | (lab[:, 1].astype(np.int32) << 8)
        if self.v3:
            label |= lab[:, 2].astype(np.int32) << 16
        cy = label // 64
        cx = (label % 64)[:, None] * 15 + np.arange(k, dtype=np.int32)[None, :]  # 15 = file coeffs/channel
        ok = ((label < self.palette_count)[:, None] & (cy < self.cen_h)[:, None]
              & (cx < self.cen_w))
        flat = np.where(ok, cy[:, None] * self.cen_w + cx, 0)
        out = np.zeros((len(label), 3 * k), np.float32)
        for c in range(3):
            vals = np.take(self.cen_planes[c], flat)
            out[:, c * k:(c + 1) * k] = np.where(ok, np.take(self.shn_code, vals), 0.0)
        return out.astype(_F16)


def _expmap_unit(b):
    """Unit quaternions (w, x, y, z) from SOG v3 exp-map bytes (n, 3), as
    ``quat-expmap.ts`` decodes them: ``p = (b - 128) / 127``, ``theta = |p| pi/2``."""
    p = (b - 128.0) / 127.0
    r = np.sqrt(np.sum(p * p, axis=1))
    t = (np.pi / 2) * r
    k = np.where(r > 1e-12, np.sin(t) / np.maximum(r, 1e-12), np.pi / 2)
    rot = np.empty((len(p), 4))
    rot[:, 0] = np.cos(t)
    rot[:, 1:] = p * k[:, None]
    return _normalize_quat(rot)


def make_payload(file: str, key: str, center, quat, scale, color, alpha, sh) -> dict:
    """The splat payload dict (PLY contract) from decoded arrays. ``key`` seeds
    the sha that keys the GPU cache; robust stats are taken from ``center``."""
    mn, mx, p01, _piv, p99 = _bbox_and_percentiles(center)
    payload = {
        "kind": "splat", "fmt": "sog",
        "file": file,
        "sha": hashlib.sha1(key.encode()).hexdigest(),
        "n": int(len(center)),
        "center": center, "quat": quat, "scale": scale,
        "color": color, "alpha": alpha,
        "sh": sh, "has_sh": sh is not None,
        "approx_shape": False,
        "bbox_min": mn.astype("f4"), "bbox_max": mx.astype("f4"),
        "robust_min": p01.astype("f4"), "robust_max": p99.astype("f4"),
        "half": ((mx - mn) * 0.5).astype("f4"),
        "robust_extent": float((p99 - p01).max()),
    }
    payload["bytes_cpu"] = int(sum(a.nbytes for a in (center, quat, scale, color, alpha))
                               + (sh.nbytes if sh is not None else 0))
    return payload


def open_chunk(meta_path) -> ChunkTextures:
    """Cached ChunkTextures for a chunk ``meta.json`` (LRU by bytes).
    Thread-safe: different chunks decode in parallel, one chunk only once."""
    key = str(Path(meta_path).resolve())
    with _lock:
        ch = _chunks.get(key)
        if ch is not None:
            _chunks.move_to_end(key)
            return ch
        gate = _opening.setdefault(key, threading.Lock())
    with gate:
        with _lock:
            ch = _chunks.get(key)                 # another worker just opened it
        if ch is not None:
            return ch
        try:
            ch = ChunkTextures(meta_path)         # outside the shared lock
            with _lock:
                _chunks[key] = ch
                total = sum(c.nbytes for c in _chunks.values())
                while total > CHUNK_CACHE_BYTES and len(_chunks) > 1:
                    total -= _chunks.popitem(last=False)[1].nbytes
        finally:
            with _lock:
                _opening.pop(key, None)
    return ch


def decode_ref(index, ref: SliceRef, sh_degree: int = 3) -> dict:
    """Payload for one tree slice (``LodIndex`` + ``SliceRef``)."""
    return open_chunk(index.chunk_meta(ref.chunk)).decode(
        ref.offset, ref.count, sh_degree)


#: splats sampled (uniform random, fixed seed) from level 0 to calibrate a
#: bundle's placement: the robust p1/p99 land within ~0.01 raw units of the
#: full set (regular strides alias with splat ordering and bias outward ~0.5).
#: NOTE: the sample MUST span every level-0 chunk (a bounded chunk subset shifts
#: the seat/fit percentiles and misaligns GLBs authored against the full-sample
#: placement — regression found 2026-12-24). Load speed comes from P4 pre-packing,
#: not from shrinking this sample.
PLACE_SAMPLE_BUDGET = 262_144


def _means_only(meta_path):
    """(mins, maxs, lo, hi) of one chunk's means textures, WITHOUT decoding
    quats/scales/sh — placement stats need positions only. ``None`` instead of
    raising: a sample failure must never break a load, placement just falls
    back to the coarse level."""
    try:
        meta = json.loads(Path(meta_path).read_text(encoding="utf-8"))
        means = meta["means"]
        base = Path(meta_path).parent
        mins = np.asarray(means["mins"], "f8")
        maxs = np.asarray(means["maxs"], "f8")
        lo, _, _ = _load_rgba(base / means["files"][0], meta["count"])
        hi, _, _ = _load_rgba(base / means["files"][1], meta["count"])
        return mins, maxs, lo, hi
    except (OSError, ValueError, KeyError, AssetError):
        return None


def sample_positions(index, budget: int = PLACE_SAMPLE_BUDGET,
                     seed: int = 0) -> np.ndarray:
    """Uniform-random sample of the bundle's LEVEL-0 means -> (m,3) float64
    positions in the bundle frame (same Rx(-90) fix as ``decode``).

    Placement must not be calibrated on the coarsest level: decimation prunes
    exactly the sparse tails the percentiles measure, so a 78k-splat level-6
    set sits on a p1 floor ~1 unit and ~4 units of depth away from the real
    capture (measured on piazzo) — the same asset then loads 2 % mis-scaled
    and visibly floated versus the PLY path. Level 0 IS the source capture,
    and its means textures are a fraction of the chunk bytes, so a bounded
    random sample recovers the full-set statistics (span error <0.01,
    measured). A fixed seed keeps placement reproducible across loads."""
    refs = [ref for _, ref in index.slices(0)]
    total = sum(r.count for r in refs)
    if not total:
        return np.zeros((0, 3), "f8")
    ratio = min(1.0, float(budget) / total)
    rng = np.random.default_rng(seed)
    by_chunk: dict = {}
    for ref in refs:
        by_chunk.setdefault(ref.chunk, []).append(ref)
    out = []
    for chunk in sorted(by_chunk):
        grid = _means_only(index.chunk_meta(chunk))
        if grid is None:
            continue
        mins, maxs, lo, hi = grid
        rows = []
        for ref in by_chunk[chunk]:
            if ratio >= 1.0:
                rows.append(np.arange(ref.offset, ref.offset + ref.count))
            else:
                want = max(1, int(ref.count * ratio))
                rows.append(ref.offset + rng.choice(ref.count, want,
                                                    replace=False))
        if not rows:
            continue
        sel = np.concatenate(rows)
        pos = np.empty((len(sel), 3), "f8")
        for k in range(3):
            v = lo[sel, k].astype(np.int64) | (hi[sel, k].astype(np.int64) << 8)
            span = (maxs[k] - mins[k]) or 1.0
            pos[:, k] = _inv_log(mins[k] + span * (v / 65535.0))
        fixed = np.empty((len(sel), 3), "f8")
        fixed[:, 0] = pos[:, 0]
        fixed[:, 1] = pos[:, 2]              # Rx(-90), as decode()
        fixed[:, 2] = -pos[:, 1]
        out.append(fixed)
    return np.concatenate(out) if out else np.zeros((0, 3), "f8")


_PAYLOAD_KEYS = ("center", "quat", "scale", "color", "alpha")


def merge_payloads(parts: list, file: str, key: str) -> dict:
    """Concatenate decoded slices into one payload (same sh degree in every part)."""
    arrays = {k: np.concatenate([p[k] for p in parts]) for k in _PAYLOAD_KEYS}
    sh = (np.concatenate([p["sh"] for p in parts])
          if parts[0]["sh"] is not None else None)
    return make_payload(file, key, arrays["center"], arrays["quat"], arrays["scale"],
                        arrays["color"], arrays["alpha"], sh)


def decode_slices(index, refs, sh_degree: int = 3, key: str = "") -> dict:
    """Payload of several slices (a block of a bundle). Slices are grouped by
    chunk so each chunk's textures are opened once, however many slices it holds.
    Pure CPU: runs on the pool."""
    by_chunk: dict = {}
    for ref in refs:
        by_chunk.setdefault(ref.chunk, []).append(ref)
    parts = []
    for chunk in sorted(by_chunk):
        ch = open_chunk(index.chunk_meta(chunk))
        parts.extend(ch.decode(r.offset, r.count, sh_degree) for r in by_chunk[chunk])
    payload = merge_payloads(parts, str(index.path), key)
    # P4 (redesignSplatRender.md): pre-pack the shift-invariant streams HERE on
    # the worker so the paint pass only uploads bytes — the numpy pack_sh spike
    # (~1 GB temporaries on 5 M splats, the ~630 ms load hitch) leaves the frame.
    # Core is NOT pre-packed: its centres are pivot-shifted later (_bundle_shift).
    # These are exactly pack_shape/pack_sh output, so atlas contents stay byte-
    # identical to the CPU-pack path (parity by construction).
    from mindmap.render.splatpack import pack_shape, pack_sh
    payload["_pk_shape"] = np.ascontiguousarray(pack_shape(payload).reshape(-1, 4))
    payload["_pk_sh"] = np.ascontiguousarray(pack_sh(payload, sh_degree).reshape(-1, 4))
    payload["_pk_degree"] = int(sh_degree)
    payload["bytes_cpu"] += int(payload["_pk_shape"].nbytes + payload["_pk_sh"].nbytes)
    return payload

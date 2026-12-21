"""3D Gaussian Splat -> CPU render payloads (splat plan M1).

Qt-free, GL-free decoder for the standard splat containers:

* 3DGS binary ``.ply`` (INRIA/Postshot layout: x,y,z, f_dc_0..2, f_rest_*
  (9/24/45 of them), opacity, scale_0..2 in LOG space, rot_0..3 quaternion in
  w,x,y,z order — scalar-first is confirmed by antimatter15/splat packing the
  identity rotation's 255 into rot byte 0). COLMAP-era captures are Y-down;
  the decoder bakes the world fix Rx(-90deg): center (x,y,z)->(x,z,-y) and
  q' = qx(-90) (x) q. f_rest is stored UNTOUCHED in the capture frame — the
  shader evaluates view-dependent SH with the view vector rotated back into
  that same frame, so no Wigner rotation of the coefficients is needed.
  The DC color is stored unclamped (0.5 + SH_C0*f_dc): the reference
  renderer clamps only after summing all SH bands.
  PlayCanvas/SuperSplat exports are the same layout except for the alpha
  attribute: they may carry ``opacity_linear`` — the opacity already in
  linear 0..1 space (sigmoid baked by the exporter), written instead of, or
  alongside, the logit ``opacity``. When present it wins (the exporter's own
  rule), and values above 1 (decimated/merged scenes) clamp to 1. No sigmoid
  is applied to it. Axis convention is unchanged (Y-down), so the world fix
  above still applies.
* ``.splat`` (antimatter15): 32 B records are
  ``pos f32x3 | scale f32x3 | rgba u8x4 | rot u8x4`` with each quaternion
  component packed as ``v*128+128`` in (w,x,y,z) order. Legacy 16 B records
  are ``pos f32x3 | rgba u8x4`` only: decoded as isotropic 0.01-unit spheres
  (the reference viewer's own fallback) and flagged ``approx_shape``. These
  exports are already Y-up, so NO axis fix is applied to either bin layout.

Decoding is INCREMENTAL: ``SplatDecoder.step(budget)`` consumes at most
``budget`` file bytes so the viewport pump can share the 16 ms frame budget
with gigabyte-scale PLYs. The SHA1 is computed from the streamed bytes — no
second pass (ply sections after the vertex block, e.g. faces, are not read
and therefore not hashed).

Storage dtypes here are payload-side (f16 for everything but centers); the
GPU upload (u8 color, f8 SH, interleaved packing) happens in
app/viewport_splats.py. Per-node seating follows the GLB convention, but the
ORIGIN is the per-axis MEDIAN of the splat centers, not the bbox mid: the
gizmo pivot then sits in the capture's mass even when stray sky/floor
splats stretch the bbox (a whole-piazza scan otherwise rotates about thin
air). The payload carries the hard bbox min/max plus a robust p1-p99 box
(``robust_min/max``/``robust_extent``): the ground lift seats on the p1
floor (a floater below never lifts the subject into the sky) and imports
auto-scale on the robust extent (viewport_splats._splat_autofit), while the
node world AABB — pick, focus, culling, outline — uses the robust box too.

Errors raise mindmap.assets.glb.AssetError with kind in {"not-found",
"parse"} so the pumps' quarantine path is uniform.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np

from mindmap.assets.glb import AssetError
from mindmap.assets.splat_math import (  # noqa: F401 - qmul/qrot re-exported
    ROBUST_QS, _F16, _QX90, _bbox_and_percentiles, _normalize_quat, _quant_scale,
    _sigmoid, qmul_wxyz, qrot_wxyz)

SPLAT_EXTENSIONS = (".ply", ".splat")

SH_C0 = 0.28209479177387814
LEGACY_SPLAT_SCALE = 0.01          # antimatter15 fallback for 16 B records
_PLY_TYPES = {"char": "i1", "int8": "i1", "uchar": "u1", "uint8": "u1",
              "short": "i2", "int16": "i2", "ushort": "u2", "uint16": "u2",
              "int": "i4", "int32": "i4", "uint": "u4", "uint32": "u4",
              "float": "f4", "float32": "f4", "double": "f8", "float64": "f8"}
_REQUIRED = ("x", "y", "z", "scale_0", "scale_1", "scale_2",
             "rot_0", "rot_1", "rot_2", "rot_3", "f_dc_0", "f_dc_1",
             "f_dc_2")
_ALPHA_FIELDS = ("opacity_linear", "opacity")   # PlayCanvas rule: linear wins
_MAX_ROWS_PER_CHUNK = 1 << 16      # bounds temp churn inside one step()


def is_splat_file(path) -> bool:
    return Path(path).suffix.lower() in SPLAT_EXTENSIONS


def _fail(path, detail):
    raise AssetError(str(path), "parse", detail)



# ------------------------------------------------------------------ header

def _parse_ply_header(text, path):
    """Validate a binary_little_endian PLY header.

    Returns (vertex_count, vertex_props [(name, typestr)...], alpha_field)
    where alpha_field is the opacity column to decode ("opacity_linear"
    wins when present). Raises AssetError for anything the splat loader
    cannot honor.
    """
    if "format binary_little_endian 1.0" not in text:
        _fail(path, "ply: only binary_little_endian is supported")
    vertex_count, props, in_vertex, saw_vertex = 0, [], False, False
    for ln in text.splitlines():
        parts = ln.split()
        if not parts:
            continue
        if parts[0] == "element":
            if len(parts) != 3:
                _fail(path, "ply: bad element line")
            if saw_vertex:
                in_vertex = False              # post-vertex data is ignored
            elif parts[1] == "vertex":
                vertex_count, in_vertex, saw_vertex = int(parts[2]), True, True
            else:
                _fail(path, f"ply: element {parts[1]!r} before vertex")
        elif parts[0] == "property" and in_vertex:
            if len(parts) < 3:
                _fail(path, "ply: bad property line")
            if parts[1] == "list":
                _fail(path, "ply: list property on vertex element")
            t = _PLY_TYPES.get(parts[1])
            if t is None:
                _fail(path, f"ply: unknown type {parts[1]!r}")
            props.append((parts[2], t))
    if not saw_vertex:
        _fail(path, "ply: no vertex element")
    if vertex_count <= 0:
        _fail(path, "ply: no splats")
    names = {n for n, _ in props}
    missing = [r for r in _REQUIRED if r not in names]
    alpha_field = next((a for a in _ALPHA_FIELDS if a in names), None)
    if alpha_field is None:
        missing.append("opacity")
    if missing:
        _fail(path, f"not a gaussian splat ply (missing {missing[:4]})")
    return vertex_count, props, alpha_field


# ----------------------------------------------------------------- decoder

class SplatDecoder:
    """Incremental file->payload decoder. step(budget_bytes) advances;
    returns True once the payload is ready. Malformed input raises
    AssetError. The pump holds one per in-flight file; it closes itself at
    completion (or use as a context manager)."""

    def __init__(self, path):
        self.path = Path(path)
        if not self.path.exists():
            raise AssetError(str(self.path), "not-found")
        self.size = self.path.stat().st_size
        self.fmt = None                     # "ply" | "splat16" | "splat32"
        self.n = 0
        self.rows_done = 0
        self.done = False
        self._f = open(self.path, "rb")
        self._sha = hashlib.sha1()
        self._state = "begin"               # begin -> header -> rows -> done
        self._text = b""                    # raw header bytes (ply)
        self._cursor = 0                    # write index into the arrays
        self._sh_k = 0
        self._opacity_field = "opacity"     # "opacity_linear" on PlayCanvas ply
        self._alpha_is_linear = False
        self._payload = None

    # -- file plumbing (every byte that must land in the sha goes through here)
    def _read(self, k):
        buf = self._f.read(k)
        if len(buf) != k:
            _fail(self.path, f"unexpected end of file ({k - len(buf)} bytes short)")
        self._sha.update(buf)
        return buf

    def _readline(self):
        line = self._f.readline()
        if not line:
            _fail(self.path, "unexpected end of file in header")
        self._sha.update(line)
        return line

    def step(self, budget: int) -> bool:
        """Consume up to budget bytes of file IO. Returns the done state."""
        if self.done:
            return True
        if self._state == "begin":
            self._begin()
        if self._state == "header" and not self._read_header(budget):
            return False
        self._decode_rows(budget)
        if self._cursor >= self.n:
            self._finalize()
        return self.done

    def close(self):
        if not self._f.closed:
            self._f.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    @property
    def payload(self):
        if not self.done:
            raise AssetError(str(self.path), "parse", "payload not ready")
        return self._payload

    @property
    def progress(self) -> float:
        return self.rows_done / self.n if self.n else 0.0

    @property
    def file_fraction(self) -> float:
        """Share of the file consumed so far (bytes / size). Moves from the
        first header byte, so it is a usable bar before the row count is known."""
        if self.done:
            return 1.0
        if self._f.closed or not self.size:
            return 0.0
        return min(1.0, self._f.tell() / self.size)

    # -- format dispatch
    def _begin(self):
        if self._peek(4) == b"ply\n":
            self.fmt = "ply"
            self._state = "header"
            return
        self.fmt = self._sniff_bin()
        if self.fmt is None:
            _fail(self.path, "not a ply/splat file")
        self.n = self.size // (32 if self.fmt == "splat32" else 16)
        if self.n == 0:
            _fail(self.path, "no splats")
        self._alloc()
        self._state = "rows"

    def _peek(self, k):
        pos = self._f.tell()
        buf = self._f.read(k)
        self._f.seek(pos)
        return buf

    def _peek_at(self, off, k):
        pos = self._f.tell()
        self._f.seek(off)
        buf = self._f.read(k)
        self._f.seek(pos)
        return buf

    def _sniff_bin(self):
        """Decide 32 B vs 16 B records by byte-plausibility: v2 carries three
        float32 scales at byte 12 (finite, 1e-4..1e4); a v1 file hits RGBA
        bytes there and reads as NaN or absurd magnitudes with high
        probability (0xFF.. is NaN, 0x00.. is 0.0)."""
        if self.size >= 32 and self.size % 32 == 0:
            dt = np.dtype([("pos", "<f4", 3), ("scale", "<f4", 3),
                           ("rgba", "u1", 4), ("rot", "u1", 4)])
            for off in (0, self.size - 32):
                r = np.frombuffer(self._peek_at(off, 32), dt)[0]
                if not (np.all(np.isfinite(r["pos"]))
                        and np.all((r["scale"] > 1e-4) & (r["scale"] < 1e4))):
                    break
            else:
                return "splat32"
        if self.size >= 16 and self.size % 16 == 0:
            r = np.frombuffer(
                self._peek_at(0, 16),
                np.dtype([("pos", "<f4", 3), ("rgba", "u1", 4)]))[0]
            if np.all(np.isfinite(r["pos"])):
                return "splat16"
        return None

    # -- ply header
    def _read_header(self, budget: int) -> bool:
        while budget > 0:
            line = self._readline()
            self._text += line
            budget -= len(line)
            if line.startswith(b"end_header"):
                break
        if b"end_header" not in self._text:
            return False                      # header incomplete: retry later
        text = self._text.decode("ascii", errors="replace")
        if not text.startswith("ply\n"):
            _fail(self.path, "bad ply magic")
        self.n, props, self._opacity_field = _parse_ply_header(text, self.path)
        self._alpha_is_linear = self._opacity_field == "opacity_linear"
        sh_idx = sorted(int(n[len("f_rest_"):]) for n, _ in props
                        if n.startswith("f_rest_"))
        if sh_idx and (sh_idx != list(range(len(sh_idx)))
                       or len(sh_idx) % 3):
            _fail(self.path, "f_rest indices not contiguous / not RGB groups")
        self._sh_k = len(sh_idx)
        self._dt = np.dtype({"names": [n for n, _ in props],
                             "formats": [f"<{t}" for _, t in props],
                             "offsets": list(np.cumsum(
                                 [0] + [np.dtype(f"<{t}").itemsize
                                        for _, t in props])[:-1]),
                             "itemsize": sum(np.dtype(f"<{t}").itemsize
                                             for _, t in props)})
        self._row_bytes = self._dt.itemsize
        self._alloc()
        self._state = "rows"
        return True

    # -- storage
    def _alloc(self):
        n = self.n
        self._center = np.empty((n, 3), "f4")
        self._quat = np.empty((n, 4), _F16)
        self._scale = np.empty((n, 3), _F16)
        self._color = np.empty((n, 3), _F16)
        self._alpha = np.empty(n, _F16)
        self._sh = np.empty((n, self._sh_k), _F16) if self._sh_k else None

    # -- decode loop
    def _decode_rows(self, budget: int):
        if self._cursor >= self.n:
            return
        row_bytes = self._row_bytes if self.fmt == "ply" else \
            (32 if self.fmt == "splat32" else 16)
        while budget > 0 and self._cursor < self.n:
            rows = min(self.n - self._cursor,
                       max(1, budget // row_bytes), _MAX_ROWS_PER_CHUNK)
            chunk = self._read(rows * row_bytes)
            budget -= rows * row_bytes
            self._decode_chunk(chunk, self._cursor, rows)
            self._cursor += rows
            self.rows_done = self._cursor

    def _decode_chunk(self, buf, off, rows):
        s = slice(off, off + rows)
        if self.fmt == "ply":
            raw = np.frombuffer(buf, self._dt)
            col = lambda n: np.asarray(raw[n], "f4")
            c = np.stack([col("x"), col("y"), col("z")], -1)
            c[..., 1], c[..., 2] = c[..., 2], -c[..., 1]      # Rx(-90)
            self._center[s] = c
            q = _normalize_quat(np.stack([col("rot_0"), col("rot_1"),
                                          col("rot_2"), col("rot_3")], -1))
            self._quat[s] = qmul_wxyz(_QX90, q).astype(_F16)
            self._scale[s] = _quant_scale(np.stack([col("scale_0"),
                                                    col("scale_1"),
                                                    col("scale_2")], -1))
            self._color[s] = (0.5 + SH_C0 * np.stack(
                [col("f_dc_0"), col("f_dc_1"), col("f_dc_2")], -1)
                ).astype(_F16)   # UNCLAMPED: shader adds SH bands, then max(0)
            op = col(self._opacity_field)      # "opacity" | "opacity_linear"
            self._alpha[s] = (np.clip(op, 0.0, 1.0) if self._alpha_is_linear
                              else _sigmoid(op)).astype(_F16)
            if self._sh is not None:
                self._sh[s] = np.stack(
                    [np.asarray(raw[f"f_rest_{i}"], "f4")
                     for i in range(self._sh_k)], -1).astype(_F16)  # capture frame
        elif self.fmt == "splat32":
            raw = np.frombuffer(
                buf, np.dtype([("pos", "<f4", 3), ("scale", "<f4", 3),
                               ("rgba", "u1", 4), ("rot", "u1", 4)]))
            self._center[s] = raw["pos"]
            self._scale[s] = np.clip(raw["scale"], 1e-5, 1e4).astype(_F16)
            self._color[s] = (raw["rgba"][:, :3] / 255.0).astype(_F16)
            self._alpha[s] = (raw["rgba"][:, 3] / 255.0).astype(_F16)
            q = (raw["rot"].astype("f4") - 128.0) / 128.0
            self._quat[s] = _normalize_quat(q).astype(_F16)
        else:                                                  # splat16
            raw = np.frombuffer(
                buf, np.dtype([("pos", "<f4", 3), ("rgba", "u1", 4)]))
            self._center[s] = raw["pos"]
            self._scale[s] = LEGACY_SPLAT_SCALE
            self._color[s] = (raw["rgba"][:, :3] / 255.0).astype(_F16)
            self._alpha[s] = (raw["rgba"][:, 3] / 255.0).astype(_F16)
            self._quat[s] = np.array([1.0, 0.0, 0.0, 0.0], _F16)

    # -- finalize
    def _finalize(self):
        c = self._center
        # Robust, outlier-proof placement stats (a handful of far floaters in
        # a 5M capture otherwise dominate a raw min/median): one pass gives the
        # pivot, the fit extent and the seat.
        #   pivot = per-axis MEDIAN  -> gizmo turns about the visible mass,
        #           not an air-inflated bbox mid
        #   p1 / p99 span          -> dense extent for auto-fit scale AND the
        #           ground line (bottom 1%), so a stray below never lifts the
        #           whole capture off the floor
        # _bbox_and_percentiles computes the hard bbox and those quantiles in a
        # single introselect per axis; the three separate numpy passes it
        # replaced cost ~350 ms of paint time on a 5M capture (M6).
        mn, mx, p01, piv, p99 = _bbox_and_percentiles(c)
        robust = float((p99 - p01).max())
        seat = float(p01[1]) - float(piv[1])         # pivot-relative, like mn
        c -= piv                                     # origin == median pivot
        mn, mx = mn - piv, mx - piv
        arrays = [self._center, self._quat, self._scale, self._color, self._alpha]
        if self._sh is not None:
            arrays.append(self._sh)
        self._payload = {
            "kind": "splat", "fmt": self.fmt, "file": str(self.path),
            "sha": self._sha.hexdigest(), "n": int(self.n),
            "center": self._center, "quat": self._quat, "scale": self._scale,
            "color": self._color, "alpha": self._alpha,
            "sh": self._sh, "has_sh": self._sh is not None,
            "approx_shape": self.fmt == "splat16",
            "bbox_min": mn.astype("f4"), "bbox_max": mx.astype("f4"),
            # outlier-proof box: the node world AABB (pick, focus, culling,
            # selection outline) derives from THIS; the hard bbox above stays
            # as the full data extent (e.g. for byte accounting/debugging)
            "robust_min": (p01 - piv).astype("f4"),
            "robust_max": (p99 - piv).astype("f4"),
            "half": ((mx - mn) * 0.5).astype("f4"),
            # robust ground (1st pct, relative to pivot); a few floaters below
            # the dense floor never float the capture into the air
            "seat_min_y": seat,
            "robust_extent": robust,
            "bytes_cpu": int(sum(a.nbytes for a in arrays)),
        }
        self._state = "done"
        self.done = True
        self.close()


def load_payload(path) -> dict:
    """Blocking decode; same payload as stepping a SplatDecoder to done."""
    d = SplatDecoder(path)
    while not d.step(1 << 24):
        pass
    return d.payload

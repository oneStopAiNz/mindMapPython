"""Binary payload builder — geometry/texture bytes collected into one blob.

The export stores every float array (positions, normals, uvs, indices,
curve/cone geometry, text meshes) plus PNG-encoded textures in a single
byte buffer; the JSON metadata references slices as ``{"o": off,
"n": length, "t": type}``. Slices are 4-byte aligned so the viewer can wrap
them in typed-array views without copying. ``pack.py`` gzip+base64 encodes
the finished buffer (or writes it as a sidecar file in split mode).
"""

from __future__ import annotations

import hashlib

import numpy as np

_ALIGN = 4


class BinBuilder:
    def __init__(self) -> None:
        self._buf = bytearray()

    # ------------------------------------------------------------------ state
    def __len__(self) -> int:
        return len(self._buf)

    @property
    def nbytes(self) -> int:
        return len(self._buf)

    def bytes(self) -> bytes:
        return bytes(self._buf)

    # ------------------------------------------------------------------ adds
    def _pad(self) -> None:
        rem = len(self._buf) % _ALIGN
        if rem:
            self._buf += b"\x00" * (_ALIGN - rem)

    def add_array(self, arr, kind: str) -> dict:
        """Append a numpy array as raw typed bytes; returns the bin ref.

        ``kind`` labels the logical content ("pos"/"nor"/"uv"/"idx"/...) so
        the viewer can assert the dtype it constructs a view for."""
        a = np.ascontiguousarray(arr)
        self._pad()
        off = len(self._buf)
        self._buf += a.tobytes()
        return {"o": off, "n": len(a.tobytes()), "t": kind}

    def add_floats(self, arr) -> dict:
        return self.add_array(np.asarray(arr, "f4"), "f32")

    def add_indices(self, arr) -> dict:
        return self.add_array(np.asarray(arr, "u4"), "u32")

    def add_halfs(self, arr) -> dict:
        """Raw IEEE-754 half-float bytes (splat shape/SH textures — the viewer
        wraps them in a Uint16Array and uploads straight as HALF_FLOAT)."""
        return self.add_array(np.asarray(arr, "f2").reshape(-1), "f16")

    def add_png(self, png: bytes) -> tuple:
        """Append encoded image bytes; returns (ref, content-sha) — the sha
        lets callers dedupe identical textures across payloads."""
        self._pad()
        off = len(self._buf)
        self._buf += png
        ref = {"o": off, "n": len(png), "t": "img"}
        return ref, hashlib.sha1(png).hexdigest()

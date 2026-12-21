"""SOG LOD bundle index: ``lod-meta.json`` -> validated tree of chunk slices.

A PlayCanvas/splat-transform LOD bundle is a folder holding ``lod-meta.json``,
a spatial tree and one SOG chunk folder per ``filenames`` entry. Each leaf
refers, per LOD level, to a contiguous slice ``[offset, offset+count)`` of one
chunk. This module only parses and validates that index (Qt-free, GL-free);
texture decoding lives in ``assets/sog_lod.py``.

Layout mirrors splat-transform ``src/lib/readers/read-lod.ts`` (v1, and the
pre-versioning files that omit ``version``). Errors raise ``AssetError`` with
kind ``parse`` so the pumps' quarantine path stays uniform.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from mindmap.assets.glb import AssetError


@dataclass(frozen=True)
class SliceRef:
    """One LOD level of one leaf: splats ``[offset, offset+count)`` of a chunk."""
    chunk: int          # index into LodIndex.filenames
    lod: int
    offset: int
    count: int


@dataclass(frozen=True)
class Leaf:
    """A tree leaf: its world-space bound and its per-level slices."""
    bound_min: tuple
    bound_max: tuple
    refs: dict = field(default_factory=dict)      # lod -> SliceRef


@dataclass(frozen=True)
class LodIndex:
    path: Path
    lod_levels: int
    counts: tuple               # total splats per level (from lod-meta.json)
    filenames: tuple            # chunk meta.json paths, relative to the bundle
    leaves: tuple               # Leaf, in tree order
    root_min: tuple
    root_max: tuple

    def base_dir(self) -> Path:
        return self.path.parent

    def chunk_meta(self, chunk: int) -> Path:
        return self.path.parent / self.filenames[chunk]

    def slices(self, lod: int):
        """Every (leaf, SliceRef) at one level, tree order."""
        out = []
        for leaf in self.leaves:
            ref = leaf.refs.get(lod)
            if ref is not None:
                out.append((leaf, ref))
        return out


LOD_NAME = "lod-meta.json"


def is_bundle_path(path) -> bool:
    """True for a SOG LOD bundle index (``.../lod-meta.json``)."""
    return str(path).replace("\\", "/").lower().endswith(LOD_NAME)


def _fail(path, detail):
    raise AssetError(str(path), "parse", detail)


def _int(v, path, what):
    if isinstance(v, bool) or not isinstance(v, int) or v < 0:
        _fail(path, f"{what} must be a non-negative integer")
    return v


def _vec3(v, path, what):
    if not isinstance(v, list) or len(v) != 3:
        _fail(path, f"{what} must be a 3-vector")
    return tuple(float(x) for x in v)


def parse_lod_meta(text: str, path) -> LodIndex:
    """Validate and index a ``lod-meta.json`` document.

    Raises AssetError(kind="parse") on malformed JSON, an unsupported version,
    out-of-range references, or per-level counts that disagree with the tree."""
    path = Path(path)
    try:
        meta = json.loads(text)
    except ValueError as ex:
        _fail(path, f"invalid JSON: {ex}")
    if not isinstance(meta, dict):
        _fail(path, "top level must be an object")
    version = meta.get("version")
    if version not in (None, 1):
        _fail(path, f"unsupported lod-meta version {version!r}")
    levels = meta.get("lodLevels")
    if isinstance(levels, bool) or not isinstance(levels, int) or levels <= 0:
        _fail(path, "lodLevels must be a positive integer")
    filenames = meta.get("filenames")
    if not isinstance(filenames, list) or not all(isinstance(f, str) for f in filenames):
        _fail(path, "filenames must be a list of strings")
    counts = meta.get("counts")
    if counts is not None:
        if not isinstance(counts, list) or len(counts) != levels:
            _fail(path, "counts must hold one entry per LOD level")
        counts = tuple(_int(c, path, "counts entry") for c in counts)
    tree = meta.get("tree")
    if not isinstance(tree, dict):
        _fail(path, "tree must be an object")

    leaves: list[Leaf] = []
    totals = [0] * levels
    root_lo = [float("inf")] * 3
    root_hi = [float("-inf")] * 3

    def walk(node, depth):
        if depth > 256:
            _fail(path, "tree is nested too deeply")
        if not isinstance(node, dict):
            _fail(path, "tree node must be an object")
        children = node.get("children")
        if children is not None and not isinstance(children, list):
            _fail(path, "children must be a list")
        bound = node.get("bound")
        if bound is not None:
            lo = _vec3(bound.get("min"), path, "bound.min")
            hi = _vec3(bound.get("max"), path, "bound.max")
            for k in range(3):
                root_lo[k] = min(root_lo[k], lo[k])
                root_hi[k] = max(root_hi[k], hi[k])
        lods = node.get("lods")
        if lods is not None:
            if not isinstance(lods, dict) or not bound:
                _fail(path, "a leaf needs lods and a bound")
            refs = {}
            for key, ref in lods.items():
                try:
                    lod = int(key)
                except ValueError:
                    _fail(path, f"LOD key {key!r} is not an integer")
                if not 0 <= lod < levels or not isinstance(ref, dict):
                    _fail(path, f"LOD {key!r} out of range")
                chunk = _int(ref.get("file"), path, "file")
                if chunk >= len(filenames):
                    _fail(path, f"file index {chunk} out of range")
                offset = _int(ref.get("offset"), path, "offset")
                count = _int(ref.get("count"), path, "count")
                refs[lod] = SliceRef(chunk, lod, offset, count)
                totals[lod] += count
            leaves.append(Leaf(lo, hi, refs))
        for child in children or []:
            walk(child, depth + 1)

    walk(tree, 0)
    if counts is not None:
        for lod in range(levels):
            if totals[lod] != counts[lod]:
                _fail(path, f"LOD {lod} count mismatch: expected {counts[lod]}, "
                            f"tree holds {totals[lod]}")
    if not leaves:
        _fail(path, "tree has no leaves")
    return LodIndex(path, levels, counts if counts is not None else tuple(totals),
                    tuple(filenames), tuple(leaves),
                    tuple(root_lo), tuple(root_hi))


def load_lod_index(path) -> LodIndex:
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise AssetError(str(path), "not-found")
    except OSError as ex:
        _fail(path, f"cannot read: {ex}")
    return parse_lod_meta(text, path)

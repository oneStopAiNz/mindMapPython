"""Spatial blocks for SOG LOD bundles (plan phase 3, Option A).

A block is a fixed group of consecutive tree leaves (tree order keeps siblings
adjacent). It is the unit of GPU records and of LOD selection: a record is
(block, level), holding the slices of the block's leaves at that level. Each
leaf's slices sit in a different chunk file at every level, so a block's record
is merged from several files (``assets/sog_lod.decode_slices``).

Counts, raw-frame bounds and slice refs are built once here. Pure Python/numpy:
no Qt, no GL.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from mindmap.assets.sog_lod_tree import LodIndex

#: target number of blocks for a whole bundle (1,483 leaves -> 248 blocks)
BLOCK_TARGET = 256


@dataclass(frozen=True)
class Blocks:
    size: int               # leaves per block (the last block may hold fewer)
    counts: np.ndarray      # (B, L) int64 splats per block and level; -1 = no slice
    mn: np.ndarray          # (B, 3) raw-frame bound minimum (union of its leaves)
    mx: np.ndarray          # (B, 3) raw-frame bound maximum
    refs: dict              # (block, level) -> [SliceRef], in tree order

    @property
    def n(self) -> int:
        return len(self.counts)


def build_blocks(index: LodIndex, target: int = BLOCK_TARGET) -> Blocks:
    n = len(index.leaves)
    size = max(1, math.ceil(n / max(1, target)))
    nb = math.ceil(n / size)
    levels = index.lod_levels
    cnt = np.zeros((nb, levels), np.int64)
    has = np.zeros((nb, levels), bool)
    mn = np.full((nb, 3), np.inf)
    mx = np.full((nb, 3), -np.inf)
    refs: dict = {}
    for i, leaf in enumerate(index.leaves):
        b = i // size
        mn[b] = np.minimum(mn[b], leaf.bound_min)
        mx[b] = np.maximum(mx[b], leaf.bound_max)
        for lod, ref in leaf.refs.items():
            cnt[b, lod] += ref.count
            has[b, lod] = True
            refs.setdefault((b, lod), []).append(ref)
    return Blocks(size, np.where(has, cnt, -1), mn, mx, refs)

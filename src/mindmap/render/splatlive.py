"""Live-slot masks of the splat atlas (split out of splatatlas_gpu.py by the
module-size rule): one bit per atlas slot, set for the slots that take part in
the next global sort. Every model group (one asset transform) has its own mask,
because the sort's prep pass runs once per group with that group's matrices.
"""

from __future__ import annotations

import numpy as np


def live_words(ranges, capacity: int) -> np.ndarray:
    """u32 words, bit i set when slot i lies in one of (start, length) ranges:
    the live mask the global sort reads (GpuSplatSorter.sort_into(live=...)).
    Built word-wise (range boundaries + two slice fills), never a bool array
    per slot: a 16 M-slot rebuild must not allocate 16 MB per paint."""
    cap = max(0, int(capacity))
    nw = -(-cap // 32)
    out = np.zeros(nw, "<u4")
    if not nw:
        return out
    for start, length in ranges:
        s, e = max(0, int(start)), min(cap, int(start) + int(length))
        if s >= e:
            continue
        ws, we = s // 32, -(-e // 32)
        if we - ws == 1:                                   # one word, partial bits
            out[ws] |= np.uint32((((1 << (e - s)) - 1) << (s - ws * 32)) & 0xFFFFFFFF)
            continue
        lo = s - ws * 32
        if lo:                                             # left boundary word
            out[ws] |= np.uint32((0xFFFFFFFF << lo) & 0xFFFFFFFF)
            ws += 1
        hi = e - (we - 1) * 32                             # bits in the right word
        top = we if hi == 32 else we - 1                   # right word: full or partial
        if top > ws:                                       # full interior words
            out[ws:top] = np.uint32(0xFFFFFFFF)
        if hi < 32:
            out[we - 1] |= np.uint32((1 << hi) - 1)
    return out


def live_patches(ranges, prev, capacity: int):
    """[(first word, words)] turning the live mask of ``prev`` into that of
    ``ranges`` (both sets of (start, length)): only words under a range that came
    or went. Rebuilding and comparing the whole mask cost 3.5 ms per paint on a
    24 M-slot atlas, for a change that touches a few blocks."""
    if prev is None:
        return [(0, live_words(ranges, capacity))]
    out, spans = [], []
    for s, n in sorted(set(ranges) ^ set(prev)):
        a, b = int(s) // 32, -(-(int(s) + int(n)) // 32)
        if spans and a <= spans[-1][1]:
            spans[-1][1] = max(b, spans[-1][1])
        else:
            spans.append([a, b])
    for a, b in spans:
        near = [(s - a * 32, n) for s, n in ranges if s < b * 32 and s + n > a * 32]
        out.append((a, live_words(near, (b - a) * 32)))
    return out


class LiveMask:
    """One GPU mask buffer that follows a set of ranges by patching words."""

    def __init__(self, ctx, capacity: int):
        self.capacity = int(capacity)
        self.buf = ctx.buffer(reserve=-(-self.capacity // 32) * 4)
        self._prev = None                    # last range set, for the patches

    def set(self, ranges) -> int:
        """Bytes written to make the mask show exactly ``ranges``."""
        sent = 0
        for first, words in live_patches(ranges, self._prev, self.capacity):
            self.buf.write(words.tobytes(), offset=first * 4)
            sent += words.nbytes
        self._prev = frozenset(ranges)
        return sent

    def release(self):
        self.buf.release()

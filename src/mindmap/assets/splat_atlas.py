"""Slot allocator for the splat atlas (plan phase 4, option A): pure Python, no GL.

The global sort draws every visible block from ONE set of textures, so each
drawn (block, level) record needs a contiguous range of splat slots in that
atlas. This allocator hands out and reclaims those ranges: first fit over a
sorted free list, adjacent free ranges merged, and least-recently-used eviction
of records that were not used in the current frame.
"""

from __future__ import annotations


class SlotAtlas:
    def __init__(self, capacity: int):
        self.capacity = int(capacity)
        self._free = [(0, self.capacity)]          # sorted (start, length)
        self._used = {}                            # key -> [start, length, last_frame]
        self._pinned = set()                       # keys never evicted by alloc
        # Bumped on every placement change (new range, eviction, free): the
        # atlas draw's sort cache is only valid for the layout it ran on —
        # a slot moving under a stale order buffer turns recycled texels into
        # garbage quads (measured 185 ms/frame of NaN fill).
        self.version = 0

    def __contains__(self, key) -> bool:
        return key in self._used

    def range_of(self, key):
        e = self._used.get(key)
        return None if e is None else (e[0], e[1])

    def pin(self, key) -> None:
        """Exempt a placed record from eviction (an explicit ``free`` still works)."""
        if key in self._used:
            self._pinned.add(key)

    def is_pinned(self, key) -> bool:
        return key in self._pinned

    def used(self) -> int:
        return sum(e[1] for e in self._used.values())

    def touch(self, key, frame: int) -> None:
        self._used[key][2] = frame

    def alloc(self, key, length: int, frame: int):
        """Range (start, length) for ``key``, evicting least-recently-used records
        not used in ``frame`` when needed. None when it cannot fit even so."""
        if key in self._used:
            self.touch(key, frame)
            return self.range_of(key)
        length = int(length)
        if length <= 0 or length > self.capacity:
            return None
        start = self._take(length)
        while start is None:
            victims = sorted((k for k, e in self._used.items() if e[2] < frame
                              and k not in self._pinned),
                             key=lambda k: self._used[k][2])
            if not victims:
                return None
            self.free(victims[0])
            start = self._take(length)
        self._used[key] = [start, length, frame]
        self.version += 1
        return start, length

    def make_room(self, length: int, frame: int) -> bool:
        """Free the cheapest window of ``length`` contiguous slots: the one that
        evicts the fewest splats, never a pinned record or one used in ``frame``.
        A whole capture is far longer than a bundle chunk, and evicting by age
        until a hole that size happens to open can empty the atlas."""
        used = sorted((e[0], e[0] + e[1], k in self._pinned or e[2] >= frame, k)
                      for k, e in self._used.items())
        best = None
        for start in [0] + [u[1] for u in used]:
            end = start + int(length)
            if end > self.capacity:
                break
            hit = [u for u in used if u[0] < end and u[1] > start]
            if any(u[2] for u in hit):
                continue
            cost = sum(u[1] - u[0] for u in hit)
            if best is None or cost < best[0]:
                best = (cost, hit)
        if best is None:
            return False
        for u in best[1]:
            self.free(u[3])
        return True

    def free(self, key) -> None:
        e = self._used.pop(key, None)
        if e is None:
            return
        self._pinned.discard(key)
        self.version += 1
        start, length = e[0], e[1]
        self._free.append((start, length))
        self._free.sort()
        merged = []
        for s, n in self._free:
            if merged and merged[-1][0] + merged[-1][1] == s:
                merged[-1] = (merged[-1][0], merged[-1][1] + n)
            else:
                merged.append((s, n))
        self._free = merged

    def _take(self, length: int):
        for i, (s, n) in enumerate(self._free):
            if n >= length:
                if n == length:
                    del self._free[i]
                else:
                    self._free[i] = (s + length, n - length)
                return s
        return None

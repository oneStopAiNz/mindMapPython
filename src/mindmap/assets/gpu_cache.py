"""VRAM budget + LRU eviction for asset GPU records (Phase 12).

GL-free accounting core: the viewport injects alloc/release callables, so
budget/eviction policy is unit-testable without a context.

Policy (PLAN §6.13): visible assets upload lazily and are pinned while seen;
when the cap is exceeded, evict least-recently-visible assets that have been
invisible for >= cooldown frames. Evicted records drop their GPU objects but
keep CPU arrays, so re-entry is a re-upload, never a re-parse.
"""

from __future__ import annotations


class GpuCache:
    def __init__(self, cap_bytes: int, alloc, release, cooldown_frames: int = 90):
        self.cap_bytes = int(cap_bytes)
        self._alloc = alloc
        self._release = release
        self.cooldown = cooldown_frames
        self.entries = {}          # key -> {bytes, last_seen, resident, rec}
        self.uploads = 0
        self.evictions = 0

    def touch(self, key: str, payload: dict, frame: int, allow=None):
        """Return the GPU record for `key`, uploading it if not resident.

        allow: optional callable; when it returns False the upload is SKIPPED
        (the entry stays queued for a later frame) and None is returned — the
        paint-time frame budget for big GLB/texture uploads."""
        e = self.entries.get(key)
        if e is None:
            e = self.entries[key] = {"bytes": 0, "last_seen": frame,
                                     "resident": False, "rec": None}
        e["last_seen"] = frame
        if not e["resident"]:
            if allow is not None and not allow():
                return None
            rec, size = self._alloc(key, payload)
            e["rec"], e["bytes"], e["resident"] = rec, size, True
            self.uploads += 1
            self._enforce_cap(frame)
        return e["rec"]

    def _enforce_cap(self, frame: int) -> None:
        total = sum(e["bytes"] for e in self.entries.values() if e["resident"])
        if total <= self.cap_bytes:
            return
        evictable = sorted((e for e in self.entries.values()
                            if e["resident"] and frame - e["last_seen"] >= self.cooldown),
                           key=lambda e: e["last_seen"])
        for e in evictable:
            if total <= self.cap_bytes:
                break
            self._release(e["rec"])
            total -= e["bytes"]
            e["resident"] = False
            e["rec"] = None
            self.evictions += 1

    def drop(self, key: str) -> bool:
        """Release one record the caller no longer references (a bundle block
        whose partial upload can never progress any more — see the refine
        pass's GPU prune). The entry stays (LRU bookkeeping intact); a later
        touch() re-allocates and re-uploads from the CPU payload."""
        e = self.entries.get(key)
        if e is None or not e["resident"]:
            return False
        self._release(e["rec"])
        e["rec"] = None
        e["bytes"] = 0
        e["resident"] = False
        return True

    def resident_bytes(self) -> int:
        return sum(e["bytes"] for e in self.entries.values() if e["resident"])

    def stats(self) -> dict:
        return {"resident_bytes": self.resident_bytes(), "cap_bytes": self.cap_bytes,
                "keys": len(self.entries),
                "resident": sum(1 for e in self.entries.values() if e["resident"]),
                "uploads": self.uploads, "evictions": self.evictions}

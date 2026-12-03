"""Tween scheduler — Exponential.InOut easing (the only easing the web app uses).

Spec: docs/parity-spec.md §2 (Programmatic camera moves). Durations are ms.
"""

from __future__ import annotations

from typing import Callable


def exponential_in_out(t: float) -> float:
    """tween.js-style Exponential.InOut. exponential(0)=~0 at t=0, exactly 0/1 at ends."""
    if t <= 0.0:
        return 0.0
    if t >= 1.0:
        return 1.0
    if t < 0.5:
        return 0.5 * (2.0 ** (20.0 * t - 10.0))
    return 1.0 - 0.5 * (2.0 ** (-20.0 * t + 10.0))


class Tween:
    """Scalar-interpolated tween over start/end sequences (tuples/lists).

    on_update(current_sequence) fires every tick, including at t=1 exactly.
    `key`: tweens added with the same key replace still-running ones
    (camera: only one fly at a time). Bound methods can't be identity-compared,
    hence an explicit key.
    """

    __slots__ = ("duration_ms", "start", "end", "on_update", "on_done", "key", "_elapsed")

    def __init__(self, start, end, duration_ms: float,
                 on_update: Callable, on_done: Callable | None = None, key: str | None = None):
        self.start = tuple(start)
        self.end = tuple(end)
        self.duration_ms = float(duration_ms)
        self.on_update = on_update
        self.on_done = on_done
        self.key = key
        self._elapsed = 0.0

    def tick(self, dt_ms: float) -> bool:
        """Advance; return True when finished."""
        self._elapsed = min(self._elapsed + dt_ms, self.duration_ms)
        t = exponential_in_out(self._elapsed / self.duration_ms) if self.duration_ms > 0 else 1.0
        cur = tuple(a + (b - a) * t for a, b in zip(self.start, self.end))
        self.on_update(cur)
        if self._elapsed >= self.duration_ms:
            if self.on_done:
                self.on_done()
            return True
        return False


class TweenSystem:
    def __init__(self):
        self.active: list[Tween] = []

    def add(self, tween: Tween) -> Tween:
        if tween.key is not None:
            self.active = [t for t in self.active if t.key != tween.key]
        self.active.append(tween)
        return tween

    def tick(self, dt_ms: float) -> None:
        done = []
        for t in self.active:
            if t.tick(dt_ms):
                done.append(t)
        for t in done:
            self.active.remove(t)

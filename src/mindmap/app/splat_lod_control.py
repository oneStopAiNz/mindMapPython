"""Adaptive drawn-splat limit for LOD bundle scenes (no GL, no Qt).

There is no fixed budget. Three things decide how much detail is drawn:

* SCREEN SIZE sets the goal: the ramp never asks for levels finer than about one
  pixel per splat (``fit_ramp_budget(min_q=0)``), which is full detail.
* VIDEO MEMORY is the hard ceiling: a share of the atlas, itself sized from the
  memory the driver reports free.
* FRAME TIME limits detail only while the camera MOVES, and only once frames
  have measurably been slow. The limit is solved from the measured cost per
  splat in one step instead of being hunted for.

The limit never reaches the foreground: the refine pass raises it to
``sog_lod_rings.motion_floor`` (near blocks whole, the rest one level coarser),
or every stop and go would reload the chunks the viewer is looking at.

A resting camera goes back to the ceiling, so stills are always full detail.
"""

from __future__ import annotations

from collections import deque
from statistics import median

#: share of the atlas the drawn set may use; the rest holds the pinned coarse
#: level, records streaming in and cross-fade partners
CEILING_SHARE = 0.6
#: the dense attribute texture holds this many survivors at most
CEILING_MAX = 12_000_000
#: detail is never cut below this many splats for the sake of frame time
FLOOR = 2_000_000
#: part of the target frame assumed not to depend on the splat count
BASE_SHARE = 0.4
SLOW, FAST = 1.25, 0.70         # x target: outside this band the limit moves
SAMPLES = 4                     # moving frames needed for a verdict
STEP_WAIT = 0.4                 # seconds between steps (levels take time to change)
REST_AFTER = 0.3                # seconds without motion = resting
STALE_FRAME = 0.5               # a longer gap is an idle pause, not a frame
MIN_CHANGE = 0.10               # smaller corrections are noise
FUTILE_GAIN = 0.10              # a cut must buy this share of frame time to go on


def ceiling(capacity: int, configured: int, reserved: int = 0) -> int:
    """Splats that may be drawn at rest: memory, capped by an optional number.
    ``reserved``: slots held by whole captures standing in the same scene."""
    return max(1, min(int(CEILING_SHARE * (capacity - reserved)),
                      CEILING_MAX - reserved, int(configured)))


class LodController:
    def __init__(self, target_ms: float = 16.7):
        self.reset(target_ms)

    def reset(self, target_ms: float) -> None:
        self.target_ms = float(target_ms)
        self.limit = None
        self.ceil = 1                            # last memory ceiling (tick)
        self.frames = deque(maxlen=7)
        self.last = self.last_move = None
        self.last_step = -1e9
        self.cut = None                          # (ms, drawn) before the last cut
        self.learned = None                      # last limit that motion settled on

    def frame_ms(self):
        return median(self.frames) if self.frames else None

    def in_motion(self, now: float) -> bool:
        return self.last_move is not None and now - self.last_move <= REST_AFTER

    def tick(self, now: float, moving: bool, drawn: int, ceil: int) -> int:
        """Once per paint: the splat limit for this frame."""
        dt = None if self.last is None else now - self.last
        self.last = now
        self.ceil = ceil
        if self.limit is None:
            self.limit = ceil
        # Input arrives unevenly (a slow frame may see no mouse event at all), so
        # "in motion" means moved within REST_AFTER, not moved since last paint.
        in_motion = self.in_motion(now)
        if in_motion and dt is not None and dt < STALE_FRAME:
            self.frames.append(dt * 1000.0)
        if moving:
            if not in_motion and self.learned is not None:
                # setting off again: load nothing extra, but keep what is drawn
                # until frames prove slow (a nudge must not coarsen the view)
                self.limit = min(self.limit, max(self.learned, int(drawn), FLOOR))
            self.last_move = now
        if moving or in_motion:
            self._step(now, max(1, int(drawn)), ceil)
        else:
            self.limit = ceil
            self.frames.clear()
            self.cut = None
        self.limit = min(self.limit, ceil)
        return self.limit

    def _step(self, now, drawn, ceil) -> None:
        if len(self.frames) < SAMPLES or now - self.last_step < STEP_WAIT:
            return
        ms, target = self.frame_ms(), self.target_ms
        base = BASE_SHARE * target
        fit = drawn * (target - base) / max(ms - base, 0.1)
        if ms > SLOW * target:
            if self.cut is not None:
                old_ms, old_drawn = self.cut
                if drawn < 0.75 * old_drawn and ms > (1.0 - FUTILE_GAIN) * old_ms:
                    return                       # splats are not what costs the time
            new = max(fit, self.limit / 4.0)
        elif ms < FAST * target and drawn > 0.8 * self.limit:
            new = min(fit, self.limit * 1.5)     # the limit binds and there is room
        else:
            return
        new = int(min(max(new, min(FLOOR, ceil)), ceil))
        if abs(new - self.limit) < MIN_CHANGE * self.limit:
            return
        if (ms > target) != (new < self.limit):  # never move against the evidence
            return
        self.cut = (ms, drawn) if new < self.limit else None
        self.limit = self.learned = new
        self.last_step = now
        self.frames.clear()

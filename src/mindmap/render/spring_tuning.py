"""Spring-tuning knobs for the Re-Arrange Map layout (render/relayout.py).

Split out of relayout.py to keep that module inside the 500-line budget.
The five values here — the four networkx spring_layout knobs plus the
de-overlap clearance — are what Edit ▸ Re-Arrange Map Tuning…
(app/relayout_tuning.py) edits at runtime. Pure and Qt-free; the defaults
reproduce the pre-dialog layout byte-for-byte.
"""

DEFAULT_GAP = 46.0     # extra world units kept between footprints

# Defaults are the code-tuned values; spring_settings() clamps UI input.
DEFAULT_SPRING = {"seed": 1, "iters": 60, "edge_pad": 1.5,
                  "compass_pad": 220.0, "gap": DEFAULT_GAP}
SPRING_BOUNDS = {"seed": (1, 999999, int), "iters": (1, 500, int),
                 "edge_pad": (0.25, 6.0, float),
                 "compass_pad": (0.0, 3000.0, float),
                 "gap": (0.0, 400.0, float)}


def spring_settings(spring=None):
    """Complete, clamped copy of the tuning dict — hostile / unknown /
    missing keys fall back to DEFAULT_SPRING so callers may pass anything."""
    src = spring or {}
    sp = {}
    for key, (lo, hi, cast) in SPRING_BOUNDS.items():
        try:
            val = cast(src.get(key, DEFAULT_SPRING[key]))
        except (TypeError, ValueError):
            val = cast(DEFAULT_SPRING[key])
        sp[key] = min(max(val, lo), hi)
    return sp

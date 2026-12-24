"""Atlas mode resolution + cross-fade table (split out of viewport_splat_atlas.py
by the module-size rule). Pure helpers, no GL / no Viewport: the mode precedence
the draw path runs on, and the per-slot fade-weight table the slim draw reads.
Re-exported from viewport_splat_atlas for the existing import sites/tests.
"""

from __future__ import annotations


def resolve_mode(env_value: str | None, cfg_value: str | None,
                 bundles_on: bool) -> str:
    """One source of truth for what atlas mode is ACTIVE.

    "auto" resolves to "draw" when bundles are on (P1.5 re-arm 2026-12-18):
    the dense survivor chain (splatsort_dense.py) + baked attribute draw beat
    the per-record path on every converged bench phase (static 30 vs 41.9 ms,
    orbit 118.7 vs 186.8, walk probes hole-free), with zero record
    duplication. "off" restores the classic path; "check" mirrors + verifies."""
    m = (env_value or "").strip().lower()
    if m in ("draw", "check", "off"):
        return m
    if m == "1":
        return "check"
    c = (cfg_value or "auto").strip().lower()
    if c in ("draw", "check", "off"):
        return c
    return "draw" if bundles_on else "off"


def atlas_key(node):
    """Atlas record key of a draw node. Bundle chunks are shared by payload; a
    single-file capture is keyed per node (see viewport_splat_solo.py)."""
    if node.get("_bundle"):
        return node["sha"]
    return (node["sha"], node.get("uid") or id(node))


def fade_table(members, atlas) -> list:
    """(start, end, weight) rows for the members actually cross-fading —
    weight < 1 — sorted by start (the shader binary-searches the table).
    Records without an atlas range (not placed yet) or fully weighted ones
    are absent, which the shader reads as weight 1."""
    rows = {}                                        # slot start -> (end, weight)
    for node in members:
        w = float(node.get("_fade", 1.0))
        if w >= 0.999:
            continue
        rng = atlas.atlas.range_of(node["sha"])       # only chunks fade
        if rng is None:
            continue
        start, length = rng
        cur = rows.get(start)
        if cur is None or w < cur[1]:                # same slot twice: dimmer wins
            rows[start] = (start + length, w)
    return sorted((s, e, w) for s, (e, w) in rows.items())
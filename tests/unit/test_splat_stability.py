"""LOD stability while moving (user report 2026-12-24: flicker + foreground stuck
coarse). The DRAWN mix follows the stable fit (frozen during small motion -> no
mid-drag flicker); _prefetch_foreground loads the top-priority foreground during
motion so it switches in once settled. Reuses the headless Stage B harness.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np

from tests.unit.test_splat_refine import (vp, bundle, _open, _drive,  # noqa: F401
                                          _ready_state)


def test_moving_prefetches_top_priority_foreground(vp, bundle):
    st, _node = _open(vp, bundle)
    vp._atlas_active = "off"
    st.prio = np.array([10.0, 1.0])           # block 0 = view centre
    vis = np.array([True, True])
    for b in range(st.blocks.n):
        _ready_state(vp, st.chunks[(b, st.level)]["sha"], True)
    vp._prefetch_foreground(st, vis, frame=1)
    assert (0, 0) in st.futures               # finest of the centre block requested
    assert list(st.drawn) == [st.level] * st.blocks.n   # drawn untouched (stable)


def test_settled_drawn_switches_to_loaded_fine(vp, bundle):
    st, _node = _open(vp, bundle)
    vp._atlas_active = "off"
    n = st.blocks.n
    for b in range(n):
        vp._bundle_request(st, b, 0)
    assert _drive(vp, lambda: all(vp._bundle_record(st, b, 0) for b in range(n)))
    for b in range(n):
        _ready_state(vp, st.chunks[(b, st.level)]["sha"], True)
        _ready_state(vp, st.chunks[(b, 0)]["sha"], True)
    vp._refine_stage_b(st, np.zeros(n, np.int64), np.zeros(n), 2)
    assert list(st.drawn) == [0] * n          # settled: fine switches in
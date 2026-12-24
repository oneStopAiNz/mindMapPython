"""Superseded-decode cancellation (viewport_splat_refine._cancel_superseded).

Split from test_splat_refine.py (500-line rule). The flight-capture diagnosis
(2026-12-24): queued decodes the current mix no longer wanted kept occupying
the in-flight window and the worker pool, starving the records actually
requested — stuck:151 during a walk-through of the heavy bundle, blocks
visibly staying coarse for seconds ("dropping chunks") and then popping in a
cascade. A refit must free those slots for the current mix while keeping the
drawn safety net. Fixtures are reused from the sibling module (pytest prepend
mode puts tests/unit on sys.path).
"""

import os
from concurrent.futures import Future

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np  # noqa: E402

from mindmap.render.matrix import look_at, perspective  # noqa: E402
from test_splat_refine import _open, bundle, vp  # noqa: E402,F401


def test_superseded_decode_requests_are_cancelled(vp, bundle):
    st, _node = _open(vp, bundle)
    n = st.blocks.n
    vp._bundle_request(st, 0, 0)                    # wanted now, superseded next
    vp._bundle_request(st, 1, 0)                    # stays wanted
    assert (0, 0) in st.futures and (1, 0) in st.futures
    levels = np.array([-1, 0], np.int64)[:n]        # block 0 fell out of the mix
    vp._refine_stage_b(st, levels, np.full(n, 5.0), 1)
    assert (0, 0) not in st.futures                 # neither wanted nor drawn -> gone
    assert (1, 0) in st.futures or (1, 0) in st.chunks


def test_cancelled_keeps_drawn_records(vp, bundle):
    """Cancellation keeps a block's currently drawn record — dropping it would
    strand the on-screen chunk with nothing to fall back to but Stage A."""
    st, _node = _open(vp, bundle)
    n = st.blocks.n
    vp._bundle_request(st, 0, 0)
    st.drawn[0] = 0                                  # pretend L0 is the drawn record
    vp._refine_stage_b(st, np.full(n, -1, np.int64), np.full(n, 5.0), 1)
    assert (0, 0) in st.futures                      # drawn key: kept
    st.drawn[0] = st.level                           # now it is nobody's record
    vp._refine_stage_b(st, np.full(n, -1, np.int64), np.full(n, 5.0), 2)
    assert (0, 0) not in st.futures
    assert all(k in st.coarse for k in st.futures)   # only coarse (never queued) left


def test_blend_partner_keys_survive_cancellation(vp, bundle):
    """The coarser cross-fade partner is part of the mix: cancelling it would
    harden the boundary mid-switch and re-decode it next paint."""
    st, _node = _open(vp, bundle)
    coarse = st.level
    f = Future()
    f.set_running_or_notify_cancel()
    st.futures[(1, 0)] = f                           # pretend a partner decode queued
    levels = np.array([0, 0], np.int64)
    hi = np.array([coarse, 0], np.int64)             # block 1's blend partner is L0
    s = np.array([0.0, 0.5])
    vp._refine_stage_b(st, levels, np.array([1.0, 2.0]), 1, hi, s)
    assert (1, 0) in st.futures                      # wanted as blend partner -> kept


def test_bundle_refine_records_pin_slack_and_stats(vp, bundle):
    """The refine pass carries slack state: st.pin_slack exists after a fit,
    asset_stats surfaces lod_pin_slack, and the OSD snapshot mirrors it (the
    field rides into every capture)."""
    from mindmap.app.lod_osd_text import snap_from_viewport
    st, _node = _open(vp, bundle)
    proj = perspective(60.0, 4 / 3, 0.1, 500.0)
    view = look_at(np.array([0.0, 0.0, 6.0]), np.array([0.0, 0.0, 0.0]))
    vp._bundle_refine(proj @ view, view, np.array([0.0, 0.0, 6.0]), 600)
    assert getattr(st, "pin_slack", None) is not None
    assert vp.asset_stats["lod_pin_slack"] >= 0.0
    snap = snap_from_viewport(vp)
    assert snap["bundles"][0]["slack"] == float(st.pin_slack)

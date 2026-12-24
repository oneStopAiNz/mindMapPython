"""Detail comes back in full after a camera move (no GL needed)."""

import numpy as np

from mindmap.app import viewport_splat_refine as refine
from mindmap.render.matrix import look_at, perspective
from tests.unit.test_splat_refine import _open, bundle, vp  # noqa: F401  (fixtures)


def test_a_raised_limit_forgets_the_slack_of_the_tighter_one(
        vp, bundle, monkeypatch):  # noqa: F811
    """Moving lowers the limit, which relaxes the near pin. That slack used to
    survive at rest, so the foreground stayed coarse for good (8.2 M splats
    before a nudge of the camera, 5.0 M after it)."""
    st, _node = _open(vp, bundle)
    limit, seen = [1_000_000], []
    real = refine.fit_ramp_budget

    def spy(*a, **k):
        seen.append((k["prev_slack"], k["prev_q"]))
        return real(*a, **k)

    monkeypatch.setattr(refine, "fit_ramp_budget", spy)
    monkeypatch.setattr(refine, "SPLAT_FIT_MIN_S", 0.0)
    monkeypatch.setattr(vp, "_splat_lod_limit", lambda *_a: limit[0],
                        raising=False)
    eye = np.array([0.0, 0.0, 6.0])
    view = look_at(eye, np.zeros(3))
    mvp = perspective(60.0, 1.0, 0.05, 100.0) @ view
    vp._bundle_refine(mvp, view, eye, 600)
    st.pin_slack, st.ramp_q = 2.0, 1.5
    limit[0] = 200_000
    vp._bundle_refine(mvp, view, eye, 600)
    assert seen[-1] == (2.0, 1.5), "a tighter limit keeps its hysteresis"
    st.pin_slack, st.ramp_q = 2.0, 1.5
    limit[0] = 1_000_000
    vp._bundle_refine(mvp, view, eye, 600)
    assert seen[-1] == (0.0, None), "a raised limit must search afresh"

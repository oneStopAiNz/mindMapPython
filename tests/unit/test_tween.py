import math

import pytest

from mindmap.render.tween import Tween, TweenSystem, exponential_in_out


def test_easing_endpoints():
    assert exponential_in_out(0.0) == 0.0
    assert exponential_in_out(1.0) == 1.0
    assert abs(exponential_in_out(0.5) - 0.5) < 1e-12


def test_easing_monotonic_and_symmetric():
    ts = [i / 100 for i in range(101)]
    vals = [exponential_in_out(t) for t in ts]
    assert all(b >= a for a, b in zip(vals, vals[1:]))
    for t in ts:
        assert abs(exponential_in_out(t) + exponential_in_out(1 - t) - 1.0) < 1e-9


def test_easing_is_exponential_shape():
    # Exponential.InOut: steep in the middle, flat at the ends
    assert exponential_in_out(0.25) < 0.25 * 0.5
    assert exponential_in_out(0.75) > 1 - 0.25 * 0.5


def test_tween_reaches_exact_end_and_fires_done():
    out = []
    done = []
    tw = Tween((0.0, 0.0), (1.0, 2.0), 100, lambda v: out.append(v), lambda: done.append(1))
    sys_ = TweenSystem()
    sys_.add(tw)
    for _ in range(30):
        sys_.tick(10)
    assert out[-1] == (1.0, 2.0)
    assert done == [1]
    assert not sys_.active


def test_tween_system_replaces_by_key():
    seen = []
    f = seen.append
    sys_ = TweenSystem()
    sys_.add(Tween((0,), (1,), 100, f, key="k"))
    sys_.add(Tween((0,), (5,), 100, f, key="k"))
    assert len(sys_.active) == 1
    for _ in range(15):
        sys_.tick(10)
    assert seen and abs(seen[-1][0] - 5) < 1e-9


def test_keyless_tweens_coexist():
    sys_ = TweenSystem()
    a, b = [], []
    sys_.add(Tween((0,), (1,), 100, a.append))
    sys_.add(Tween((0,), (2,), 100, b.append))
    assert len(sys_.active) == 2

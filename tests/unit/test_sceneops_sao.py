"""Pure-logic tests for sceneops (poses/tour/marker) + SAO pass configuration."""

import numpy as np

from mindmap.render.sao import FRAG_SAO, blur_offsets, blur_weights
from mindmap.render.sceneops import (PoseHistory, ground_plane_hit,
                                     place_at_marker, resolve_place, tour_step)


# ------------------------------------------------------------------ PoseHistory
def test_pose_guards_empty():
    ph = PoseHistory()
    assert ph.prev() is None and ph.next() is None      # D4 guard vs web crash


def test_pose_push_and_wrap():
    ph = PoseHistory()
    ph.push((1, 2, 3))
    ph.push((4, 5, 6))
    assert ph.index == 3                                 # web: +=1 per push from 1
    assert ph.prev() == (4, 5, 6)                        # D4-clamped: first '[' = newest
    assert ph.prev() == (1, 2, 3)
    assert ph.next() == (4, 5, 6)


def test_pose_prev_wraps_negative():
    ph = PoseHistory()
    ph.push((0, 0, 0))
    ph.push((9, 9, 9))
    ph.prev(); ph.prev(); ph.prev()                      # walk past beginning
    assert ph.prev() == (0, 0, 0)                        # wrapped then clamped


# ------------------------------------------------------------------ tour quirk
def test_tour_down_from_zero_wraps_to_last():
    fly, new, last = tour_step(0, None, "down", 2)
    assert (fly, new, last) == (1, 1, "down")


def test_tour_double_advance_up_after_down():
    # web §7.2: PageDown then PageUp => index advances once for the switch,
    # flies, then advances AGAIN (unwrapped)
    fly, new, last = tour_step(1, "down", "up", 2)
    assert fly == 0          # +1 -> 2 >= n -> wrap 0, fly 0
    assert new == 1          # then +1 again (the quirk)
    assert last == "up"


def test_tour_down_after_up_extra_decrement():
    # idx 1, last 'up' -> extra decrement (quirk) -> 0 -> normal decrement -> -1 -> wrap 2
    fly, new, last = tour_step(1, "up", "down", 3)
    assert (fly, new, last) == (2, 2, "down")


def test_tour_no_links():
    assert tour_step(0, None, "down", 0) == (None, 0, None)


# ------------------------------------------------------------------ marker
def test_ground_hit_basic():
    o = np.array([0.0, 200.0, -400.0])
    target = np.array([12.0, 0.5, -300.0])
    d = target - o
    d = d / np.linalg.norm(d)
    hit = ground_plane_hit(o, d, 0.5)
    assert hit is not None
    assert abs(hit[0] - 12.0) < 2.0 and abs(hit[2] + 300.0) < 2.0


def test_ground_hit_rejects_upward():
    assert ground_plane_hit((0, 200, -400), (0, 1, 0)) is None


def test_resolve_place_zero_swap_quirk():
    # spec §7.5: x==0 or z==0 swap to marker, non-zero untouched
    assert resolve_place([0, 70, 0], (300, -200)) == [300, 70, -200]
    assert resolve_place([5, 70, 9], (300, -200)) == [5, 70, 9]
    assert resolve_place([0, 70, 9], (300, -200)) == [300, 70, 9]


def test_place_at_marker_follows_floated_helper():
    # splat pivot floated the helper mid-air: y rides along; on the ground the
    # default height stays (the §7.5 x/z swap quirk untouched either way)
    assert place_at_marker([0, 70, 0], (300, -200), 143.5, True) == [300, 143.5, -200]
    assert place_at_marker([0, 70, 0], (300, -200), 0.5, False) == [300, 70, -200]
    assert place_at_marker([5, 70, 9], (300, -200), 4.0, True) == [5, 4.0, 9]


# ------------------------------------------------------------------ SAO pass config
def test_blur_kernel_matches_three_gaussian():
    import math
    w = blur_weights(8, 4.0)
    assert len(w) == 9
    for i in range(1, 9):
        assert w[i] < w[i - 1]
    expect = math.exp(-1 / 32) / (math.sqrt(2 * math.pi) * 4)
    assert abs(w[1] - expect) < 1e-12


def test_blur_offsets_directional():
    ov = blur_offsets(8, (0.0, 1.0))
    assert ov[0] == (0.0, 0.0) and ov[3] == (0.0, 3.0)


def test_sao_constants_match_web_defines():
    assert "NUM_SAMPLES = 7" in FRAG_SAO
    assert "NUM_RINGS = 4" in FRAG_SAO
    assert "43758.5453" in FRAG_SAO            # three's common rand() hash

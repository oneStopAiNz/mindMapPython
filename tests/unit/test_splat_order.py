"""Painter's order for splat blocks (assets/splat_order.py): pure numpy."""

import numpy as np

from mindmap.assets.splat_order import separating_order


def _box(x0, x1, z0=-1.0, z1=1.0):
    return [x0, -1.0, z0], [x1, 1.0, z1]


def test_two_boxes_along_x_draw_the_far_one_first():
    lo, hi = zip(_box(0, 1), _box(2, 3))
    order, amb = separating_order(np.array(lo), np.array(hi), [10.0, 0.0, 0.0])
    assert list(order) == [0, 1] and amb == 0
    order, _ = separating_order(np.array(lo), np.array(hi), [-10.0, 0.0, 0.0])
    assert list(order) == [1, 0]


def test_a_big_box_whose_near_face_is_in_front_draws_last_despite_its_centre():
    # A is wide (its centre is 10.5 from the eye, B's is 16.5), but its near face
    # at x=1 is in front of B, which starts at x=2: A must be drawn after B
    lo = np.array([[-20.0, -1, -1], [2.0, -1, -1]])
    hi = np.array([[1.0, 1, 1], [3.0, 1, 1]])
    eye = np.array([-30.0, 0.0, 0.0])
    # here A is the NEARER box, so it must come last
    order, amb = separating_order(lo, hi, eye)
    assert list(order) == [1, 0] and amb == 0
    # and from the other side, B is nearer and must come last
    order, amb = separating_order(lo, hi, np.array([10.0, 0.0, 0.0]))
    assert list(order) == [0, 1] and amb == 0


def test_any_separated_pair_is_ordered_away_from_the_eye():
    rng = np.random.default_rng(3)
    xs = np.arange(0, 40, 2.0)
    lo = np.array([[x, 0.0, z] for x in xs for z in (0.0, 4.0)])
    rng.shuffle(lo)
    hi = lo + np.array([1.5, 2.0, 1.5])
    for eye in ([-20.0, 1.0, 2.0], [50.0, 1.0, -9.0], [11.2, 1.0, 1.0]):
        order, amb = separating_order(lo, hi, eye)
        pos = np.empty(len(order), int)
        pos[order] = np.arange(len(order))
        eye = np.asarray(eye, float)
        for i in range(len(lo)):
            for j in range(len(lo)):
                if i == j:
                    continue
                seps = [k for k in range(3)
                        if hi[i, k] <= lo[j, k] or hi[j, k] <= lo[i, k]]
                if len(seps) != 1:                     # diagonal pairs may be ambiguous
                    continue
                k = seps[0]
                if hi[i, k] <= lo[j, k]:               # i is below j on axis k
                    lower, upper = i, j
                else:
                    lower, upper = j, i
                if eye[k] >= lo[upper, k]:             # eye on the upper box's side: upper nearer
                    assert pos[lower] < pos[upper]
                elif eye[k] <= hi[lower, k]:           # eye on the lower box's side: lower nearer
                    assert pos[upper] < pos[lower]


def test_overlapping_boxes_are_counted_as_ambiguous():
    lo = np.array([[0.0, 0, 0], [0.5, 0, 0]])
    hi = np.array([[2.0, 2, 2], [2.5, 2, 2]])
    order, amb = separating_order(lo, hi, [0.0, 0.0, -10.0])
    assert amb == 1
    assert sorted(order) == [0, 1]


def test_empty_input_gives_an_empty_order():
    order, amb = separating_order(np.zeros((0, 3)), np.zeros((0, 3)), [0, 0, 0])
    assert len(order) == 0 and amb == 0

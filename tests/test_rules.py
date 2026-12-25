import numpy as np
import pytest

from polymer import copy, each, every, full, pick, ring, slide
from polymer.rules import Axis, Listed, combine


def as_lists(rule, senders, listeners):
    """The rule's wires as (sender, listener, number)."""
    wires = rule.wires(senders, listeners)
    return list(zip(wires.sender.tolist(), wires.listener.tolist(), wires.number.tolist()))


def test_full_gives_every_wire_its_own_number():
    assert as_lists(full, 2, 2) == [(0, 0, 0), (1, 0, 1), (0, 1, 2), (1, 1, 3)]


def test_every_shares_one_number():
    assert as_lists(every, 2, 2) == [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0)]


def test_each_and_copy_join_one_to_one():
    assert as_lists(each, 3, 3) == [(0, 0, 0), (1, 1, 1), (2, 2, 2)]
    assert as_lists(copy, 3, 3) == [(0, 0, 0), (1, 1, 0), (2, 2, 0)]


def test_slide_repeats_its_numbers():
    assert as_lists(slide(2), 3, 2) == [(0, 0, 0), (1, 0, 1), (1, 1, 0), (2, 1, 1)]


def test_slide_leaves_out_wires_that_fall_off_the_edge():
    assert as_lists(slide(3, stride=2, pad=1), 3, 2) == [(0, 0, 1), (1, 0, 2), (1, 1, 0), (2, 1, 1)]


def test_pick_takes_every_second_sender():
    assert as_lists(pick(2, start=1), 6, 3) == [(1, 0, 0), (3, 1, 0), (5, 2, 0)]
    assert as_lists(pick(2, start=-1), 4, 2) == [(1, 1, 0)]


def test_ring_joins_the_two_ends():
    assert as_lists(ring(3), 4, 4)[:3] == [(3, 0, 0), (0, 0, 1), (1, 0, 2)]
    assert as_lists(ring(3), 4, 4)[-3:] == [(2, 3, 0), (3, 3, 1), (0, 3, 2)]


def test_a_ring_looks_the_same_from_everywhere():
    wires = ring(5).wires(9, 9)
    matrix = np.zeros((9, 9))
    matrix[wires.listener, wires.sender] = wires.number + 1
    assert np.array_equal(np.roll(matrix, (1, 1), axis=(0, 1)), matrix)


@pytest.mark.parametrize(
    "rule, senders, listeners",
    [
        (full, 4, 3),
        (every, 4, 3),
        (each, 4, 4),
        (copy, 4, 4),
        (slide(3), 7, 5),
        (slide(3, 2, 1), 8, 4),
        (ring(3), 8, 8),
        (ring(4), 4, 4),
        (pick(2), 8, 4),
        (pick(3, -1), 8, 4),
        (Listed(np.array([0, 2]), np.array([1, 1]), np.array([0, 1])), 3, 3),
    ],
    ids=str,
)
def test_counts_match_the_wires(rule, senders, listeners):
    rule.check(senders, listeners)
    wires = rule.wires(senders, listeners)
    assert rule.wire_count(senders, listeners) == len(wires.sender)
    assert rule.number_count(senders, listeners) == len(np.unique(wires.number))
    assert wires.sender.max() < senders and wires.listener.max() < listeners


@pytest.mark.parametrize(
    "rule, senders, listeners",
    [(copy, 3, 4), (each, 3, 4), (slide(3), 7, 7), (ring(3), 7, 6), (ring(9), 7, 7)],
    ids=str,
)
def test_sizes_that_do_not_fit_are_refused(rule, senders, listeners):
    with pytest.raises(ValueError, match=str(rule)):
        rule.check(senders, listeners)


def test_combine_two_axes_is_a_convolution():
    axes = [Axis(2, 3, full), Axis(5, 3, slide(3))]
    wires = combine(axes)
    weights = np.arange(2 * 3 * 3.0)
    matrix = np.zeros((9, 10))
    matrix[wires.listener, wires.sender] = weights[wires.number]

    image = np.random.default_rng(0).random((2, 5))
    kernels = weights.reshape(3, 2, 3)
    expected = [
        [sum(kernels[out, into] @ image[into, place : place + 3] for into in range(2)) for place in range(3)]
        for out in range(3)
    ]
    assert np.allclose(matrix @ image.ravel(), np.ravel(expected))


def test_rules_print_as_they_are_written_in_the_docs():
    rules = full, every, each, copy, slide(3), slide(11, 4, 2), ring(7), pick(2, 1)
    printed = ["full", "every", "each", "copy", "slide 3", "slide 11 by 4 pad 2", "ring 7", "pick every 2 from 1"]
    assert [str(rule) for rule in rules] == printed

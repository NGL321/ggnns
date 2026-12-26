"""The information exploration: its measures against a second implementation, and its table against the text."""

from collections import Counter
from itertools import product
from math import log2

import numpy as np
import pytest

from research.given import STRONG, all_polymers, named, weights
from research.information.check import kinds, matters, only_together, read_table
from research.information.measures import flip_long_ago, readouts, situations, strengths
from research.information.memory import memories
from research.information.past import most_important

SMALL = all_polymers(2)
SOME = SMALL[::23]


def say(polymer, history):
    """What the polymer says after a history of (A, B), with switches that are on or off."""
    matrix, switches = weights(polymer)
    values = np.zeros(len(switches))
    for signals in history:
        heard = np.array([*values, *signals, 1])
        shut = [any(heard[place] > 0 for place in np.flatnonzero(row == -STRONG)) for row in matrix]
        values = np.where(matrix == -STRONG, 0, matrix) @ heard
        values = np.where(switches & (np.array(shut) | (values < 0)), 0, values)
    return values[0]


def entropy(values):
    counts = Counter(values)
    total = sum(counts.values())
    return -sum(one / total * log2(one / total) for one in counts.values())


def test_readouts_match_a_plain_count():
    steps = 3
    histories = list(product(product((0, 1), repeat=2), repeat=steps))
    found = readouts(SOME, steps)
    for row, polymer in enumerate(SOME):
        said = [say(polymer, history) for history in histories]
        assert found.entropy[row] == pytest.approx(entropy(said))
        for signal in (0, 1):
            pasts = Counter(tuple(step[signal] for step in history) for history in histories)
            open_bits = [
                entropy(
                    [one for one, history in zip(said, histories) if tuple(step[signal] for step in history) == past]
                )
                for past in pasts
            ]
            assert found.alone[row, signal] == pytest.approx(entropy(said) - np.mean(open_bits))
            for back in range(steps):
                flipped = [_flip(history, steps - 1 - back, signal) for history in histories]
                changed = np.mean([say(polymer, other) != one for other, one in zip(flipped, said)])
                assert found.difference[row, signal, back] == pytest.approx(changed)


def _flip(history, step, signal):
    changed = [list(one) for one in history]
    changed[step][signal] = 1 - changed[step][signal]
    return changed


def test_situations_are_what_no_future_tells_apart():
    """For short histories and all futures of three steps, which is enough for two monomers."""
    settings = list(product((0, 1), repeat=2))
    futures = [future for length in range(4) for future in product(settings, repeat=length)]
    found = situations(SOME[::4], 3)
    for row, polymer in enumerate(SOME[::4]):
        for steps in range(3):
            pasts = product(settings, repeat=steps)
            answers = {tuple(say(polymer, past + future) for future in futures) for past in pasts}
            assert found.number[row, steps] == len(answers)


@pytest.mark.parametrize(
    ("name", "kind", "effect"),
    [
        ("relay(relay(A))", "window", 2),
        ("mixer(A, 1st of turner(on))", "window", 1),
        ("relay(switch(A, ↩relay))", "modes", -1),
        ("mixer(A, switch(↩mixer, B))", "since a reset", -2),
        ("keeper(A)", "tally", -2),
        ("switch(A, 1st of turner(A))", "tally", -2),
        ("mixer(A, keeper(↩mixer))", "recording", -2),
    ],
)
def test_kinds_of_memory(name, kind, effect):
    found, some = memories([named(name, SMALL)])
    assert (found[0], some.effect[0]) == (kind, effect)


def test_a_keeper_adds_half_a_bit_when_time_doubles():
    bits = situations([named("keeper(A)", SMALL)]).bits[0]
    assert bits[20] - bits[10] == pytest.approx(0.5, abs=0.02)


def test_what_matters_most():
    names = ("mixer(A, switch(↩mixer, B))", "keeper(A)", "keeper(switch(A, ↩keeper))")
    flips = flip_long_ago([named(name, SMALL) for name in names])
    assert most_important(flips).tolist() == ["the latest", "all alike", "the first"]


def test_half_of_each_wire_gets_through_a_plain_switch():
    carried, through = strengths([named("switch(A, B)", SMALL)])
    assert carried[0, 0] == pytest.approx([1, 1])
    assert through[0, 0] == pytest.approx([0.5, 0.5])


def test_a_control_below_zero_only_matters_as_a_weight():
    polymer = [named("relay(-switch(A, ↩relay))", SMALL)]
    assert memories(polymer)[0][0] == "window"
    assert memories(polymer, as_weight=True)[0][0] == "recording"


@pytest.fixture(scope="module")
def table():
    return read_table()


def test_the_counts_are_the_ones_in_the_text(table):
    assert len(table) == 9073
    found = kinds(table)
    assert [found[kind, "no"] for kind in ("window", "modes", "since a reset", "tally", "recording")] == [
        883,
        0,
        0,
        1871,
        925,
    ]
    assert [found[kind, "yes"] for kind in ("window", "modes", "since a reset", "tally", "recording")] == [
        1110,
        1746,
        488,
        1756,
        264,
    ]


def test_only_a_switch_lets_the_first_signal_matter_most(table):
    found = matters(table)
    assert (found["the first", "yes"], found["the first", "no"]) == (136, 0)


def test_one_polymer_needs_both_signals(table):
    assert only_together(table) == ["mixer(switch(A, B), switch(B, A))"]
    assert sum(row["signals that matter"] == "A B" for row in table) == 3771

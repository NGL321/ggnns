"""Meanings and redrawing: fractions, drawings against plain runs, rules, joining, and the text against the tables."""

from pathlib import Path

import numpy as np
import pytest

from research.categories import summary
from research.categories.check import loops_through_controls, only_shuts, swaps
from research.categories.exchange import exchanged, some_signals
from research.categories.formula import formulas
from research.categories.joining import added, in_a_row, with_a_loop
from research.categories.meaning import UNIT, any_numbers, meanings
from research.categories.net import net_of
from research.categories.page_text import PARTS, RULES, STARS
from research.categories.properties import PROPERTIES, _say, properties
from research.categories.rational import DELAY, ONE, add, fraction, loop, multiply, series
from research.categories.simplify import simplify
from research.categories.sketch import sketch_of
from research.categories.survives import FEEDING, JOINS, LOOPING
from research.categories.trial import Trial, _signals
from research.categories.tune import tune
from research.given import all_polymers, short_name

ALL = all_polymers()
SMALL = all_polymers(2)
BY_NAME = {short_name(polymer): polymer for polymer in ALL}
README = (Path(__file__).parents[1] / "research" / "categories" / "README.md").read_text(encoding="utf-8")
KEEPER, TURNER = ((0, 1), (1, -1)), ((0, 1), (1, 0, 1))


def test_loops_are_fractions():
    assert multiply(DELAY, loop(DELAY)) == KEEPER
    assert multiply(DELAY, loop(((0, 0, -1), (1,)))) == TURNER
    assert series(KEEPER, 5) == (0, 1, 1, 1, 1) and series(TURNER, 6) == (0, 1, 0, -1, 0, 1)
    assert add(DELAY, multiply(DELAY, KEEPER)) == KEEPER  # mixer(A, keeper(A)) = keeper(A)
    assert fraction((0, 1, 1), (1, 1)) == DELAY


def test_a_straight_polymer_is_one_fraction():
    net = net_of(BY_NAME["mixer(A, keeper(A))"])
    assert net.readout == (("A", KEEPER),) and not net.gates


def test_a_tune_becomes_a_fraction():
    assert series(tune([0, 1, 2, 3, 4, 5, 6, 7]), 10) == tuple(range(10))
    assert tune([0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 0, 1]) is None


@pytest.mark.parametrize("place", range(3, len(ALL), 700))
def test_the_simplest_drawing_says_the_same_as_the_polymer(place):
    drawing, _ = simplify(ALL[place])
    sketch = sketch_of(drawing)
    said = Trial(sketch).total("readout", sketch.readout)
    assert not said[:, 0].any()  # a readout answers one step after something came in
    assert (said[:, 1:] == _say([ALL[place]], _signals())[0][:, :-1]).all()


def test_every_rule_on_the_page_holds():
    for title, rule, before, after, _ in RULES:
        if isinstance(after, dict):
            continue
        one, used = simplify(BY_NAME[before])
        other, _ = simplify(BY_NAME[after])
        assert one == other, title
        assert rule is None or rule.replace("-", "_") in used, title
        assert len(set(meanings([BY_NAME[before], BY_NAME[after]], some_signals()))) == 1, title


def test_two_switches_in_a_row_become_one_with_two_controls():
    (_, gates), _ = simplify(BY_NAME["switch(switch(A, B), A)"])
    assert len(gates) == 1 and len(gates[0][1]) == 2


def test_no_drawing_has_two_meanings():
    counts = summary.counts(summary.read())
    assert counts["several meanings"] == 0
    drawings = {}
    for polymer, meaning in zip(SMALL, meanings(SMALL, some_signals())):
        assert drawings.setdefault(simplify(polymer)[0], meaning) == meaning


def test_formulas():
    (_, readout), (_, switch) = formulas(simplify(BY_NAME["switch(relay(A), relay(B))"])[0])
    assert readout == r"z^{2}\,\htmlClass{gate}{S_{1}}"
    assert r"\underbrace{A}" in switch and r"\underbrace{B}" in switch
    assert formulas(simplify(BY_NAME["mixer(A, -on)"])[0]) == [
        (r"\text{readout}", r"z\,A - \htmlClass{neg}{z\,\text{on}}")
    ]


def said_by(polymer, a, b=None):
    signals = np.zeros((1, len(a), 2), np.int32)
    signals[0, :, 0] = np.array(a) * UNIT
    signals[0, :, 1] = np.array(b if b is not None else np.zeros(len(a))) * UNIT
    return (_say([polymer], signals)[0, 0] / UNIT).tolist()


def test_joining():
    a, b = [1, 0, 2, 0, 0, 3], [0, 5, 0, 0, 1, 0]
    keeper, relay, mixer = BY_NAME["keeper(A)"], BY_NAME["relay(-A)"], BY_NAME["mixer(A, B)"]
    assert said_by(in_a_row(keeper, relay), a) == [0, -1, -1, -3, -3, -3]
    assert said_by(added(keeper, relay), a) == [0, 0, 1, 1, 3, 3]
    assert said_by(in_a_row(relay, mixer), a, b) == [0, 5 - 1, 0, -2, 1, 0]
    assert said_by(with_a_loop(mixer), a) == [1, 1, 3, 3, 3, 6]


def test_properties_of_what_is_well_known():
    holds = properties(
        [BY_NAME[name] for name in ("relay(A)", "keeper(A)", "turner(A)", "switch(A, B)", "mixer(A, on)")]
    )
    has = [{name for name in PROPERTIES if holds[name][place]} for place in range(5)]
    assert has[0] == set(PROPERTIES)
    assert has[1] == set(PROPERTIES) - {"forgets", "settles", "stays within bounds"}
    assert has[2] == {"adds up", "scales", "doesn't know the time"}
    assert has[3] == set(PROPERTIES) - {"adds up", "never turns around"}
    assert has[4] == set(PROPERTIES) - {"adds up", "scales", "doesn't know the time"}


def test_nothing_is_lost_without_a_loop():
    some = [BY_NAME[name] for name in PARTS if BY_NAME[name].kinds != ("turner",)][:9]
    own = properties(some)
    for make in (in_a_row, added):
        pairs = [(one, other) for one in range(len(some)) for other in range(len(some))]
        whole = properties([make(some[one], some[other]) for one, other in pairs])
        for name in PROPERTIES:
            assert all(
                whole[name][way] for way, (one, other) in enumerate(pairs) if own[name][one] and own[name][other]
            ), name


def test_the_simplest_loop_loses_three():
    mixer = BY_NAME["mixer(A, B)"]
    before, after = properties([mixer]), properties([with_a_loop(mixer)])
    lost = {name for name in PROPERTIES if before[name][0] and not after[name][0]}
    assert lost == {"forgets", "settles", "stays within bounds"}


def test_what_only_shuts():
    assert only_shuts(BY_NAME["switch(A, relay(B))"], "B") and not only_shuts(BY_NAME["mixer(A, relay(B))"], "B")


def test_the_page_only_shows_polymers_that_exist():
    assert all(name in BY_NAME for name in PARTS + STARS)


# The text against the tables


def in_text(value):
    return value in README


def test_the_text_has_the_right_counts():
    rows = summary.read()
    counts, uses = summary.counts(rows), summary.uses(rows)
    assert [row["polymer"] for row in rows] == list(BY_NAME)
    for name in ("meaning", "whole numbers", "on or off", "merges", "silent"):
        assert in_text(f"{counts[name]:,}"), name
    assert in_text(f"{100 * counts['explained'] / counts['merges']:.1f}% of the repeats")
    assert in_text(f"explains {100 * counts['straight'] / counts['merges']:.0f}% of the repeats")
    assert in_text(f"{counts['several drawings']} meanings still have more than one simplest picture")
    for rule, count in uses.items():
        assert in_text(f"| {count:,} |"), rule


def test_the_text_has_the_right_table_of_what_survives():
    found = summary.survival()
    for name in PROPERTIES:
        assert not found[name, FEEDING].lost and not found[name, JOINS[1]].lost
    for name, start in (("forgets", "Forgets"), ("settles", "Settles"), ("stays within bounds", "Stays within bounds")):
        one = found[name, LOOPING]
        line = next(line for line in README.splitlines() if line.startswith(f"| {start}"))
        assert line.endswith(f"| never | never | {100 * one.lost / one.had:.0f}% |")


def test_the_text_has_the_right_numbers_of_swaps():
    (_, tried, changed, _), (_, also_tried, also_changed, where) = swaps()
    assert not changed and in_text(f"{tried:,} times, a part was replaced")
    assert in_text(f"{also_changed} of {also_tried:,} swaps changed the whole") and set(where) == {"the other feeds it"}


def test_the_text_is_right_about_loops_through_controls():
    had, lost = loops_through_controls(ALL)
    assert in_text(f"in all but {lost} of {had:,} cases")


def test_swapping_different_parts_does_change_the_whole():
    labels = [0] * len(SMALL[:6])
    _, changed = exchanged(SMALL[:6], labels, some_signals(any_numbers))
    assert changed


def test_one_is_one():
    assert multiply(ONE, KEEPER) == KEEPER

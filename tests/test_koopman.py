"""Koopman: written-out matrices against plain runs, the search against exact ranks, and the text against the table."""

import random
from fractions import Fraction
from pathlib import Path

import pytest

from research.given import all_polymers, named, short_name, with_a_switch
from research.koopman import summary
from research.koopman.check import COUNTS, agrees, staircase
from research.koopman.closing import closing
from research.koopman.realize import realize
from research.koopman.smallest_linear import smallest_linear
from research.koopman.spectrum import characteristic, cyclotomic, spectrum
from research.koopman.write_table import TABLE

SMALL = with_a_switch(all_polymers(2))
CLOCK = "relay(switch(A, ↩relay))"
README = (Path(__file__).parents[1] / "research" / "koopman" / "README.md").read_text(encoding="utf-8")


def test_a_clock_needs_three_numbers_and_its_rhythm_is_an_eigenvalue():
    linear = realize(named(CLOCK, SMALL))
    assert len(linear.measurements) == 3
    assert spectrum(linear.matrices[1]) == ({1: 1, 4: 2}, 0, 0)  # with A held: 1, i and -i
    assert spectrum(linear.matrices[0]) == ({1: 1}, 2, 0)


@pytest.mark.parametrize("place", range(0, len(SMALL), 9))
def test_the_matrices_say_the_same_as_the_polymer(place):
    polymer = SMALL[place]
    size = smallest_linear([polymer]).size[0]
    if not 0 < size <= 8:  # says nothing, or keeps growing
        return
    linear = realize(polymer)
    assert len(linear.measurements) == size
    assert agrees(polymer, linear, random.Random(place), 150)


def test_a_gate_that_counts_needs_ever_more_numbers():
    counts = named(COUNTS, with_a_switch(all_polymers()))
    table = staircase(counts, 5)
    assert table == [[int(up <= down) for down in range(6)] for up in range(6)]
    assert closing([counts]).size[0] == -1


def test_polymers_without_a_gate_need_no_more_numbers_than_neurons_and_the_push():
    linear = [polymer for polymer in all_polymers(2) if "switch" not in polymer.kinds]
    sizes = smallest_linear(linear).size
    assert all(
        0 < size <= sum(2 if kind == "turner" else 1 for kind in polymer.kinds) + 1
        for polymer, size in zip(linear, sizes)
    )


def test_eigenvalues_are_sorted_into_kinds():
    quarter_turn = [[Fraction(0), Fraction(-1)], [Fraction(1), Fraction(0)]]
    assert characteristic(quarter_turn) == [1, 0, 1] == cyclotomic(4)
    assert spectrum([[Fraction(2)]]) == ({}, 0, 1)


@pytest.fixture(scope="module")
def rows():
    if not TABLE.exists():
        pytest.skip("write the table first")
    return summary.read()


def test_the_table_has_every_polymer_with_a_switch():
    lines = TABLE.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 + len(with_a_switch(all_polymers()))


def test_the_text_has_the_counts_of_the_table(rows):
    sizes, rule = summary.sizes(rows), summary.rule(rows)
    linear = sum(sizes.values())
    for number in (len(rows), linear, len(rows) - linear, *rule.values()):
        assert f"{number:,}" in README, number
    assert f"{100 * linear / len(rows):.0f}%" in README


def test_the_table_agrees_with_the_search(rows):
    some = [row for row in rows if row.monomers < 3]
    polymers = {short_name(polymer): polymer for polymer in SMALL}
    found = closing([polymers[row.polymer] for row in some]).size
    assert [row.size or -1 for row in some] == found.tolist()

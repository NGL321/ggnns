"""The experiment with eigenvectors: they solve the equation, add up to what the polymers do, and tell the families."""

import csv
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent.parent / "research" / "eigenvectors"
sys.path.insert(0, str(HERE))

from basis import basis
from check_rules import check
from compare_degrees import compare
from degree import DEGREES
from distinct import distinct
from find_eigenvectors import find_eigenvectors
from graph import graph
from guess import share_guessed
from laplacian import laplacian
from list_polymers import list_polymers
from loops import dials, loop_groups, loop_signs
from names import short_name
from polymers import Bench, Polymer, census, family
from read_family import read_family, read_from_eigenvalues
from roots import roots
from turn_dials import settled_by_signs
from write_tables import TABLES, eigenvector_rows

ECHO = Polymer(("relay", "mixer"), (((1, 0),), ("A", (0, 0))), ((1,), (1, 1)))
RING = Polymer(("relay", "mixer"), (((1, 0),), ("A", (0, 0))), ((1,), (1, -1)))
CHANGE = Polymer(("mixer", "relay"), (("A", (1, 0)), ("A",)), ((1, 1), (-1,)))
CHOOSER = Polymer(("switch", "switch"), (("A", (1, 0)), ("B", (0, 0))), ((1, 1), (1, 1)))
KEEPERS = Polymer(("keeper",) * 3, (((1, 0),), ((2, 0),), ("A",)), ((1,), (1,), (1,)))


@pytest.fixture(scope="module")
def few():
    """[(polymer, behaviors)] with one or two monomers."""
    return [(polymer, behaviors) for rows in census(2).values() for polymer, behaviors, _ in rows]


@pytest.fixture(scope="module")
def two():
    """[(polymer, family)] with two monomers, each doing something new."""
    return [(polymer, name) for polymer, name in distinct(2) if len(polymer.kinds) == 2]


def eigenvectors(polymer, count="once"):
    _, matrix, signals = graph(polymer)
    whole = laplacian(matrix, signals, count)
    return whole, find_eigenvectors(whole, signals if count != "out" else 0)


def patterns(polymer):
    """{what one step multiplies by: eigenvector}"""
    return {complex(np.round(one.step, 6)): one.vector for one in eigenvectors(polymer)[1]}


@pytest.mark.parametrize("count", DEGREES)
def test_eigenvectors_solve_the_equation_and_leave_no_gap(few, count):
    for polymer, _ in few:
        whole, found = eigenvectors(polymer, count)
        for one in found:
            assert np.allclose(whole @ one.vector, one.value * one.vector, atol=1e-7)
            for vector, before in zip((one.vector, *one.before), one.before):
                assert np.allclose(whole @ before, one.value * before - vector, atol=1e-7)
        vectors, listens = basis(found)
        assert vectors.shape == whole.shape and np.allclose(vectors @ listens, np.eye(len(whole)), atol=1e-7)


def test_together_they_do_what_the_polymer_does(few):
    plain = [polymer for polymer, _ in few if "switch" not in polymer.kinds]
    held = np.ones(12)
    said = Bench(plain).run(held, held)
    for polymer, answer in zip(plain, said):
        names, _, signals = graph(polymer)
        found = eigenvectors(polymer)[1]
        vectors, listens = basis(found)
        step = np.diag([one.step for one in found for _ in range(1 + len(one.before))])
        place = 0
        for one in found:
            for later in range(place + 1, place + 1 + len(one.before)):
                step[later - 1, later] = 1
            place += 1 + len(one.before)
        parts = listens[:, :signals].sum(axis=1)
        for value in answer:
            parts = step @ parts
            assert np.isclose(vectors[names.index("0")] @ parts, value, atol=1e-6 * max(1, abs(value)))


def test_an_echo_keeps_its_direction_and_flips():
    echo = patterns(ECHO)
    assert np.allclose(echo[-1], [0, 1, -1])
    assert np.allclose(eigenvectors(ECHO)[1][0].vector, [0, 0.5, 0.5])
    assert len(eigenvectors(ECHO)[1][0].before) == 1  # a held signal piles up


def test_a_ring_turns():
    ring = patterns(RING)
    assert np.allclose(ring[1j], [0, 1, 1j]) or np.allclose(ring[1j], [0, 1, -1j])
    assert np.allclose(ring[1], [1, 0.5, 0.5])


def test_a_change_detector_settles_at_zero_and_differs_from_a_combiner_in_nothing_else():
    combiner = Polymer(CHANGE.kinds, CHANGE.sources, ((1, 1), (1,)))
    assert np.allclose(patterns(CHANGE)[1], [1, 0, -1])
    assert np.allclose(patterns(combiner)[1], [1, 2, 1])
    assert sorted(patterns(CHANGE), key=str) == sorted(patterns(combiner), key=str)


def test_the_choosers_decision_and_its_tie():
    assert np.allclose(patterns(CHOOSER)[-1], [0, 0, 1, 1])
    (decision,) = [one.vector for one in eigenvectors(CHOOSER)[1] if one.value == 0 and not one.vector[:2].any()]
    assert np.isclose(decision[2], -decision[3]) and abs(decision[2]) > 0.1
    at_once, later = np.ones(20), (np.arange(20) >= 1) * 1.0
    bench = Bench([CHOOSER])
    assert set(bench.run(at_once, at_once)[0, -6:]) == {0, 1}
    assert bench.run(at_once, later)[0, -1] == 1 and bench.run(later, at_once)[0, -1] == 0


def test_the_family_can_be_read_from_the_eigenvectors_but_not_from_the_eigenvalues(few):
    plain = [(polymer, family(behaviors)) for polymer, behaviors in few if "switch" not in polymer.kinds]
    assert all(read_family(polymer) == name for polymer, name in plain)
    assert sum(read_from_eigenvalues(polymer) == name for polymer, name in plain) == 187
    assert read_family(KEEPERS) == "Growers"


def test_rules_hold_for_all_small_polymers(few):
    for rule, holds, number in check(few):
        assert holds == number > 0, rule


def test_counted_by_in_degree_the_eigenvectors_for_zero_are_shares(few):
    for polymer, _ in few:
        names, matrix, _ = graph(polymer)
        if matrix.min() < 0:
            continue
        rest = [one.vector for one in eigenvectors(polymer, "in")[1] if one.value == 0]
        assert np.min(rest) > -1e-9 and np.allclose(np.sum(rest, axis=0), 1), names


def test_degree_1_tells_the_most(two):
    plain = compare([row for row in two if "switch" not in row[0].kinds])
    scores = [plain[f"eigenvalues, degree counted {count}"] for count in DEGREES]
    assert scores == sorted(scores, reverse=True)


def test_signs_settle_the_kind_of_every_eigenvalue_with_one_dial(few):
    random = np.random.default_rng(0)
    one = [polymer for polymer, _ in few if dials(graph(polymer)[1]) == 1]
    assert all(settled_by_signs(polymer, "once", random) for polymer in one[::9])


def test_guesses_never_use_the_polymer_itself_and_split_ties():
    assert share_guessed([1, 1, 2], ["a", "a", "b"]) == pytest.approx(2 / 3)
    assert share_guessed([1, 1, 1], ["a", "b", "c"]) == 0
    assert share_guessed([1, 1, 1, 1], ["a", "a", "b", "b"]) == 0
    assert share_guessed([1] * 5, ["a", "a", "b", "b", "c"]) == 0


def test_roots_finds_repeats_exactly():
    assert roots((1, 0, 2, 0, 1)) == [(-1j, 2), (1j, 2)]
    assert roots((1, -3, 3, -1)) == [(1, 3)]
    assert roots((1, -2, 1, 0)) == [(0, 1), (1, 2)]


def test_loops():
    matrix = graph(RING)[1]
    assert loop_groups(matrix) == [[1, 2]] and dials(matrix) == 1
    assert loop_signs(matrix) == (False, True) and loop_signs(graph(ECHO)[1]) == (True, False)
    assert loop_groups(graph(CHANGE)[1]) == [] and dials(graph(CHANGE)[1]) == 0


def test_the_table_is_up_to_date():
    with open(TABLES / "eigenvectors.csv", newline="", encoding="utf-8") as file:
        assert list(csv.reader(file)) == [list(map(str, row)) for row in eigenvector_rows(2)], "run write_tables.py"


def test_every_polymer_has_a_name_of_its_own():
    polymers = [polymer for size in (1, 2, 3) for polymer in list_polymers(size)]
    names = list(map(short_name, polymers))
    assert len(set(names)) == len(names)
    assert "relay(relay(switch(A, ↩1st relay)))" in names and "relay(relay(switch(A, ↩2nd relay)))" in names

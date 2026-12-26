"""The holes of polymers: shortening changes nothing, types are what they should be, and the counts stay as reported."""

import csv
import random

import pytest

from research.given import Polymer, all_polymers, named, with_a_switch
from research.topology import check
from research.topology.build_page import PAGE, SCRIPTS, single_holes
from research.topology.holes import count_holes, linked_loops, loops_around, only_hole
from research.topology.responses import answer
from research.topology.resting import pairs_of_signals, resting
from research.topology.run_drawing import run_drawing
from research.topology.shorten import shorten
from research.topology.standard_form import WIRE, standard_form
from research.topology.usual_tools import clique_holes, path_holes
from research.topology.write_tables import TABLE


@pytest.fixture(scope="module")
def polymers():
    return all_polymers()


@pytest.fixture(scope="module")
def types(polymers):
    return check.sort_into_types(polymers)


def form(name, polymers):
    return standard_form(shorten(named(name, polymers)))


def test_every_small_polymer_says_the_same_as_its_shortened_drawing(polymers):
    draws = random.Random(3)
    for polymer in polymers[:434]:
        signals = {name: [draws.randint(-3, 3) for _ in range(16)] for name in "AB"}
        drawing = shorten(polymer)
        expected = [0] * 16 if drawing is None else run_drawing(drawing, signals)
        assert expected[1:] == answer(polymer, signals)[:-1]


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("relay(A)", "relay(-relay(-A))"),
        ("keeper(A)", "relay(-keeper(A))"),
        ("mixer(A, B)", "mixer(A, -relay(B))"),
        ("turner(A)", "relay(mixer(A, -↩relay))"),
    ],
)
def test_types_ignore_relays_signs_and_delays(one, other, polymers):
    assert form(one, polymers) == form(other, polymers)


def test_a_switch_cannot_be_turned_over():
    def between(kind, sign):
        """A relay with this sign, between two switches or two mixers."""
        middle = (kind, "relay", kind), (((1, 0), "B"), ((2, 0),), ("A", "B")), ((1, 1), (sign,), (1, 1))
        return standard_form(shorten(Polymer(*middle)))

    assert between("switch", 1) != between("switch", -1)
    assert count_holes(between("switch", 1)) == count_holes(between("mixer", 1)) == 1


@pytest.mark.parametrize(
    ("name", "hole"),
    [
        ("keeper(A)", ("loop", 1, 1)),
        ("turner(A)", ("loop", 2, -1)),
        ("mixer(A, relay(A))", ("routes", 1, 1)),
        ("mixer(A, relay(-A))", ("routes", 1, -1)),
    ],
)
def test_known_holes(name, hole, polymers):
    assert only_hole(form(name, polymers)) == hole


def test_a_line_has_no_hole(polymers):
    assert form("relay(A)", polymers) == WIRE
    assert count_holes(WIRE) == 0


def test_linked_loops_are_found_with_their_delays(polymers):
    ((group, wires, loops),) = linked_loops(form("mixer(A, keeper(↩mixer))", polymers))
    assert loops == 2
    assert loops_around(group, wires) == ((1, 1), (2, 1))


def test_the_chooser_has_three_resting_states_where_both_signals_are_on(polymers):
    pairs = pairs_of_signals()
    rest = resting(named("switch(A, switch(B, ↩1st switch))", polymers), pairs)
    a, b = pairs.T
    both = (a > 0) & (b > 0) & (a < 20 * b) & (b < 20 * a)
    assert (rest.number == 1 + 2 * both).all()
    assert (rest.index == 1).all()


def test_usual_tools_on_known_drawings():
    ring = [("a", "b"), ("b", "c"), ("c", "a")]
    detour = [("a", "b"), ("b", "c"), ("a", "c")]
    square = [("a", "b"), ("b", "d"), ("a", "c"), ("c", "d")]
    both_ways = [("a", "b"), ("b", "a")]
    points = ["a", "b", "c", "d"]
    assert [path_holes(points[: 4 if arrows is square else 3], arrows) for arrows in (ring, detour, square)] == [
        1,
        0,
        0,
    ]
    assert [clique_holes(points[: 4 if arrows is square else 3], arrows) for arrows in (ring, detour, square)] == [
        1,
        0,
        1,
    ]
    assert (path_holes(["a", "b"], both_ways), clique_holes(["a", "b"], both_ways)) == (0, 1)


def test_reported_numbers(polymers, types):
    plain = [some for one, some in types.items() if not check.has_switch(one)]
    assert (len(types), len(plain), sum(map(len, plain))) == (9861, 1119, 7894)
    assert check.single_holes_do_as_expected(types) == {
        ("loop", True): 1541,
        ("routes", True): 548,
        ("routes", "push only"): 209,
    }
    ends = check.apart_or_linked(types)
    assert (ends[(1, 1), "stays"], ends[(1, 1, 1), "stays"]) == (763, 18)
    assert [ends[(2,), what] for what in ("runs away", "gone", "stays")] == [1265, 121, 113]
    rest = check.resting_states(with_a_switch(polymers))
    assert sum(count for (numbers, _, _), count in rest.items() if max(numbers) > 1) == 1726
    assert not any(max(numbers) > 1 and not pushes_on for numbers, _, pushes_on in rest)
    assert check.constant_values(polymers) == {0: 5776, 1: 2124, 2: 10}


def test_linked_loops_run_away_unless_they_cancel_or_fit(types):
    for (one, other), (_, growth) in check.linked_pairs(types).items():
        (short, _), (long, sign) = one, other
        cancels = short == long and one[1] != sign
        fits = long == 2 * short and sign < 0
        assert (growth == 0) == cancels
        assert (growth == 1) == fits
        assert growth in (0, 1) or growth > 1.15


def test_table_and_page_are_up_to_date(types):
    with TABLE.open(encoding="utf-8") as file:
        assert sum(int(row["polymers"]) for row in csv.DictReader(file)) == sum(map(len, types.values()))
    page = (PAGE / "index.html").read_text(encoding="utf-8")
    assert all((PAGE / name).read_text(encoding="utf-8") in page for name in SCRIPTS)
    assert f'"count":{single_holes(types)[0]["count"]}' in (PAGE / "data.js").read_text(encoding="utf-8")

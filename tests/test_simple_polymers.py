"""The experiment with simple polymers: known polymers land in the right family, and the counts stay as reported."""

import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent.parent / "research" / "simple_polymers"
sys.path.insert(0, str(HERE))

from behaviors import find_behaviors
from build_atlas import build
from census import census
from families import family
from joined import Polymer
from rules import RULES
from run import Bench
from shape import shape

KNOWN = {
    "Choosers": Polymer(("switch", "switch"), (("A", (1, 0)), ("B", (0, 0))), ((1, 1), (1, 1))),
    "Change detectors": Polymer(("mixer", "relay"), (("A", (1, 0)), ("A",)), ((1, 1), (-1,))),
    "Echoes": Polymer(("relay", "mixer"), (((1, 0),), ("A", (0, 0))), ((1,), (1, 1))),
    "Ringers": Polymer(("relay", "mixer"), (((1, 0),), ("A", (0, 0))), ((1,), (1, -1))),
    "Gated holders": Polymer(("keeper", "switch"), (((1, 0),), ("A", "B")), ((1,), (1, 1))),
}


@pytest.fixture(scope="module")
def two():
    return census(2)[2]


@pytest.mark.parametrize("name", KNOWN)
def test_known_polymers_land_in_their_family(name):
    (behaviors,) = find_behaviors([KNOWN[name]])
    assert family(behaviors) == name


def test_the_counts_are_the_ones_in_the_text(two):
    assert len(two) == 422
    assert sum(is_new for *_, is_new in two) == 149


def test_only_two_switches_can_choose(two):
    choosers = [polymer for polymer, behaviors, is_new in two if is_new and "chooses" in behaviors]
    assert [(polymer.kinds, shape(polymer)) for polymer in choosers] == [(("switch", "switch"), "loop")]


@pytest.mark.parametrize("behavior", RULES)
def test_no_behavior_without_its_parts(two, behavior):
    _, fits = RULES[behavior]
    assert all(fits(polymer) for polymer, behaviors, _ in two if behavior in behaviors)


def test_what_came_first_wins():
    bench = Bench([KNOWN["Choosers"]])
    early, late = np.ones(20), np.r_[np.zeros(5), np.ones(15)]
    assert bench.run(early, late)[0, -1] == 1
    assert bench.run(late, early)[0, -1] == 0


def test_the_atlas_is_up_to_date():
    assert (HERE / "atlas" / "index.html").read_text(encoding="utf-8") == build()


def test_a_strict_switch_ignores_controls_below_zero():
    """A relay that turns its own switch over: with -20, every pass makes the next one larger."""
    polymer = Polymer(("relay", "switch"), (((1, 0),), ("A", (0, 0))), ((-1,), (1, 1)))
    weighted, strict = find_behaviors([polymer]), find_behaviors([polymer], strict=True)
    assert (family(weighted[0]), family(strict[0])) == ("Run away", "Combiners")

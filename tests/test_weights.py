"""Weights of any size: against plain runs, against the library, and the text against the tables."""

import random
from pathlib import Path

import numpy as np
import pytest

from polymer import Shape, copy, run, unroll
from research.given import STRONG, all_polymers, named, short_name, weights
from research.weights import summary
from research.weights.check import FLIP_FLOP, LOOP, numbers_that_count, still_a_latch
from research.weights.dials import count_dials, count_levels, dial_wires, in_other_units, only_dials
from research.weights.earlier import agree, holes, told_by_eigenvalues
from research.weights.kept import families_of
from research.weights.lasting import lasting
from research.weights.learning import GRADED, STRICT, finds_back, losses, words
from research.weights.long_run import CHAOS, GROWS, REST, RHYTHM, RUNS_AWAY, long_run
from research.weights.maps import ESCAPES, RESTS, maps
from research.weights.walls import turned, with_one_dial
from research.weights.weighted import HALFWAY, NEURONS, RIGHT_ABOVE_0, drawn, weighted

ALL = all_polymers()
SMALL = all_polymers(2)
SOME = [*SMALL, *ALL[len(SMALL) :: 40]]
README = (Path(__file__).parents[1] / "research" / "weights" / "README.md").read_text(encoding="utf-8")


def coins(steps, seed=0):
    chance = np.random.default_rng(seed)
    return np.repeat((chance.random((2, steps)) < 0.5).astype(float), chance.integers(1, 6, steps), axis=1)[:, :steps]


def one(name, *strengths):
    """A polymer with its dials at these strengths, signs included."""
    bench = weighted([named(name, ALL)])
    changed = bench.weights.copy()
    for (listener, source), strength in zip(dial_wires(bench, 0), strengths):
        changed[0, listener, source] = strength
    return bench.with_weights(changed)


def plain_run(bench, place, a, b):
    """One polymer step by step in plain Python, from the rule alone."""
    size = bench.neurons[place]
    now, said = [0.0] * size, []
    for signals in zip(a, b):
        heard = dict(enumerate([*now, *([0.0] * (NEURONS - size)), *signals, 1.0]))
        after = []
        for listener in range(size):
            total = sum(bench.weights[place, listener, source] * value for source, value in heard.items())
            shut = any(value > bench.closes[place, listener, source] for source, value in heard.items())
            after.append(0.0 if bench.switches[place, listener] and (shut or total < 0) else total)
        now = after
        said.append(now[0])
    return np.array(said)


@pytest.mark.parametrize("spread", [0.05, 3])
def test_it_runs_by_the_rule(spread):
    bench = drawn(weighted(SOME), spread, np.random.default_rng(1))
    a, b = coins(30)
    said = bench.run(a, b)
    for place in range(0, len(SOME), 17):
        assert said[place] == pytest.approx(plain_run(bench, place, a, b), rel=1e-9, abs=1e-9)


def test_with_1_and_minus_1_it_is_what_we_had():
    a, b = coins(60)
    said = weighted(SMALL).run(a, b)
    for place in range(0, len(SMALL), 11):
        matrix, switches = weights(SMALL[place])
        values, before = np.zeros(len(switches)), []
        for signals in zip(a, b):
            heard = np.concatenate([values, signals, [1]])
            shut = ((matrix == -STRONG) & (heard > 0)).any(axis=1)
            total = np.where(matrix == -STRONG, 0, matrix) @ heard
            values = np.where(switches & (shut | (total < 0)), 0, total)
            before.append(values[0])
        assert said[place].tolist() == before


def library_network(bench, place):
    """The same polymer, built and run by the library. Every wire delivers what its sender said in the step before."""
    shape, size = Shape("Any weights"), bench.neurons[place]
    neurons = [shape.neurons(f"n{number}") for number in range(size)]
    signals = [shape.open(name) for name in ("A", "B", "push")]
    for listener, source in np.argwhere(bench.weights[place, :size]):
        sender = neurons[source] if source < NEURONS else signals[source - NEURONS]
        shape.cable(sender, neurons[listener], copy, next=True, fixed=float(bench.weights[place, listener, source]))
    return unroll(shape)


def test_the_library_says_the_same_with_any_weights():
    straight = [polymer for polymer in SOME if "switch" not in polymer.kinds][::9]
    bench = drawn(weighted(straight), 3, np.random.default_rng(2))
    a, b = coins(12)
    said = bench.run(a, b)
    for place in range(len(straight)):
        network = library_network(bench, place)
        signals = [{"A": one_a, "B": one_b, "push": 1.0} for one_a, one_b in zip(a, b)]
        values = run(network, [*signals, signals[-1]], steps=len(a) + 1)
        assert values[1:, network.where("n0")].ravel() == pytest.approx(said[place], rel=1e-9, abs=1e-9)


def test_every_mixer_brings_a_dial_and_every_other_monomer_none():
    bench = weighted(ALL)
    assert count_dials(bench).tolist() == [polymer.kinds.count("mixer") for polymer in ALL]
    assert (count_dials(bench) + count_levels(bench) <= [len(polymer.kinds) for polymer in ALL]).all()


def test_dials_are_holes_where_signals_reach_every_part():
    bench = weighted(SOME)
    for place, count in enumerate(holes(bench)):
        assert count is None or count == count_dials(bench)[place]


def test_other_units_change_nothing_but_the_unit_of_the_readout():
    chance = np.random.default_rng(3)
    bench = drawn(weighted(SOME), 0.2, chance)
    changed, unit = in_other_units(bench, chance)
    a, b = coins(40)
    said, other = bench.run(a, b), changed.run(a, b)
    calm = np.abs(said).max(axis=1) < 1e6
    assert other[calm] / unit[calm, None] == pytest.approx(said[calm], rel=1e-9, abs=1e-9)


def test_everything_that_matters_fits_into_the_dials_and_levels():
    bench = drawn(weighted(SOME), 3, np.random.default_rng(4))
    a, b = coins(40)
    for place in range(0, len(SOME), 13):
        free = dial_wires(bench, place)
        said = bench.some([place]).run(a, b)[0]
        if free is None or np.abs(said).max() > 1e6:
            continue
        changed, unit = only_dials(bench, place)
        others = [pair for pair in map(tuple, np.argwhere(bench.wires[place]).tolist()) if pair not in free]
        assert all(abs(changed.weights[0][pair]) == pytest.approx(1) for pair in others)
        assert changed.run(a, b)[0] / unit == pytest.approx(said, rel=1e-9, abs=1e-9)


def test_a_loop_fades_keeps_or_explodes():
    found = {strength: lasting(one(LOOP, strength))[0] for strength in (0.99, 1, 1.01, -1, 0.001)}
    assert found == {0.99: "fades", 1: "keeps", 1.01: "explodes", -1: "keeps", 0.001: "gone"}


def test_eigenvalues_tell_it_too():
    straight = [polymer for polymer in SOME if "switch" not in polymer.kinds]
    for spread in (0.2, 3):
        bench = drawn(weighted(straight), spread, np.random.default_rng(5))
        assert agree(told_by_eigenvalues(bench), lasting(bench)) > 0.98


def test_the_flip_flop_does_not_mind_and_the_loop_does():
    assert still_a_latch(FLIP_FLOP, ALL, 0.2, draws=40) == 1
    assert still_a_latch(LOOP, ALL, 0.01, draws=40) == 0


def ends(name, setting, *strengths):
    found = long_run(one(name, *strengths))
    return found.ends[0, setting], found.lengths[0, setting]


def test_rest_rhythm_and_running_away_meet_at_1():
    name = "switch(mixer(on, ↩switch), A)"
    assert ends(name, 0, 0.98)[0] == REST
    assert ends(name, 0, 1)[0] == GROWS
    assert ends(name, 0, 1.02)[0] == RUNS_AWAY
    assert ends(name, 0, -1.02) == (RHYTHM, 4)


def test_whole_numbers_repeat_and_what_lies_between_them_does_not():
    name = "mixer(on, -switch(keeper(↩mixer), A))"
    assert [ends(name, 0, strength) for strength in (-1, -2, -3)] == [(RHYTHM, 11), (RHYTHM, 16), (RHYTHM, 21)]
    assert [ends(name, 0, strength)[0] for strength in (-1.05, -1.9, -2.5)] == [CHAOS] * 3


def test_no_chaos_with_1_and_minus_1():
    assert not (long_run(weighted(SOME)).ends == CHAOS).any()


def test_a_map_has_the_borders_that_it_should():
    bench = weighted(ALL)
    name = "mixer(A, mixer(↩1st mixer, relay(↩2nd mixer)))"
    squares = maps(bench, [next(place for place, polymer in enumerate(ALL) if short_name(polymer) == name)], 12)[0, 1]
    values = (np.arange(12) + 0.5) / 12 * 4.8 - 2.4
    rests = np.abs(values[:, None] + values[None, :]) < 1
    assert (squares == np.where(rests, RESTS, ESCAPES)).all()


def test_the_slope_is_the_slope():
    bench = weighted(SMALL)
    places, wires = with_one_dial(bench)
    some, signals = bench.some(places), words(np.random.default_rng(6), count=2, steps=20)
    strengths = np.array([0.7, 0.7 + 1e-6])
    loss, slope = losses(some, wires, signals, GRADED, strengths)
    smooth = np.abs(loss[:, 1]) < 1e6
    assert ((loss[:, 1] - loss[:, 0]) / 1e-6)[smooth] == pytest.approx(slope[smooth, 0], rel=1e-3, abs=1e-4)


def test_downhill_leads_a_loop_home_but_not_a_strict_switch():
    bench = weighted(ALL)
    places, wires = with_one_dial(bench)
    names = [short_name(ALL[place]) for place in places]
    rows = [names.index(LOOP), names.index("switch(on, mixer(-A, on))")]
    signals = words(np.random.default_rng(0))
    back = finds_back(losses(bench.some(places[rows]), wires[rows], signals, STRICT)[1])
    assert back[0].all() and not back[1].any()


def test_turning_a_dial_turns_only_one_wire():
    bench = weighted(SMALL)
    places, wires = with_one_dial(bench)
    changed = turned(bench.some(places), wires, 1.7).weights != bench.weights[places]
    assert (changed.sum(axis=(1, 2)) == 1).all()


def test_a_small_error_shuts_a_switch_that_has_no_level():
    polymer = named("switch(on, mixer(A, -relay(A)))", ALL)
    a, b = np.ones(20), np.zeros(20)
    for closes, open_in_the_end in ((HALFWAY, 1), (RIGHT_ABOVE_0, 0)):
        bench = weighted([polymer], closes)
        wire = dial_wires(bench, 0)[0]
        changed = bench.weights.copy()
        changed[0][wire] *= 0.95
        assert bench.run(a, b)[0, -1] == 1
        assert bench.with_weights(changed).run(a, b)[0, -1] == open_in_the_end


# The text against the tables


def in_text(value):
    return value in README


def test_the_text_has_the_right_shares_of_families():
    found = summary.table()
    families = summary.families(found)
    for name in ("Combiners", "Gates", "Choosers", "Clocks", "Holders", "Ringers", "Echoes", "Change detectors"):
        shares = families[name][1]
        row = " | ".join(f"{100 * shares[condition]:.0f}%" for condition in ("1%", "5%", "20%", "1/3 to 3"))
        assert in_text(f"| {name} | {row} |"), name
    row = " | ".join(f"{100 * found.same[condition].mean():.0f}%" for condition in ("1%", "5%", "20%", "1/3 to 3"))
    assert in_text(f"| All | {row} |")


def test_the_text_has_the_right_numbers():
    found, dial, borders = summary.table(), summary.one_dial(), summary.borders()
    _, wires, numbers = numbers_that_count(weighted(ALL))
    assert in_text(f"{wires:.1f} wires with a strength, but only {numbers:.1f} numbers that count")
    memories = summary.memories(found)
    assert in_text(f"In {sum(count for count, _ in memories.values()):,} polymers, a tap leaves its mark for good")
    assert memories["a loop alone"][1]["1%"] == 0
    walls = summary.where_walls_are(dial)
    assert (
        in_text(f"{walls['none']:,} do the same")
        and in_text(f"at exactly 1 in {walls['at 1']}")
        and in_text(f"in {walls['at 1/2']}.")
    )
    assert in_text(f"{100 * borders['any'][0]:.0f}% of the polymers have a border") and in_text(
        f"it's {100 * borders['any'][1]:.1f}%"
    )
    assert in_text(f"In {(found.chaos > 0).sum()} polymers, all with three monomers")
    assert {len(found.polymers[place].kinds) for place in np.flatnonzero(found.chaos)} == {3}
    lengths = {length for some in found.lengths for length in some}
    assert in_text(f"{len(lengths)} different lengths turned up, up to {max(lengths)}")


def test_the_text_has_the_right_numbers_about_learning():
    dial = summary.one_dial()
    rows = [
        ("strict", ~dial.has_a_switch, "Without a switch"),
        ("strict", dial.has_a_switch, "With a switch that's on or off"),
        ("graded", dial.has_a_switch, "With a switch that closes smoothly around its level"),
    ]
    for kind, these, name in rows:
        these = these & dial.matters[kind]
        nearby, anywhere = dial.from_nearby[kind][these].mean(), (dial.finds_back[kind][these] == 1).mean()
        assert in_text(f"| {name} | {100 * nearby:.0f}% | {100 * anywhere:.0f}% |")


def test_the_table_is_what_comes_out_today():
    rows, places = summary.read("polymers"), random.Random(0).sample(range(len(ALL)), 300)
    bench = weighted([ALL[place] for place in places])
    assert families_of(bench).tolist() == [rows[place]["family"] for place in places]
    assert lasting(bench).tolist() == [rows[place]["a tap"] for place in places]

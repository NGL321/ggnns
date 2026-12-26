"""Controllers: against algebra, against plain runs, against what's known about filters, and the text against the tables."""

from pathlib import Path

import numpy as np
import pytest

from research.control import summary
from research.control.by_hand import film_by_hand
from research.control.calm import CALM, calmest
from research.control.check import go_on_when_cut_off, leaks, search_against_algebra, with_a_switch
from research.control.exact import cancels, joined
from research.control.hold import exact_when_off, film, find, judge
from research.control.larger import PLACE_AND_SPEED
from research.control.model import goes_on
from research.control.noise import NOISY, best_guess, best_guess_tested, improve
from research.control.noise import test as error_of
from research.control.steer import A, seen, steered
from research.control.strengths import strengths, with_strengths
from research.control.wirings import has_copies, hears, wirings
from research.control.worlds import (
    BOTH,
    NONE,
    PUSHES,
    RAMP,
    STEADY,
    SWING_2,
    SWING_3,
    SWING_4,
    SWING_6,
    WORLDS,
    episode,
)
from research.given import all_polymers, named, short_name
from research.weights.weighted import weighted

ALL = wirings()
STRAIGHT = [polymer for polymer in ALL if "switch" not in polymer.kinds]
OBEYS, ADDS_UP, SWINGS, HAS_A_MASS, RUNS_AWAY = WORLDS
PID = "mixer(A, mixer(A, keeper(A)))"
FOLDER = Path(__file__).parents[1] / "research" / "control"
README = (FOLDER / "README.md").read_text(encoding="utf-8")
HELD = summary.held()


def ready(name, *weights):
    """A polymer with these weights, wire by wire."""
    return with_strengths([named(name, ALL)], [weights])


def from_the_table(row):
    return ready(row["wiring"], *map(float, row["weights"].split()))


def test_every_wiring_is_there_once():
    assert len({short_name(polymer) for polymer in ALL}) == len(ALL) == 4442
    assert len(STRAIGHT) == 672
    assert not any(hears(polymer, "B") for polymer in ALL)
    assert has_copies(named("mixer(keeper(A), keeper(A))", ALL)) and not has_copies(
        named("mixer(keeper(A), relay(A))", ALL)
    )


def test_weights_go_in_and_out():
    polymer = named("mixer(A, switch(↩mixer, keeper(A)))", ALL)
    weights = [0.0 if does == "control" else number + 1.5 for number, (_, _, does) in enumerate(polymer.wires)]
    assert strengths(polymer, with_strengths([polymer], [weights]), 0) == weights


@pytest.mark.parametrize("world", WORLDS, ids=lambda world: world.name)
def test_it_runs_as_it_does_by_hand(world):
    random = np.random.default_rng(3)
    pushes, kicks = episode(STEADY, 2, 30, random)
    for polymer in ALL[::97]:
        weights = [0.0 if does == "control" else random.uniform(-1, 1) for _, _, does in polymer.wires]
        fast = film(with_strengths([polymer], [weights]), world, pushes, kicks)[0][0]
        slow = np.array(film_by_hand(polymer, weights, world, pushes, kicks))
        bounded = np.cumsum(np.abs(slow) > 1e9) == 0  # beyond that, the fast one stops at a ceiling
        assert fast[bounded] == pytest.approx(slow[bounded], rel=1e-9, abs=1e-9)


def test_a_relay_leaves_something_and_a_keeper_nothing():
    relay, keeper = ready("relay(A)", -0.5), ready("keeper(A)", -0.35)
    pushes, kicks = np.ones(400), np.zeros(400)
    assert film(relay, OBEYS, pushes, kicks)[0][0, -1] == pytest.approx(1 / 1.5)
    assert film(keeper, OBEYS, pushes, kicks)[0][0, -1] == pytest.approx(0, abs=1e-12)


@pytest.mark.parametrize(
    ("dial", "ends"), [(0.05, "still"), (0.6, "still"), (0.97, "still"), (1.0, "swings"), (1.03, "grows")]
)
def test_a_prediction_works_for_every_dial_below_1(dial, ends):
    off = np.abs(film(ready("keeper(A)", -dial), OBEYS, np.ones(3000), np.zeros(3000))[0][0])
    end = off[-6:].max()
    if ends == "still":
        assert end < 1e-6
    elif ends == "swings":  # forever, and as far as in the beginning
        assert end == pytest.approx(off[:6].max())
    else:
        assert end > 100


def test_the_push_decides_what_has_to_be_inside():
    bench = weighted(STRAIGHT)
    for push, count, needs in (
        (STEADY, 112, {"keeper": 1}),
        (RAMP, 17, {"keeper": 2}),
        (SWING_4, 157, {"turner": 1}),
        (BOTH, 50, {"keeper": 1, "turner": 1}),
        *((push, 0, {}) for push in (SWING_2, SWING_3, SWING_6)),
    ):
        names = [short_name(STRAIGHT[place]) for place in np.flatnonzero(cancels(bench, OBEYS, push, seed=5))]
        assert len(names) == count
        assert summary.all_have(names) == needs
        assert all(summary.can_cancel(push, world.name) == names for world in WORLDS)


def test_the_eigenvalues_are_those_of_the_run():
    # after a long time, what's left shrinks by the largest eigenvalue in every step
    row = next(row for row in HELD["adds up", STEADY] if row["wiring"] == PID)
    bench = from_the_table(row)
    largest = np.abs(np.linalg.eigvals(joined(bench.weights[0], bench.neurons[0], ADDS_UP)[0])).max()
    kicks = np.zeros(240)
    kicks[0] = 1
    off = np.abs(film(bench, ADDS_UP, np.zeros(240), kicks)[0][0])
    assert (off[160:240].max() / off[80:160].max()) ** (1 / 80) == pytest.approx(largest, abs=0.02)


def test_one_wiring_holds_all_five_worlds():
    everywhere = set.intersection(*(set(summary.can_hold(world.name, STEADY)) for world in WORLDS))
    assert everywhere == {PID}
    assert summary.can_hold("has a mass", STEADY) == [PID]
    largest, _ = calmest(weighted([named(PID, ALL)]), HAS_A_MASS, seed=4)
    assert largest[0] < CALM


def test_the_search_finds_nearly_all_that_algebra_does():
    expected, found, wrong = search_against_algebra()
    assert not wrong
    assert found > 0.98 * expected
    assert f"{found} of {expected}" in README


def test_with_a_switch_it_takes_the_same_copies():
    assert summary.all_have(with_a_switch(STEADY)) == {"keeper": 1}
    assert summary.all_have(with_a_switch(SWING_4)) == {"turner": 1}
    assert not any(with_a_switch(push) for push in (SWING_2, SWING_3, SWING_6))
    assert f"{len(with_a_switch(STEADY))} for a steady push and {len(with_a_switch(SWING_4))} for a swing" in README


def test_those_that_hold_go_on_when_cut_off():
    (_, always), (_, tuned) = go_on_when_cut_off()
    assert f"{100 * always:.0f}% keep pushing" in README and f"it's {100 * tuned:.0f}%" in README


def test_a_line_of_the_table_can_be_repeated():
    for world, push in (
        (OBEYS, STEADY),
        (ADDS_UP, SWING_4),
        (RUNS_AWAY, STEADY),
        (SWINGS, STEADY),
        (HAS_A_MASS, STEADY),
    ):
        for row in summary.by_wiring(HELD[world.name, push])[:4]:
            assert judge(from_the_table(row), world, push)[1][0] < 1e-6
            assert exact_when_off(from_the_table(row), world, push)[0] >= 0.5


def test_the_search_finds_what_it_should():
    found = find(weighted([named("keeper(A)", ALL), named("relay(A)", ALL)]), OBEYS, STEADY)
    assert exact_when_off(found.bench, OBEYS, STEADY).tolist() == [1, 0]


def test_cut_off_a_keeper_goes_on_and_a_relay_stops():
    assert goes_on(ready("keeper(A)", -0.35), OBEYS, STEADY)[0] == 1
    assert goes_on(ready("relay(A)", -0.5), OBEYS, STEADY)[0] == 0
    assert goes_on(ready("turner(A)", 0.3), OBEYS, SWING_4)[0] == 1


def test_each_monomer_ends_up_with_its_own_part():
    row = next(
        row for row in summary.by_wiring(HELD["obeys", BOTH]) if row["wiring"] == "mixer(keeper(A), 2nd of turner(A))"
    )
    says_keeper, _, hears_keeper, _ = map(float, row["weights"].split())
    times = np.arange(600)
    level, swing = 0.7, 0.4 * np.cos(np.pi * times / 2 + 0.3)
    readings, _ = film(from_the_table(row), OBEYS, level + swing, np.zeros(600))
    keeper = hears_keeper * readings[0].sum()  # it adds up everything it heard
    assert readings[0][-1] == pytest.approx(0, abs=1e-9)
    assert -says_keeper * keeper == pytest.approx(level)


def test_a_loop_inside_goes_silent_by_itself():
    signal = np.repeat([0.3, -0.8, 0.5], 400)
    said = np.abs(ready("mixer(A, keeper(↩mixer))", 1, -1, 0.3).run(signal, 0 * signal)[0])
    assert all(
        said[start + 2 : start + 8].max() > 0.1 and said[start + 390 : start + 400].max() < 1e-9
        for start in (0, 400, 800)
    )
    assert "mixer(A, keeper(↩mixer))" in summary.silent(STEADY) and "mixer(A, 1st of turner(↩mixer))" in summary.silent(
        SWING_4
    )
    assert summary.all_have(summary.silent(STEADY)) == {"keeper": 1} and summary.all_have(summary.silent(SWING_4)) == {
        "turner": 1
    }


def test_the_kalman_filter_is_right():
    # for a value that wanders by 0.3 per step behind noise of 1, there's a formula
    size = 0.3**2
    assert best_guess(NOISY[0]).error == pytest.approx((size + np.sqrt(size**2 + 4 * size)) / 2)
    for noisy in NOISY:
        assert best_guess_tested(noisy) == pytest.approx(best_guess(noisy).error, rel=0.03)


def test_two_mixers_are_the_kalman_filter_unfolded():
    wanders = NOISY[0]
    gain = best_guess(wanders).gain[0, 0]
    bench = ready("mixer(A, mixer(A, ↩1st mixer))", gain, 1 - gain, gain, 1 - gain)
    assert error_of(bench, wanders)[0] == pytest.approx(best_guess_tested(wanders), rel=1e-9)


def test_nobody_beats_the_kalman_filter():
    for name, by_size in summary.guesses().items():
        for rows in by_size.values():
            assert float(rows[0]["error over the smallest"]) >= 0.999, name


def test_fitting_finds_the_best_dial():
    swings = NOISY[2]
    found = improve(ready("turner(mixer(A, 1st of ↩turner))", -0.1, 1, -0.98), swings)
    assert error_of(found, swings)[0] / best_guess_tested(swings) < 1.005


def test_the_comparison_has_to_be_exact():
    wanders = NOISY[0]
    right, dial, comparison = (
        error_of(ready("keeper(mixer(A, ↩keeper))", *weights), wanders)[0]
        for weights in ((0.2, 1, -1), (0.21, 1, -1), (0.2, 1.05, -1))
    )
    assert abs(dial / right - 1) < 0.01
    assert comparison / right > 1.3


def test_four_monomers_follow_a_speed():
    drifts = NOISY[1]
    bench = with_strengths([PLACE_AND_SPEED], [[1, 0.27, 1, 1, -1, 0.022]])
    assert error_of(bench, drifts)[0] / best_guess_tested(drifts) < 2.1


def test_what_can_be_moved_and_seen():
    def numbers(name):
        bench = weighted([named(name, all_polymers())])
        return [int(one[0]) for one in (steered(bench), steered(bench, (A,)), seen(bench))]

    assert numbers("turner(A)") == [2, 2, 2]
    assert numbers("mixer(A, B)") == [1, 1, 1]
    assert numbers("mixer(keeper(A), relay(B))") == [3, 2, 3]


def test_a_leak_lets_a_push_through():
    _, formula, run = leaks(ALL)
    assert run == pytest.approx(formula, rel=1e-6)
    assert f"loses 1% per step, {100 * formula:.0f}% of a steady push" in README


def test_the_write_up_has_the_numbers_of_the_tables():
    for name, share in summary.moved_and_seen().items():
        assert f"{100 * share:.0f}%" in README, name
    for world in WORLDS:
        counts = [len(summary.can_hold(world.name, push)) for push in (NONE, STEADY, RAMP, SWING_4, BOTH)]
        assert f"| {world.name.capitalize()} | {' | '.join(str(count or 'none') for count in counts)} |" in README
    for push, says in (
        (STEADY, "Steady"),
        (RAMP, "Growing"),
        (SWING_4, "Swing of 4 steps"),
        (BOTH, "Steady, with a swing of 4 steps"),
    ):
        assert f"| {says} | {len(summary.can_cancel(push))} |" in README
    for by_size in summary.guesses().values():
        assert f"| × {float(by_size[2][0]['error over the smallest']):.2f}" in README
    assert (
        f"{len(summary.silent(STEADY))} wirings can go silent" in README
        and f"and {len(summary.silent(SWING_4))} for any swing" in README
    )


def test_the_page_shows_what_the_tables_say():
    page, data = ((FOLDER / "page" / name).read_text(encoding="utf-8") for name in ("index.html", "data.js"))
    assert "{{" not in page
    for push in PUSHES:
        assert (
            push == NONE
            or not summary.can_cancel(push)
            or f"<small>{len(summary.can_cancel(push))} wirings</small>" in page
        )
    assert all(name in data for name in ("WORLDS", "PARTS", "HIDDEN"))

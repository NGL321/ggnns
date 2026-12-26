"""Switches as a film of matrices: frames against a plain run, products against each other, and the text against the results."""

import csv

import numpy as np
import pytest

from research.given import all_polymers, named, weights, with_a_switch
from research.switching.film import STEPS, films, frame, wires_between_neurons
from research.switching.growth import ERASES, GROWS, KEEPS, growth_per_step, multiplied, steps_until_gone, verdict
from research.switching.larger import growth_by_switching
from research.switching.orders import all_frames, ceiling
from research.switching.write_table import TABLE

SMALL = with_a_switch(all_polymers(2))
SETTINGS = ((0, 0), (1, 0), (0, 1), (1, 1))


@pytest.mark.parametrize("setting", range(4))
def test_frames_do_what_the_polymer_does(setting):
    """x after = frame @ x before + what comes in through open rows, for one whole period."""
    found = films(SMALL, setting)
    for place in np.flatnonzero(found.period)[::5]:
        matrix, switches = weights(SMALL[place])
        wires, outside = (
            wires_between_neurons(SMALL[place]),
            matrix[:, len(switches) :] @ np.array([*SETTINGS[setting], 1]),
        )
        controls, outer = matrix == -20, matrix[:, len(switches) :] == -20
        outside += 20 * outer @ np.array([*SETTINGS[setting], 1])
        values, record = np.zeros(len(switches)), []
        for _ in range(120):
            heard = np.array([*values, *SETTINGS[setting], 1])
            total = wires @ values + outside
            shut = switches & ((controls & (heard > 0)).any(axis=1) | (total < 0))
            record.append(sum(1 << int(row) for row in np.flatnonzero(shut)))
            assert (frame(wires, record[-1]) @ values + np.where(shut, 0, outside) == np.where(shut, 0, total)).all()
            values = np.where(shut, 0, total)
            if np.abs(values).max() > 1e12:
                break
        start, period = found.begins[place], found.period[place]
        assert record[start : start + period] == found.shut[place, :period].tolist()


def test_the_clock_erases_every_nudge_but_keeps_ticking():
    polymer = named("relay(switch(A, ↩relay))", SMALL)
    found, wires = films([polymer], 1), wires_between_neurons(polymer)
    frames = [frame(wires, shut) for shut in found.shut[0, : found.period[0]]]
    assert (len(frames), verdict(growth_per_step(frames)), steps_until_gone(frames)) == (4, ERASES, 2)


def test_a_film_can_keep_less_than_its_best_frame_promises():
    polymer = named("mixer(on, mixer(↩1st mixer, -switch(↩1st mixer, A)))", with_a_switch(all_polymers()))
    found, wires = films([polymer], 0), wires_between_neurons(polymer)
    frames = [frame(wires, shut) for shut in found.shut[0, : found.period[0]]]
    assert [verdict(growth_per_step([one])) for one in frames] == [GROWS, KEEPS]
    assert verdict(growth_per_step(frames)) == KEEPS


def test_the_flat_film_has_the_roots_of_the_whole_round():
    polymer = named("turner(switch(A, 1st of ↩turner))", SMALL)
    found, wires = films([polymer], 1), wires_between_neurons(polymer)
    frames = [frame(wires, shut) for shut in found.shut[0, : found.period[0]]]
    size, steps = len(wires), len(frames)
    flat = np.zeros((size * steps, size * steps))
    for step, one in enumerate(frames):
        to = (step + 1) % steps
        flat[to * size : (to + 1) * size, step * size : (step + 1) * size] = one
    whole = np.linalg.eigvals(multiplied(frames).astype(float))
    for value in np.linalg.eigvals(flat):
        assert np.abs(whole - value**steps).min() < 1e-6


def test_no_order_of_calm_frames_grows_in_small_polymers():
    for polymer in SMALL[::7]:
        single, any_order, _ = ceiling(all_frames(polymer), most=2000)
        assert verdict(single) == GROWS or verdict(any_order if any_order > 0.5 else 0) == verdict(single)


def test_four_monomers_can_be_pumped():
    """Two mixers that hear themselves and feed each other through a switch."""
    wires = np.array([[1, 0, 0, 1], [0, -1, -1, 0], [1, 0, 0, 0], [0, 1, 0, 0]])
    assert growth_by_switching(wires, [2, 3]) == pytest.approx(1.3247, abs=1e-4)
    assert growth_by_switching(wires, [2]) == growth_by_switching(wires, [3]) == 0


def test_films_can_depend_on_what_came_first():
    chooser = [named("switch(A, switch(B, ↩1st switch))", SMALL)]
    first = [np.r_[np.full(20, one), np.full(STEPS - 20, 3)] for one in (1, 2)]
    assert films(chooser, first[0]).shut[0, 0] != films(chooser, first[1]).shut[0, 0]


def test_the_table_has_the_counts_of_the_text():
    with TABLE.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    pairs = [(row["best frame"], row["whole film"]) for row in rows]
    assert len(pairs) == 7356
    assert [sum(film == does for _, film in pairs) for does in (ERASES, KEEPS, GROWS)] == [3208, 3655, 493]
    assert sum(best == film for best, film in pairs) == 6918

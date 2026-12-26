"""Eigenvectors as wavelets: exact parts against each other, and the text against the results."""

import csv
import json

import numpy as np
import pytest

from research.given import all_polymers, named
from research.wavelets.check import steps_until_rebuilt
from research.wavelets.filters import can_be_undone, keep_energy, tap_responses
from research.wavelets.haar import basis, levels_of
from research.wavelets.modes import compose
from research.wavelets.nested import network, spread
from research.wavelets.pieces import pieces_needed, random_pieces, swings, waves
from research.wavelets.tree import tree
from research.wavelets.write_tables import TABLES

SMALL = all_polymers(2)


@pytest.mark.parametrize("levels", range(1, 6))
def test_polymers_rebuild_any_signal(levels):
    assert steps_until_rebuilt(levels) == 2 * levels


def test_sum_and_difference_are_two_polymers():
    sums, differences = (
        tap_responses(named(name, SMALL), 4)[0] for name in ("mixer(A, relay(A))", "mixer(A, relay(-A))")
    )
    assert sums.tolist() == [1, 1, 0, 0]
    assert differences.tolist() == [1, -1, 0, 0]
    assert keep_energy((1, 1), (1, -1))
    assert not can_be_undone((1, 1), (1, 0, -1))


def test_sum_and_difference_are_eigenvectors_of_two_neurons():
    values, vectors = np.linalg.eigh(np.array([[0, 1], [1, 0]]))
    assert values == pytest.approx([-1, 1])
    assert np.abs(vectors) == pytest.approx(np.full((2, 2), 1 / np.sqrt(2)))


@pytest.mark.parametrize("polymer", [one for one in SMALL if "switch" not in one.kinds][::7])
def test_small_loops_do_the_same(polymer):
    _, error = compose(polymer)
    assert error < 1e-9


def test_a_spectrum_gives_a_network():
    lasts = [1, 0.8, 0.5, 0]
    weights = network(lasts)
    for row, covers in zip(basis(8), levels_of(8)):
        expected = lasts[0 if covers == 0 else {8: 1, 4: 2, 2: 3}[covers]]
        assert weights @ row == pytest.approx(expected * row)
    assert weights[0] == pytest.approx([0.35, 0.35, 0.1, 0.1, 0.025, 0.025, 0.025, 0.025])


def test_waves_spread_and_wavelets_do_not():
    assert min(spread(row) for row in np.linalg.eig(np.roll(np.eye(16), 1, axis=0))[1].T) == pytest.approx(16)
    assert spread(basis(16)[-1]) == pytest.approx(2)


def test_waves_need_few_pieces_for_swings():
    signals = swings(np.random.default_rng(1), count=20)
    assert np.median(pieces_needed(signals, waves())) < 0.2 * np.median(pieces_needed(signals, random_pieces()))


@pytest.mark.parametrize("kind", [{}, {"levels": 1}, {"any_angle": True}])
def test_a_tree_only_turns(kind):
    steps = tree(np.random.default_rng(0).normal(size=(12, 20)), **kind)
    assert steps @ steps.T == pytest.approx(np.eye(12))


def test_a_tree_finds_twins():
    """Two equal rows become one row, and one that is empty."""
    random = np.random.default_rng(0)
    rows = random.normal(size=(6, 30))
    rows[4] = rows[1]
    folded = tree(rows, stops=(1,))[0] @ rows
    assert np.isclose(np.linalg.norm(folded, axis=1), 0).sum() == 1


def test_the_tables_say_what_the_text_says():
    with (TABLES / "weights.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    gains = [float(row["gain"]) for row in rows]
    assert len(rows) == 14
    assert min(gains) >= 0
    assert max(float(row["gain, weights shuffled"]) for row in rows) < 0.0085
    assert np.median([gain for row, gain in zip(rows, gains) if "digits" not in row["weights"]]) == pytest.approx(
        0.014, abs=0.001
    )
    pairs = sum(float(row["gain from pairs only"]) for row in rows)
    assert pairs / sum(gains) == pytest.approx(0.75, abs=0.03)


def test_the_loop_has_the_rhythms_of_the_signal():
    found = json.loads((TABLES / "prediction.json").read_text(encoding="utf-8"))
    for lesson in ("first", "second"):
        one = found[lesson]
        assert one["distance in the loop"] < 0.001
        assert one["distance alone"] > 0.1
        values = np.array(one["history"][-1]["loop"]) @ [1, 1j]
        for rhythm in one["rhythms"]:
            assert np.abs(values - np.exp(2j * np.pi * rhythm)).min() < 0.001
    assert found["cued"]["error with switches"] < 0.1 * found["cued"]["error without switches"]

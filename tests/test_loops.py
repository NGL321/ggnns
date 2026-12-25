"""Compare the networks that loop with the same networks written in plain NumPy."""

import numpy as np
import pytest
from grid_sheet import grid_sheet
from hopfield import PICTURES, hopfield, to_signals
from nested_modules import nested_modules
from ring_attractor import bump, ring_attractor
from two_way_hierarchy import two_way_hierarchy

from polymer import run, unroll


@pytest.mark.parametrize("place", [0, 20, 63])
def test_a_ring_attractor_holds_a_direction(place):
    flat = unroll(ring_attractor())
    cue = np.eye(64)[place]
    inputs = [{"cue": cue}] * 5 + [{"cue": 0 * cue}] * 195
    history = run(flat, inputs, steps=200)[:, flat.where("direction")]
    assert history[-1].argmax() == place
    assert np.allclose(history[-1], history[-2]) and 0 < (history[-1] > 0).sum() < 32


def test_a_ring_attractor_in_plain_numpy():
    flat = unroll(ring_attractor())
    window = 1.6 * bump(15)
    weights = np.array(
        [
            [window[(sender - listener + 7) % 64] if (sender - listener + 7) % 64 < 15 else 0 for sender in range(64)]
            for listener in range(64)
        ]
    )
    start = np.random.default_rng(0).random(64)
    expected = start
    for _ in range(10):
        expected = np.maximum(weights @ expected - 0.04 * expected.sum() + 0.2, 0)
    direction = flat.where("direction")
    before = np.zeros(len(flat.names))
    before[direction] = start
    assert np.allclose(run(flat, {"cue": np.zeros(64)}, steps=10, start=before)[-1, direction], expected)


def test_the_bump_on_a_grid_sheet_runs_over_the_edge():
    flat = unroll(grid_sheet())
    cue = np.zeros((16, 16))
    cue[15, 0] = 1
    inputs = [{"cue": cue}] * 5 + [{"cue": 0 * cue}] * 95
    sheet = run(flat, inputs, steps=100)[-1, flat.where("sheet")].reshape(16, 16)
    assert np.unravel_index(sheet.argmax(), sheet.shape) == (15, 0)
    assert np.isclose(sheet[14, 0], sheet[0, 0]) and np.isclose(sheet[15, 1], sheet[15, 15])
    assert (sheet > 0).mean() < 0.4


@pytest.mark.parametrize("name", PICTURES)
def test_a_hopfield_network_completes_pictures(name):
    picture = to_signals(PICTURES[name])
    start = picture.copy()
    start[32:] = np.random.default_rng(0).choice([-1.0, 1.0], size=32)
    end = run(unroll(hopfield(PICTURES.values())), {}, steps=20, start=start)[-1]
    assert (np.sign(end) == picture).all()


def test_a_two_way_hierarchy_in_plain_numpy():
    sizes, rate = (64, 32, 16, 8), 0.1
    flat = unroll(two_way_hierarchy(sizes, rate))
    random = np.random.default_rng(0)
    weights = [np.linalg.qr(random.normal(size=pair))[0] for pair in zip(sizes, sizes[1:])]
    x = np.random.default_rng(1).normal(size=64)

    guesses = [x] + [np.zeros(size) for size in sizes[1:]]
    errors = [np.zeros(size) for size in sizes[:-1]]
    for _ in range(50):
        from_above = [*errors[1:], 0]
        guesses[1:] = [
            guess + rate * (up.T @ error - above)
            for guess, up, error, above in zip(guesses[1:], weights, errors, from_above)
        ]
        errors = [below - up @ guess for below, up, guess in zip(guesses, weights, guesses[1:])]

    values = run(flat, {"x": x}, steps=50)[-1]
    for number, (guess, error) in enumerate(zip(guesses[1:], errors), start=1):
        assert np.allclose(values[flat.where(f"area{number}.guess")], guess)
        assert np.allclose(values[flat.where(f"area{number}.error")], error)


def test_the_error_settles():
    flat = unroll(two_way_hierarchy())
    x = np.random.default_rng(1).normal(size=64)
    history = run(flat, {"x": x}, steps=2000)
    assert np.allclose(history[-1], history[-2], atol=1e-6)


def test_signals_cross_nested_modules_through_their_hubs():
    flat = unroll(nested_modules(depth=2, branches=3))
    start = np.zeros(len(flat.names))
    start[flat.where("part0.part0.cells")] = 1
    history = run(flat, {}, steps=6, start=start)

    def first_step(name):
        return 1 + np.flatnonzero(history[:, flat.where(name)].any(axis=1))[0]

    assert [first_step(name) for name in ("part0.part0.hub", "part0.hub", "hub", "part2.hub", "part2.part2.cells")] == [
        1, 2, 3, 4, 6,
    ]  # fmt: skip

"""Every answer on the learning path that can be computed, computed again."""

import sys
from pathlib import Path

import numpy as np
import pytest

TOP = Path(__file__).parent.parent
sys.path.insert(0, str(TOP))

from research.given import all_polymers, named

sys.path.insert(0, str(TOP / "research" / "simple_polymers"))
from run import Bench

PATH = (TOP / "docs" / "learning.md").read_text()
STEPS = 12
TAP, HOLD, NEVER = np.eye(1, STEPS)[0], np.ones(STEPS), np.zeros(STEPS)


@pytest.fixture(scope="module")
def polymers():
    return all_polymers(3)


def says(polymers, name, a, b=NEVER):
    return Bench([named(name, polymers)], strict=True).run(a, b)[0]


def as_text(values):
    return ", ".join(str(int(value)).replace("-", "−") for value in values)


def test_a_ring_says_it_again_every_three_steps():
    ring = np.roll(np.eye(3), 1, axis=0)
    values, heard = np.array([1.0, 0, 0]), []
    for step in range(1, STEPS):
        values = ring @ values
        if values[2]:
            heard.append(step)
    assert heard == [2, 5, 8, 11]
    assert "After 2 steps, then after 5, 8, 11 and so on" in PATH


def test_unrolling_leaves_no_eigenvalue():
    ring = np.roll(np.eye(3), 1, axis=0)
    unrolled = np.kron(np.eye(STEPS, k=-1), ring)
    assert np.array_equal(np.tril(unrolled, -1), unrolled)  # all below the diagonal, so every eigenvalue is 0
    turning = max(np.linalg.eigvals(ring), key=lambda value: value.imag)
    assert f"1 and −{-turning.real:.1f} ± {turning.imag:.2f}i" in PATH


def test_routes_of_two_wires_miss_the_bend():
    matrix = np.array([[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [1, 1, 0, 0, 0], [1, -1, 0, 0, 0], [0, 0, 2, 1, 0]])
    signal = np.array([1, 2, 0, 0, 0])
    assert (matrix @ matrix)[4].tolist() == [3, 1, 0, 0, 0]
    assert (matrix @ matrix @ signal)[4] == 5
    assert (matrix @ np.maximum(matrix @ signal, 0))[4] == 6


def test_small_parts(polymers):
    assert says(polymers, "mixer(A, relay(-A))", HOLD).tolist() == [1] + [0] * 11
    assert says(polymers, "keeper(keeper(A))", TAP).tolist() == list(range(STEPS))
    late = np.r_[np.zeros(4), np.ones(8)]
    assert says(polymers, "switch(A, switch(B, ↩1st switch))", HOLD, late).tolist() == [1] * STEPS
    assert not says(polymers, "switch(A, switch(B, ↩1st switch))", late, HOLD).any()


def test_corrections_that_come_late_swing_every_six_steps(polymers):
    assert as_text(says(polymers, "mixer(A, -keeper(↩mixer))", HOLD)) in PATH
    turning = np.linalg.eigvals([[0, -1], [1, 1]])
    assert np.allclose(np.abs(turning), 1)
    assert np.allclose(np.abs(np.degrees(np.angle(turning))), 60)


def test_two_neurons_in_the_middle_do_the_job():
    whole = np.array([[1, 2, 0, 1], [2, 4, 0, 2], [0, 0, 3, 3], [1, 2, 3, 4]])
    out, into = np.array([[1, 0], [2, 0], [0, 1], [1, 1]]), np.array([[1, 2, 0, 1], [0, 0, 3, 3]])
    assert (out @ into == whole).all()
    assert np.count_nonzero(out) + np.count_nonzero(into) == 10
    assert np.count_nonzero(whole) == 12


def test_an_echo_and_a_rhythm(polymers):
    assert as_text(says(polymers, "mixer(A, mixer(B, ↩1st mixer))", TAP)[:4]) + " and so on: an echo" in PATH
    assert (
        as_text(says(polymers, "mixer(A, mixer(B, -↩1st mixer))", TAP)[:4]) + " and so on. The eigenvalues are i"
        in PATH
    )
    assert np.allclose(sorted(np.linalg.eigvals([[0, 1], [1, 0]])), [-1, 1])
    assert np.allclose(np.linalg.eigvals([[0, -1], [1, 0]]) ** 2, -1)


def test_loops_that_are_not_exact():
    assert [f"{strength**100:.2g}" for strength in (0.99, 1, 1.01)] == ["0.37", "1", "2.7"]


def test_parts_that_can_be_swapped(polymers):
    numbers = np.random.default_rng(0).normal(size=STEPS)
    behind, before = (says(polymers, name, numbers) for name in ("relay(keeper(A))", "keeper(relay(A))"))
    assert np.allclose(behind, before)
    assert np.allclose(behind[1:], np.cumsum(numbers)[:-1])


def test_the_menu_has_every_polymer_that_is_named():
    menu = (TOP / "research" / "eigenvectors" / "page" / "data.js").read_text()
    for name in ("mixer(A, mixer(B, ↩1st mixer))", "mixer(A, mixer(B, −↩1st mixer))", "mixer(A, relay(A))"):
        assert f'"name":"{name}"' in menu
    for name in ("mixer(A, relay(−A))", "mixer(A, −keeper(↩mixer))"):
        assert name in PATH
        assert f'"name":"{name}"' in menu


def test_two_ways_to_say_not(polymers):
    switch, mixer = "switch(on, A)", "mixer(-A, on)"
    for signal in (HOLD, NEVER):
        assert (says(polymers, switch, signal)[1:] == says(polymers, mixer, signal)[1:]).all()
    assert says(polymers, switch, 2 * HOLD)[-1] == 0
    assert says(polymers, mixer, 2 * HOLD)[-1] == -1


def test_a_change_detector_undoes_a_keeper(polymers):
    numbers = np.random.default_rng(1).normal(size=STEPS)
    pair = says(polymers, "mixer(keeper(A), -relay(the same keeper))", numbers)
    assert np.allclose(pair[1:], numbers[:-1])  # the signal of a step is heard within it, so one step here is z²

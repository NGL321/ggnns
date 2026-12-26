"""The same question with algebra instead of runs, for wirings without a switch: which of them can cancel this push?

The world and the polymer together are one linear system. A push z^t leaves no trace in what the world shows if this determinant
is 0:

    | z - M   b |        M  one step of both, as one matrix
    |   c     0 |        b  where the push comes in, and c  where the world is read

If it's 0 with random weights, it's 0 with all of them. So the wiring does it, and what's left is to find weights with which
nothing runs away (see calm.py). A push that grows like t also needs the slope of the determinant to be 0.

Without a world, the polymer is all by itself. Then A is the push, and its readout is what should stay at 0.
"""

import numpy as np

from research.control.worlds import BOTH, NONE, RAMP, STEADY, SWING_2, SWING_3, SWING_4, SWING_6
from research.weights.weighted import NEURONS

A, ON = NEURONS, NEURONS + 2
STATE = 2  # numbers in a world
TURNS = {
    NONE: [],
    STEADY: [1],
    RAMP: [1],
    SWING_2: [-1],
    SWING_3: [np.exp(2j * np.pi / 3)],
    SWING_4: [1j],
    SWING_6: [np.exp(1j * np.pi / 3)],
    BOTH: [1, 1j],
}
ZERO = 1e-9
TINY = 1e-20


def cancels(bench, world, push, seed=0):
    """For each polymer without a switch: does the push leave no trace, whatever the weights are?"""
    random = np.random.default_rng(seed)
    drawn = random.uniform(0.3, 1.5, bench.weights.shape) * random.choice([-1, 1], bench.weights.shape)
    weights = np.where(bench.wires, drawn, bench.weights)
    return np.array([_cancels(matrix, size, world, push) for matrix, size in zip(weights, bench.neurons)])


def _cancels(matrix, size, world, push):
    both, pushed, always, shown = joined(matrix, size, world)
    traces = [_determinant(both, pushed, shown, turn) for turn in TURNS[push]]
    if push == RAMP:  # the slope at 1, without any rounding: a tiny step in the direction of i
        traces.append(_determinant(both, pushed, shown, 1 + TINY * 1j).imag / TINY)
    if always.any():
        traces.append(_determinant(both, always, shown, 1))
    return all(abs(trace) < ZERO for trace in traces)


def joined(matrix, size, world):
    """One step of the world and the polymer as one matrix. Then where the push comes in, where the wires from "on" come in, and
    what should stay at 0."""
    readout = np.eye(size)[0]
    if world is None:
        return matrix[:size, :size], matrix[:size, A], matrix[:size, ON], readout
    both = np.zeros((STATE + size, STATE + size))
    both[:STATE, :STATE] = world.moves
    both[:STATE, STATE:] = np.outer(world.pushed, readout)
    both[STATE:, STATE:] = matrix[:size, :size]
    both[STATE:, :STATE] = np.outer(matrix[:size, A], world.shown)
    nothing = np.zeros(size)
    return both, np.r_[world.pushed, nothing], np.r_[np.zeros(STATE), matrix[:size, ON]], np.r_[world.shown, nothing]


def _determinant(both, enters, shown, turn):
    size = len(both)
    table = np.zeros((size + 1, size + 1), complex)
    table[:size, :size] = turn * np.eye(size) - both
    table[:size, size], table[size, :size] = enters, shown
    return np.linalg.det(table)

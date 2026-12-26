"""Undo the units: how large is every weight, compared with what's usual for its neurons?"""

import numpy as np

HALF = 0.6745  # half of all random weights of size 1 are smaller than this
ENOUGH = 500  # this many weights of a row or column are enough to tell what's usual there


def usual(weights, axis=None):
    """The size of the clutter. A few strong wires don't change the middle of all sizes."""
    return np.median(np.abs(weights), axis=axis) / HALF


def in_units_of_clutter(wires, rounds=3):
    """Divide each row and each column by its usual size, until both are 1.

    Nearly all weights are clutter. So what's usual in a row tells in which unit its neuron hears, and what's usual in
    a column in which unit its sender speaks.
    """
    some_rows, some_columns = (np.linspace(0, count - 1, min(count, ENOUGH)).astype(int) for count in wires.shape)
    broad, tall = wires[:, some_columns], wires[some_rows]
    column = np.ones(wires.shape[1], wires.dtype)
    for _ in range(rounds):
        row = usual(broad / column[some_columns], axis=1)
        column = usual(tall / row[some_rows, None], axis=0)
    return wires / row[:, None] / column

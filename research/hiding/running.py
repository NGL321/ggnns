"""Run a network given as one matrix, and compare what two of them say."""

import numpy as np

CLOSE = 0.1  # two answers count as the same if they differ by at most 10%


def run(wires, respond, heard):
    """What every neuron says, one step after another. All of them start at 0.

    wires    neurons × (neurons + 3)
    respond  from what the neurons hear to what they say
    heard    runs × steps × 3, from outside
    Gives a matrix of runs × neurons for each step.
    """
    between, outside = wires[:, : len(wires)].T, wires[:, len(wires) :].T
    values = np.zeros((len(heard), len(wires)), wires.dtype)
    for now in heard.astype(wires.dtype).transpose(1, 0, 2):
        values = respond(values @ between + now @ outside)
        yield values


def answers(wires, respond, heard, readout=0):
    """What the readout says, runs × steps."""
    return np.stack([values[:, readout] for values in run(wires, respond, heard)], axis=1)


def same(one, other):
    """Is the difference small, compared with the first? Both can hold several runs, which count together."""
    size = np.sqrt(np.mean(one**2, dtype=float))
    return bool(np.isfinite(other).all() and np.sqrt(np.mean((one - other) ** 2, dtype=float)) <= CLOSE * size)

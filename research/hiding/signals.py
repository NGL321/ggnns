"""Random signals: A and B are on or off for a few steps at a time, and the push is always on."""

import numpy as np


def on_and_off(draw, steps, shortest=2):
    """One signal. It changes after 2 steps or more, 4 on average."""
    lengths = shortest + draw.geometric(1 / 3, size=steps) - 1
    states = (np.arange(steps) + draw.integers(2)) % 2
    return np.repeat(states, lengths)[:steps].astype(float)


def signals(draw, runs, steps):
    """runs × steps × (A, B, push)"""
    pairs = [[on_and_off(draw, steps), on_and_off(draw, steps), np.ones(steps)] for _ in range(runs)]
    return np.array(pairs).transpose(0, 2, 1)

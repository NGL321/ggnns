"""Whether the values inside a polymer grow by some factor again and again, instead of by some amount."""

from itertools import product

import numpy as np

from research.given import STRONG, weights
from research.packed import NEURONS

STEPS = 120
MOST = 1e200


def explodes(polymers, as_weight=False, seed=3, block=500):
    """True where the largest value grows more than thirtyfold between step 60 and step 120, over many histories.

    A value that grows like a power of time gets at most 2 ** 4 times as large in polymers of this size.
    """
    signals = _histories(np.random.default_rng(seed))
    blocks = [polymers[start : start + block] for start in range(0, len(polymers), block)]
    largest = np.concatenate([_largest(some, signals, as_weight) for some in blocks])
    return largest[:, 1] > 30 * np.maximum(largest[:, 0], 1)


def _histories(random):
    """[history, step, (A, B, on)]: every short pattern repeated, random ones, and ones that hold a signal for a while."""
    repeated = [np.resize(pattern, STEPS) for size in range(1, 5) for pattern in product(range(4), repeat=size)]
    tossed = list(random.integers(0, 4, (120, STEPS)))
    held = [np.repeat(random.integers(0, 4, STEPS), random.integers(1, 20, STEPS))[:STEPS] for _ in range(120)]
    settings = np.array(repeated + tossed + held)
    return np.stack([settings & 1, settings >> 1, np.ones_like(settings)], axis=-1).astype(float)


def _largest(polymers, signals, as_weight):
    """[polymer, half]: the largest value in any history, after half of the steps and after all of them."""
    wires, is_switch = np.zeros((len(polymers), NEURONS + 3, NEURONS)), np.zeros((len(polymers), 1, NEURONS), bool)
    for number, polymer in enumerate(polymers):
        matrix, switches = weights(polymer)
        size = len(switches)
        wires[number, :size, :size] = matrix[:, :size].T
        wires[number, NEURONS:, :size] = matrix[:, size:].T
        is_switch[number, 0, :size] = switches
    controls = (wires == -STRONG) & (not as_weight)
    wires[controls] = 0
    heard, largest = np.zeros((len(polymers), len(signals), NEURONS + 3)), []
    most = np.zeros(len(polymers))
    for step in range(STEPS):
        heard[:, :, NEURONS:] = signals[:, step]
        shut = (heard > 0).astype(float) @ controls.astype(float) > 0
        values = heard @ wires
        heard[:, :, :NEURONS] = np.where(is_switch & (shut | (values < 0)), 0, values).clip(-MOST, MOST)
        most = np.maximum(most, np.abs(heard[:, :, :NEURONS]).max(axis=(1, 2)))
        if step + 1 in (STEPS // 2, STEPS):
            largest.append(most)
    return np.stack(largest, axis=1)

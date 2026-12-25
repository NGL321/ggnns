"""Whether the values inside a polymer grow by some factor again and again, instead of by some amount."""

from itertools import product

import numpy as np

from research.given import weights

STEPS = 120
MOST = 1e200


def explodes(polymers, seed=3, block=500):
    """True where the largest value grows more than thirtyfold between step 60 and step 120, over many histories.

    A value that grows like a power of time gets at most 2 ** 4 times as large in polymers of this size.
    """
    signals = _histories(np.random.default_rng(seed))
    largest = np.concatenate(
        [_largest(polymers[start : start + block], signals) for start in range(0, len(polymers), block)]
    )
    return largest[:, 1] > 30 * np.maximum(largest[:, 0], 1)


def _histories(random):
    """[history, step, (A, B, on)]: every short pattern repeated, random ones, and ones that hold a signal for a while."""
    repeated = [np.resize(pattern, STEPS) for size in range(1, 5) for pattern in product(range(4), repeat=size)]
    tossed = list(random.integers(0, 4, (120, STEPS)))
    held = [np.repeat(random.integers(0, 4, STEPS), random.integers(1, 20, STEPS))[:STEPS] for _ in range(120)]
    settings = np.array(repeated + tossed + held)
    return np.stack([settings & 1, settings >> 1, np.ones_like(settings)], axis=-1).astype(float)


def _largest(polymers, signals):
    neurons = 6
    inner, outer = np.zeros((len(polymers), neurons, neurons)), np.zeros((len(polymers), 3, neurons))
    switches = np.zeros((len(polymers), 1, neurons), bool)
    for number, polymer in enumerate(polymers):
        matrix, is_switch = weights(polymer)
        size = len(is_switch)
        inner[number, :size, :size] = matrix[:, :size].T
        outer[number, :, :size] = matrix[:, size:].T
        switches[number, 0, :size] = is_switch
    values, largest = np.zeros((len(polymers), len(signals), neurons)), []
    most = np.zeros(len(polymers))
    for step in range(STEPS):
        values = values @ inner + signals[:, step] @ outer
        values = np.where(switches, np.maximum(values, 0), values).clip(-MOST, MOST)
        most = np.maximum(most, np.abs(values).max(axis=(1, 2)))
        if step + 1 in (STEPS // 2, STEPS):
            largest.append(most)
    return np.stack(largest, axis=1)

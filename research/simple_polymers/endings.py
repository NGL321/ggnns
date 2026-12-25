"""How a signal ends."""

import numpy as np

WINDOW = 24  # a whole number of turns for every rhythm that comes up here


def ending(signal):
    """For every row: zero, level (it stays the same), growth, or rhythm (anything else)."""
    late, before = np.abs(signal[:, -WINDOW:]), np.abs(signal[:, -2 * WINDOW : -WINDOW])
    size = late.max(axis=1)
    result = np.full(len(signal), "rhythm", object)
    result[np.ptp(signal[:, -WINDOW:], axis=1) < 1e-6 * np.maximum(1, size)] = "level"
    result[size > 1.05 * before.max(axis=1) + 1e-9] = "growth"
    result[size < 1e-6] = "zero"
    return result

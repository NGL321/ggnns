"""Give equal things equal numbers."""

import numpy as np


def number_groups(keys):
    """One number per key: the same number for equal keys, counting up from 0 as new keys appear."""
    numbers = {}
    return np.array([numbers.setdefault(key, len(numbers)) for key in keys])

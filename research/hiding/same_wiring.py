"""Do two small networks have the same wires, if the order of their neurons doesn't count?"""

from itertools import permutations, product

import numpy as np


def same_wiring(one, other, flips=False):
    """The readout comes first in both.

    flips  True if a neuron may also say the opposite, as long as everyone who listens to it knows. For a straight
           neuron that makes no difference
    """
    if one.shape != other.shape:
        return False
    neurons = len(one)
    signs = [np.array([1, *rest]) for rest in product(*[(1, -1) if flips else (1,)] * (neurons - 1))]
    for rest in permutations(range(1, neurons)):
        order = [0, *rest]
        moved = other[np.ix_(order, [*order, *range(neurons, other.shape[1])])]
        if (np.abs(moved) != np.abs(one)).any():
            continue
        if any((_flipped(moved, sign) == one).all() for sign in signs):
            return True
    return False


def _flipped(wires, sign):
    outside = np.ones(wires.shape[1] - len(sign), int)
    return wires * sign[:, None] * np.append(sign, outside)

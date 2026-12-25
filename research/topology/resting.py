"""Where a polymer can rest, over the plane of all held signals A and B."""

from dataclasses import dataclass
from itertools import product

import numpy as np

from research.given import weights


@dataclass
class Resting:
    """number   how many resting states there are at each pair of signals
    index      the sum of their signs. It is the same everywhere unless something can slide or escape
    flat       whether some of them could slide without any push
    """

    number: np.ndarray
    index: np.ndarray
    flat: bool


def pairs_of_signals(count=240, seed=5):
    """Random pairs between -2 and 2, so that none sits right on a border."""
    return np.random.default_rng(seed).uniform(-2, 2, (count, 2))


def resting(polymer, pairs):
    """Try every combination of open and closed switches, and keep the resting states that agree with it."""
    matrix, switches = weights(polymer)
    neurons = len(switches)
    inner, outer = matrix[:, :neurons], matrix[:, neurons:] @ np.column_stack([pairs, np.ones(len(pairs))]).T
    places = np.flatnonzero(switches)
    found = Resting(np.zeros(len(pairs), int), np.zeros(len(pairs), int), False)
    earlier = []
    for combination in product((True, False), repeat=len(places)):
        passes = np.ones(neurons)
        passes[places] = combination
        equation = np.eye(neurons) - passes[:, None] * inner
        sign = np.sign(round(np.linalg.det(equation)))
        if not sign:
            found.flat = True
            continue
        states = np.linalg.solve(equation, passes[:, None] * outer)
        heard = inner @ states + outer
        fits = np.ones(len(pairs), bool)
        for place, is_open in zip(places, combination):
            fits &= heard[place] > -1e-7 if is_open else heard[place] < 1e-7
        for others, those in earlier:  # the same state can agree with two combinations, right at a border
            fits &= ~(those & (np.abs(states - others).max(axis=0) < 1e-6))
        earlier.append((states, fits.copy()))
        found.number += fits
        found.index += fits * int(sign)
    return found

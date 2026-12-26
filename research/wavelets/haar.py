"""The transform of Haar, built from relays and mixers and run step by step."""

import numpy as np


def delayed(signal, steps):
    """A chain of relays."""
    return np.concatenate([np.zeros(steps), signal[: len(signal) - steps]])


def split(signal, steps):
    """mixer(A, relay(A)) and mixer(A, -relay(A)), with as many relays as there are steps. A mixer takes one step, too."""
    late = delayed(signal, steps)
    return delayed(signal + late, 1), delayed(signal - late, 1)


def join(sums, differences):
    """A mixer that halves what it hears."""
    return delayed((sums + differences) / 2, 1)


def analyze(signal, levels):
    """[differences over 1, 2, 4, ... steps], and the sums that are left. Everything arrives later at each level."""
    details = []
    for level in range(levels):
        signal, difference = split(signal, 2**level)
        details.append(difference)
    return details, signal


def rebuild(details, signal):
    """The inverse. Differences of the first levels have to wait for the others."""
    for level in reversed(range(len(details))):
        wait = 2 * (len(details) - 1 - level)
        signal = join(signal, delayed(details[level], wait))
    return signal


def basis(size):
    """Haar's wavelets as rows of length 1, the coarsest first. size is a power of two."""
    if size == 1:
        return np.ones((1, 1))
    half = basis(size // 2)
    return np.vstack([np.kron(half, [1, 1]), np.kron(np.eye(size // 2), [1, -1])]) / np.sqrt(2)


def levels_of(size):
    """For each row of the basis, how many neurons it covers. 0 stands for the sum of all."""
    return np.array([0] + [size // 2**level for level in range(int(np.log2(size))) for _ in range(2**level)])

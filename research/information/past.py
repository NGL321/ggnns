"""Which part of the past matters most: the latest signals, all of them alike, or the first ones."""

import numpy as np

LATEST, ALIKE, FIRST = "the latest", "all alike", "the first"


def most_important(flips):
    """For every polymer, from how often a flip of one signal changes the readout: [polymer, signal, steps back].

    Compares the strongest of the first four of 20 signals with the strongest of the last six. It takes a factor of
    two to call one of them more important. None if no signal matters.
    """
    strongest = flips.max(axis=1)
    late, early = strongest[:, :6].max(axis=1), strongest[:, -4:].max(axis=1)
    some = np.maximum(late, early) > 0
    result = np.where(early > 2 * late, FIRST, np.where(early < late / 2, LATEST, ALIKE)).astype(object)
    result[~some] = None
    return result

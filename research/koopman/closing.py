"""Whether a polymer becomes linear: does the search end, however long the words are?"""

from dataclasses import dataclass

import numpy as np

from research.koopman.smallest_linear import READOUT, smallest_linear

QUICK = (60, 100)  # steps of the test words
CAREFUL = (60, 100, 128)
SURE = 5  # every table that keeps growing has passed this size long before 60 steps
NEAR = 2
MARGIN = 10  # a careful search that gets this far past the quick ones has no end


@dataclass
class Closing:
    """size       of the smallest linear system. 0 if nothing is ever said, -1 if there's no end to it
    by_length  how large the table of pasts and futures has to be if both have at most 0, 1, 2 or 3 steps
    grew       [search, polymer]: the sizes that the two quick searches reached
    """

    size: np.ndarray
    by_length: np.ndarray
    grew: np.ndarray


def closing(polymers, watched=None, as_weight=False):
    """Two quick searches with different words settle most cases: they agree on a small size, or they are far apart.

    A size that keeps growing can be the same twice by chance, and a search can miss a rare word. So all others are
    searched again with ten times as many words, and only count if three such searches agree.
    """
    watched = np.full(len(polymers), READOUT) if watched is None else np.asarray(watched)
    quick = [smallest_linear(polymers, length, watched, as_weight, seed=seed) for seed, length in enumerate(QUICK)]
    grew = np.array([found.size for found in quick])
    size = np.where((grew[0] == grew[1]) & (grew[0] >= 0), grew[0], -1)
    close = (grew.min(axis=0) >= 0) & (np.abs(grew[0] - grew[1]) <= NEAR) & (grew.max(axis=0) > SURE)
    left = np.flatnonzero(close)
    if len(left):
        some, most = [polymers[place] for place in left], grew.max(axis=0)[left] + MARGIN
        again = np.array(
            [
                smallest_linear(some, length, watched[left], as_weight, 1500, 300, 10 + seed, most).size
                for seed, length in enumerate(CAREFUL)
            ]
        )
        size[left] = np.where((again == again[0]).all(axis=0), again[0], -1)
    return Closing(size, np.maximum(quick[0].by_length, quick[1].by_length), grew)

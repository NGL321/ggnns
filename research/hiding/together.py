"""Find groups of neurons that show up together."""

import numpy as np
from scipy.sparse import csr_array

LEAST = 4  # a group has to show up at least this often
SURE = 0.9  # a member is there at least this often when the others are
CLEAR = 4  # two neurons have to be together this many standard deviations more often than by chance


def groups(there):
    """Groups of three or more, each as an array of neurons. No two of them share more than half of their members.

    there  neurons × occasions: who was there on which occasion
    """
    list_of, found = _Lists(there), {}
    seen = np.zeros((len(there), len(there)), bool)
    for one, other in _pairs(there):
        if seen[one, other]:
            continue
        seen[one, other] = True
        group, times = _around(list_of, one, other)
        if len(group) > 2 and times >= LEAST:
            seen[np.ix_(group, group)] = True
            found[tuple(group)] = times
    return _different(sorted(found, key=lambda group: -found[group] * len(group)), len(there))


class _Lists:
    """On which occasions was a neuron there, and who was there on an occasion?"""

    def __init__(self, there):
        self.occasions = [np.flatnonzero(row) for row in there]
        self.neurons = [np.flatnonzero(column) for column in there.T]

    def how_often(self, occasions):
        """How often each neuron was there."""
        return np.bincount(np.concatenate([self.neurons[one] for one in occasions]), minlength=len(self.occasions))

    def how_many(self, group):
        """How many of the group were there on each occasion."""
        return np.bincount(np.concatenate([self.occasions[one] for one in group]), minlength=len(self.neurons))


def _pairs(there):
    """Pairs that are together more often than by chance, the clearest first."""
    number = csr_array(there, dtype=np.float32)
    together, often = (number @ number.T).toarray(), there.sum(axis=1)
    chance = np.outer(often, often) / there.shape[1]
    clear = np.triu((together - chance) / np.sqrt(chance + 1), 1)
    pairs = np.argwhere((clear > CLEAR) & (together >= LEAST))
    return pairs[np.argsort(-clear[pairs[:, 0], pairs[:, 1]])]


def _around(list_of, one, other):
    """Who else is there whenever these two are, and how often? A third one makes sure that it's no coincidence."""
    both = _common(list_of.occasions[one], list_of.occasions[other])
    others = list_of.how_often(both)
    others[[one, other]] = 0
    occasions = _common(both, list_of.occasions[others.argmax()])
    for _ in range(2):
        if len(occasions) < LEAST - 1:
            return (), 0
        group = np.flatnonzero(list_of.how_often(occasions) >= SURE * len(occasions))
        if len(group) < 3:
            return (), 0
        occasions = np.flatnonzero(list_of.how_many(group) >= len(group) - 1)
    return group, len(occasions)


def _common(some, others):
    return np.intersect1d(some, others, assume_unique=True)


def _different(candidates, neurons):
    """Leave out groups that share more than half with a better one."""
    kept, members = [], np.zeros((neurons, len(candidates)), np.float32)
    for group in candidates:
        shares = members[list(group), : len(kept)].sum(axis=0)
        sizes = np.minimum(len(group), members[:, : len(kept)].sum(axis=0))
        if (shares <= sizes / 2).all():
            members[list(group), len(kept)] = 1
            kept.append(np.array(group))
    return kept

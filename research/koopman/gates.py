"""Whether what decides each gate has a limited memory."""

from collections import defaultdict

import numpy as np

from research.given import weights
from research.koopman.closing import closing
from research.koopman.smallest_linear import NOT_SHUT


def limited_memories(polymers):
    """For every polymer, one answer for each of its switches: can a machine with a fixed number of states tell when
    it's open?

    A record of yes and no comes from such a machine exactly if its own table of pasts and futures has a finite rank.
    When what a gate hears is exactly 0, open and closed are the same. So a gate counts as limited if either record is:
    when it lets something through, or when it isn't held shut.
    """
    gates = [
        (number, int(neuron), place)
        for number, polymer in enumerate(polymers)
        for place, neuron in enumerate(np.flatnonzero(weights(polymer)[1]))
    ]
    some = [polymers[number] for number, _, _ in gates]
    limited = closing(some, [neuron for _, neuron, _ in gates]).size >= 0
    left = np.flatnonzero(~limited)
    if len(left):
        limited[left] = closing([some[gate] for gate in left], [NOT_SHUT + gates[gate][2] for gate in left]).size >= 0
    answers = defaultdict(list)
    for (number, _, _), answer in zip(gates, limited.tolist()):
        answers[number].append(answer)
    return [answers[number] for number in range(len(polymers))]

"""Turn one dial, and note where the behavior changes."""

import numpy as np

from research.weights.dials import count_dials, dial_wires
from research.weights.lasting import lasting
from research.weights.long_run import long_run

PER_DOUBLING = 24
STRENGTHS = 2.0 ** ((np.arange(-2 * PER_DOUBLING, 2 * PER_DOUBLING) + 0.5) / PER_DOUBLING)  # from 1/4 to 4, but never 1


def with_one_dial(bench):
    """Places of the polymers that have exactly one dial, and the wire (listener, source) that carries it."""
    places = [place for place in np.flatnonzero(count_dials(bench) == 1) if dial_wires(bench, place)]
    return np.array(places), np.array([dial_wires(bench, place)[0] for place in places])


def turned(bench, wires, strength):
    """Every polymer with its dial at this strength. The sign stays as it is."""
    changed = bench.weights.copy()
    changed[np.arange(len(bench)), wires[:, 0], wires[:, 1]] *= strength
    return bench.with_weights(changed)


def sweep(bench, wires, strengths=STRENGTHS, say=lambda text: None):
    """[strength, polymer, 5]: what's left of a tap, and what it ends up doing for each setting, as numbers."""
    found = []
    for strength in strengths:
        some = turned(bench, wires, strength)
        names, labels = np.unique(lasting(some), return_inverse=True)
        codes = np.array(["gone fades keeps grows explodes".split().index(name) for name in names])[labels]
        found.append(np.column_stack([codes, long_run(some).ends]))
        say(f"{strength:.2f}")
    return np.array(found)


def walls(found):
    """[strength step, polymer]: True where something changes from one strength to the next."""
    return (found[1:] != found[:-1]).any(axis=2)

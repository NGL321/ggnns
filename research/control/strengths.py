"""The weights of a polymer, wire by wire. That's how the tables and the page write them."""

import numpy as np

from research.weights.weighted import NEURONS, weighted

SIGNALS = {"A": NEURONS, "B": NEURONS + 1, "on": NEURONS + 2}


def strengths(polymer, bench, place):
    """The weight of every wire, in the order of `polymer.wires`. A control has none, so it gets 0."""
    return [float(bench.weights[place][spot]) if spot else 0.0 for spot in _spots(polymer)]


def with_strengths(polymers, weights):
    """The other way around: polymers with these weights for their wires."""
    bench = weighted(polymers)
    changed = bench.weights.copy()
    for place, (polymer, some) in enumerate(zip(polymers, weights)):
        for spot, weight in zip(_spots(polymer), some):
            if spot:
                changed[place][spot] = weight
    return bench.with_weights(changed)


def _spots(polymer):
    """Where each wire is in the matrix, as (row, column). None for a control."""
    firsts = np.cumsum([0] + [2 if kind == "turner" else 1 for kind in polymer.kinds])
    return [
        None
        if does == "control"
        else (firsts[listener], SIGNALS[source] if source in SIGNALS else firsts[source[0]] + source[1])
        for source, listener, does in polymer.wires
    ]

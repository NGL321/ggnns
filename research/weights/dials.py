"""How many combinations of weights matter.

Take one neuron. Double everything that it hears, and let everyone who hears it listen half as hard. Its own numbers are
twice as large now, but nobody else notices. So every neuron comes with a choice of units, and only what's left after all
these choices can matter. That's as many numbers as there are holes in the graph, if A, B and the push count as one place.

A control has no strength, but the level at which it closes its switch is in the units of whoever sends it. So a control that
comes from a monomer brings one more number that matters.
"""

from dataclasses import replace

import numpy as np

from research.weights.weighted import NEURONS


def count_dials(bench):
    """For each polymer: wires with a strength, minus one choice of units for each neuron. The inside of a keeper or a turner
    is fixed, so it doesn't count."""
    second_sides = (bench.inside.sum(axis=(1, 2)) - np.einsum("pii->p", bench.inside[:, :, :NEURONS].astype(int))) // 2
    return bench.wires.sum(axis=(1, 2)) - (bench.neurons - second_sides)


def count_levels(bench):
    """For each polymer: controls that come from a monomer. A and B are on or off, so it makes no difference where their level is."""
    return np.isfinite(bench.closes[:, :, :NEURONS]).sum(axis=(1, 2))


def dial_wires(bench, place):
    """For one polymer: wires (listener, source) whose strength can stand for everything that matters. All others can be 1.

    The others form a tree that leads from the signals to every neuron. None if some neuron can't be reached.
    """
    size, wires = bench.neurons[place], bench.wires[place]
    tree = _tree(bench, place)
    if tree is None:
        return None
    free = []
    for listener in range(size):
        free += [
            (listener, int(source)) for source in np.flatnonzero(wires[listener]) if (listener, int(source)) not in tree
        ]
    return free


def _tree(bench, place):
    """Wires (listener, source) that lead from the signals to every neuron, nearest first, or None if one can't be reached."""
    size, wires, inside = bench.neurons[place], bench.wires[place], bench.inside[place]
    line = [NEURONS, NEURONS + 1, NEURONS + 2]
    reached, tree = set(line), []
    for source in line:
        for listener in range(size):
            if listener not in reached and (wires[listener, source] or inside[listener, source]):
                reached.add(listener)
                line.append(listener)
                tree.append((listener, source))
    return tree if len(reached) == size + 3 else None


def only_dials(bench, place):
    """One polymer in such units that every wire of the tree has a strength of 1 or -1, and the unit of its readout. All that
    was special about its weights sits in the dials now, and in the levels of its controls."""
    units = np.ones(NEURONS)
    for listener, source in _tree(bench, place):
        sent = units[source] if source < NEURONS else 1
        units[listener] = sent / abs(bench.weights[place, listener, source])
    changed, first = _in_units(bench.some([place]), units[None])
    return changed, first[0]


def in_other_units(bench, random):
    """The same polymers with other units for every neuron. The readout only gets larger or smaller by a factor."""
    return _in_units(bench, np.exp(random.uniform(-1, 1, bench.switches.shape)))


def _in_units(bench, units):
    sent = np.concatenate([units, np.ones((len(bench), 3))], axis=1)
    changed = replace(
        bench, weights=bench.weights * units[:, :, None] / sent[:, None, :], closes=bench.closes * sent[:, None, :]
    )
    return changed, units[:, 0]

"""How many combinations of weights matter.

Take one neuron. Double everything that it hears, and let everyone who hears it listen half as hard. Its own numbers are
twice as large now, but nobody else notices. So every neuron comes with a choice of units, and only what's left after all
these choices can matter. That's as many numbers as there are holes in the graph, if A, B and the push count as one place.

A control has no strength, but the level at which it closes its switch is in the units of whoever sends it.
"""

from dataclasses import replace

import numpy as np

from research.weights.weighted import NEURONS


def count_dials(bench):
    """For each polymer: wires with a strength, minus one choice of units for each neuron. The inside of a keeper or a turner
    is fixed, so it doesn't count."""
    second_sides = (bench.inside.sum(axis=(1, 2)) - np.einsum("pii->p", bench.inside[:, :, :NEURONS].astype(int))) // 2
    return bench.wires.sum(axis=(1, 2)) - (bench.neurons - second_sides)


def dial_wires(bench, place):
    """For one polymer: wires (listener, source) whose strength can stand for everything that matters. All others can be 1.

    The others form a tree that leads from the signals to every neuron. None if some neuron can't be reached.
    """
    size, wires, inside = bench.neurons[place], bench.wires[place], bench.inside[place]
    reached, free = {NEURONS, NEURONS + 1, NEURONS + 2}, []
    line = sorted(reached)
    used = set()
    for source in line:
        for listener in range(size):
            if listener not in reached and (wires[listener, source] or inside[listener, source]):
                reached.add(listener)
                line.append(listener)
                used.add((listener, source))
    if len(reached) < size + 3:
        return None
    for listener in range(size):
        free += [(listener, int(source)) for source in np.flatnonzero(wires[listener]) if (listener, int(source)) not in used]
    return free


def in_other_units(bench, random):
    """The same polymers with other units for every neuron. The readout only gets larger or smaller by a factor."""
    units = np.exp(random.uniform(-1, 1, bench.switches.shape))
    sent = np.concatenate([units, np.ones((len(bench), 3))], axis=1)
    changed = replace(bench, weights=bench.weights * units[:, :, None] / sent[:, None, :], closes=bench.closes * sent[:, None, :])
    return changed, units[:, 0]

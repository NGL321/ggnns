"""Turn two dials at once, and see what a polymer ends up doing while a setting is held."""

import numpy as np

from research.weights.dials import count_dials, dial_wires
from research.weights.long_run import CHAOS, GROWS, REST, RHYTHM, RUNS_AWAY, UNCLEAR, long_run

RESTS, WANDERS, ESCAPES, UNKNOWN = 1, 0, -1, -2  # any other number on a map is the length of a rhythm
REACH = 2.4
SETTINGS = ("nothing", "A", "B", "A and B")


def with_two_dials(bench):
    return [place for place in np.flatnonzero(count_dials(bench) == 2) if dial_wires(bench, place)]


def strengths(size, reach=REACH):
    """From -reach to reach, in the middle of each square of the map."""
    return (np.arange(size) + 0.5) / size * 2 * reach - reach


def maps(bench, places, size, reach=REACH):
    """[polymer, setting, second dial, first dial]: the length of the rhythm, or one of the names above."""
    values = strengths(size, reach)
    second, first = np.meshgrid(values, values, indexing="ij")
    some = bench.some(np.repeat(places, size * size))
    changed = some.weights.copy()
    for number, place in enumerate(places):
        rows = np.arange(size * size) + number * size * size
        for (listener, source), value in zip(dial_wires(bench, place), (first, second)):
            changed[rows, listener, source] = value.ravel()
    found = long_run(some.with_weights(changed))
    names = np.select(
        [
            found.ends == REST,
            found.ends == RHYTHM,
            found.ends == CHAOS,
            np.isin(found.ends, (GROWS, RUNS_AWAY)),
            found.ends == UNCLEAR,
        ],
        [RESTS, found.lengths, WANDERS, ESCAPES, UNKNOWN],
    )
    return names.reshape(len(places), size, size, len(SETTINGS)).transpose(0, 3, 1, 2)

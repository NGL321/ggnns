"""python -m research.hiding.write_disguise: turn every straight part, and look for the coordinates with the simplest wires.

Takes about two minutes.
"""

from functools import partial
from multiprocessing import Pool

import numpy as np

from research.hiding.csv_table import write
from research.hiding.meaning import as_key, by_meaning, echo
from research.hiding.parts import straight
from research.hiding.same_wiring import same_wiring
from research.hiding.sparsest import sparsest
from research.hiding.turning import turn

NEAR = 0.02  # a weight this close to a whole number is one


def one(alike, job):
    part, seed = job
    draw = np.random.default_rng(seed)
    turned = turn(part, draw)
    group = alike[as_key(echo(turned.wires, turned.readout))]
    return {
        "part": part.name,
        "wires": np.count_nonzero(part.wires),
        "by rounding": _by_rounding(part, turned),
        "simplest view": _compare(part, sparsest(turned, draw)),
        "name from what it does": group[0].name,
        "parts that do the same": len(group),
        "it's one of them": any(other.name == part.name for other in group),
    }


def _by_rounding(part, turned):
    """Is every wire still there if all weights are rounded? The readout is the neuron that's closest to it."""
    nearest = np.abs(turned.readout).argmax()
    order = [nearest, *(place for place in range(part.neurons) if place != nearest)]
    rounded = np.rint(turned.wires[np.ix_(order, [*order, *range(part.neurons, turned.wires.shape[1])])])
    return same_wiring(part.wires.astype(int), rounded.astype(int), flips=True)


def _compare(part, wires):
    whole = np.rint(wires)
    if np.abs(wires - whole).max() < NEAR and same_wiring(part.wires.astype(int), whole.astype(int), flips=True):
        return "the same wires"
    more = np.abs(wires).sum() - np.abs(part.wires).sum()
    return "simpler wires" if more < -NEAR else "other wires, as simple" if more < NEAR else "missed"


def main():
    parts, draw = straight(), np.random.default_rng(0)
    with Pool() as pool:
        jobs = [(part, draw.integers(2**32)) for part in parts]
        write("disguise", pool.map(partial(one, by_meaning(parts)), jobs, chunksize=20))


if __name__ == "__main__":
    main()

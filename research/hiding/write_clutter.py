"""python -m research.hiding.write_clutter: hide parts in clutter, more and more of it, and look for them.

Takes about 20 minutes on two cores, most of it for the largest networks.
"""

from multiprocessing import Pool

import numpy as np

from research.hiding.clutter import hide_in_clutter
from research.hiding.csv_table import write
from research.hiding.cut import by_size, cut
from research.hiding.kinds import kinds, some
from research.hiding.running import answers, same
from research.hiding.signals import signals
from research.hiding.units import in_units_of_clutter

CLUTTER = 0.5 / 2 ** (np.arange(19) / 2)  # compared with a wire of the part
NEURONS = {30: 200, 100: 200, 300: 200, 1000: 100, 3000: 12}  # and how many parts of each kind are hidden
RUNS, STEPS = 3, 50


def one(job):
    """Works, found, found by size alone, and proven, for every level of clutter."""
    part, neurons, seed = job
    draw = np.random.default_rng(seed)
    hidden, heard = hide_in_clutter(part, neurons, draw), signals(draw, RUNS, STEPS)
    alone, results = answers(part.wires, part.respond, heard), []
    for clutter in CLUTTER:
        wires = hidden.wires(clutter)
        seen = hidden.in_its_own_units(wires)
        found = cut(in_units_of_clutter(seen))
        large, small = (answers(network, part.respond, heard) for network in (wires, found.out_of(wires)))
        results.append([same(alone, large), _is(part, found), _is(part, by_size(seen)), same(large, small)])
    return results


def _is(part, found):
    """The part has the first places in the large network, in the same order."""
    return np.array_equal(found.neurons, np.arange(part.neurons)) and np.array_equal(found.wires, part.wires)


def main():
    draw, rows = np.random.default_rng(0), []
    with Pool() as pool:
        for neurons, count in NEURONS.items():
            for kind, parts in kinds().items():
                jobs = [(part, neurons, draw.integers(2**32)) for part in some(parts, count, draw)]
                results = np.array(pool.map(one, jobs, chunksize=1))
                works, found, by_size_alone, proven = results.transpose(2, 0, 1)
                for level, clutter in enumerate(CLUTTER):
                    rows.append(
                        {
                            "kind": kind,
                            "neurons": neurons,
                            "clutter": round(clutter, 5),
                            "parts": count,
                            "works": works[:, level].sum(),
                            "found": found[:, level].sum(),
                            "found by size alone": by_size_alone[:, level].sum(),
                            "proven": proven[:, level].sum(),
                            "works but not found": (works & ~found)[:, level].sum(),
                            "found but not proven": (found & ~proven)[:, level].sum(),
                        }
                    )
                print(neurons, kind, flush=True)
                write("clutter", rows)


if __name__ == "__main__":
    main()

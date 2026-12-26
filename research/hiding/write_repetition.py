"""python -m research.hiding.write_repetition: roll parts out into layers, and try to fold them again.

Takes about a quarter of an hour.
"""

from multiprocessing import Pool

import numpy as np

from research.hiding.csv_table import write
from research.hiding.cut import by_size
from research.hiding.kinds import kinds, some
from research.hiding.line_up import line_up
from research.hiding.repetition import roll_out
from research.hiding.running import answers, same
from research.hiding.same_wiring import same_wiring
from research.hiding.signals import signals

CLUTTER = 1 / 2 ** (np.arange(1, 15) / 2)
COPIES = (2, 4, 8, 16, 32, 64)
NEURONS = 16  # in each layer
PARTS, RUNS = 60, 100


def one(job):
    """Works, found, proven, and the share of all weight that one layer explains, for every level of clutter."""
    parts, seed = job
    draw = np.random.default_rng(seed)
    part, results = parts[-1], []
    for clutter in CLUTTER:
        deep, heard = roll_out(parts, NEURONS, clutter, draw), signals(draw, RUNS, len(parts))
        large = deep.answers(heard)
        folded = line_up(deep.layers, draw)
        readout = int(np.flatnonzero(folded.places[-1] == deep.readout)[0])
        found = by_size(folded.average, readout)
        loop, alone = (
            answers(wires, part.respond, heard)[:, -1] for wires in (found.out_of(folded.average), part.wires)
        )
        right = same_wiring(part.wires.astype(int), found.wires.astype(int))
        results.append([same(alone, large), right, same(large, loop), folded.shared])
    return results


def main():
    draw, rows = np.random.default_rng(0), []
    with Pool() as pool:
        for copies in COPIES:
            for kind, parts in kinds().items():
                for repeats in (True, False):  # the same part in every layer, or another one in each
                    chosen = [
                        some(parts, 1 if repeats else copies, draw) * (copies if repeats else 1) for _ in range(PARTS)
                    ]
                    jobs = [(layers, draw.integers(2**32)) for layers in chosen]
                    works, found, proven, shared = np.array(pool.map(one, jobs, chunksize=1)).transpose(2, 0, 1)
                    for level, clutter in enumerate(CLUTTER):
                        rows.append(
                            {
                                "kind": kind,
                                "layers": "all the same" if repeats else "all different",
                                "copies": copies,
                                "clutter": round(clutter, 5),
                                "parts": PARTS,
                                "works": int(works[:, level].sum()) if repeats else "",
                                "found": int(found[:, level].sum()) if repeats else "",
                                "proven": int(proven[:, level].sum()),
                                "works but not found": int((works * (1 - found))[:, level].sum()) if repeats else "",
                                "shared": round(shared[:, level].mean(), 3),
                            }
                        )
            print(copies, flush=True)
            write("repetition", rows)


if __name__ == "__main__":
    main()

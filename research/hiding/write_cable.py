"""python -m research.hiding.write_cable: let many neurons talk through thinner and thinner cables.

Takes about half a minute.
"""

from multiprocessing import Pool

import numpy as np

from research.hiding.at_work import at_work
from research.hiding.cable import parts_behind, through_a_cable
from research.hiding.crowd import busy_signals, crowd
from research.hiding.csv_table import write
from research.hiding.write_sharing import STEPS, TOO_MANY, WRONG

NEURONS, NETWORKS = 1000, 4
WIRES = (25, 50, 100, 200, 400, 600, 800, 1000)
BUSY = 3  # parts that hear something at the same time, on average


def one(job):
    wires, seed = job
    draw = np.random.default_rng(seed)
    many = crowd(NEURONS, draw)
    between = through_a_cable(many, wires, draw)
    heard = busy_signals(len(many.parts), STEPS * len(many.parts) // BUSY, BUSY, draw)
    on = at_work(between, many.outside, heard, TOO_MANY)
    alone = at_work(many.between, many.outside, heard)[: len(on), many.first]
    wrong = (on[:, many.first] != alone).sum(axis=0)
    works = (len(on) == len(heard)) & (wrong <= WRONG * alone.sum(axis=0))
    return np.array([works, parts_behind(between, many)])


def main():
    draw, rows = np.random.default_rng(0), []
    with Pool() as pool:
        for wires in WIRES:
            jobs = [(wires, draw.integers(2**32)) for _ in range(NETWORKS)]
            works, found = np.hstack(pool.map(one, jobs, chunksize=1))
            rows.append(
                {
                    "neurons": NEURONS,
                    "wires in the cable": wires,
                    "parts": len(works),
                    "works": works.sum(),
                    "found": found.sum(),
                    "works but not found": (works & ~found).sum(),
                }
            )
            print(rows[-1], flush=True)
    write("cable", rows)


if __name__ == "__main__":
    main()

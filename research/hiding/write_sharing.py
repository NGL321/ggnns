"""python -m research.hiding.write_sharing: let more and more parts share the same neurons, and look for them.

Takes about a quarter of an hour.
"""

from multiprocessing import Pool

import numpy as np

from research.hiding.at_work import at_work
from research.hiding.crowd import busy_signals, crowd
from research.hiding.csv_table import write
from research.hiding.search_teams import found_parts, teams_at_work, teams_by_weights
from research.hiding.teams import TEAM, share

TEAMS_EACH = (0.5, 1, 2, 3, 4, 6, 8)  # in how many teams a neuron is, on average
NEURONS = {300: 12, 1000: 6, 3000: 2}  # and how many networks
BUSY = 1  # parts that hear something at the same time, on average
STEPS = 60  # to watch, for each part
TOO_MANY = 0.25  # once this share of all neurons is on, nothing works any more
WRONG = 0.01  # a part may be wrong in 1 of 100 steps in which it says something. That's the same as within 10%


def one(job):
    """For every part of one network: works, found by the weights, found by watching."""
    neurons, teams_each, seed = job
    draw = np.random.default_rng(seed)
    many = crowd(round(neurons * teams_each / TEAM), draw)
    shared = share(many, neurons, draw)
    heard = busy_signals(len(many.parts), STEPS * len(many.parts), BUSY, draw)
    on = at_work(shared.between, shared.outside, heard, TOO_MANY)
    alone = at_work(many.between, many.outside, heard)[: len(on), many.first]
    wrong = (shared.says(on)[:, many.first] != alone).sum(axis=0)
    works = (len(on) == len(heard)) & (wrong <= WRONG * alone.sum(axis=0))
    by_weights = found_parts(teams_by_weights(shared.between), shared)
    by_watching = found_parts(teams_at_work(on), shared)
    return np.array([works, by_weights, by_watching])


def main():
    draw, rows = np.random.default_rng(0), []
    with Pool() as pool:
        for neurons, networks in NEURONS.items():
            for teams_each in TEAMS_EACH:
                jobs = [(neurons, teams_each, draw.integers(2**32)) for _ in range(networks)]
                works, by_weights, by_watching = np.hstack(pool.map(one, jobs, chunksize=1))
                rows.append(
                    {
                        "neurons": neurons,
                        "teams each": teams_each,
                        "parts": len(works),
                        "works": works.sum(),
                        "found by the weights": by_weights.sum(),
                        "found by watching": by_watching.sum(),
                        "found by either": (by_weights | by_watching).sum(),
                        "works but not found": (works & ~by_weights & ~by_watching).sum(),
                    }
                )
                print(rows[-1], flush=True)
                write("sharing", rows)


if __name__ == "__main__":
    main()

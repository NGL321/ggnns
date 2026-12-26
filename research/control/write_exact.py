"""Which wirings without a switch can cancel which push, and hold which world: `python -m research.control.write_exact`.

Writes tables/exact.csv with a line for each wiring and world. This takes about six minutes on two cores.
"""

import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from research.control.calm import calmest
from research.control.csv_table import write
from research.control.exact import cancels
from research.control.strengths import strengths
from research.control.wirings import has_copies, wirings
from research.control.worlds import PUSHES, WORLDS
from research.given import short_name
from research.weights.weighted import weighted

TABLE = Path(__file__).parent / "tables" / "exact.csv"
BY_ITSELF = "by itself"


def rows_of(world):
    """One of the worlds, or None for a polymer all by itself."""
    polymers = [polymer for polymer in wirings() if "switch" not in polymer.kinds]
    bench = weighted(polymers)
    canceled = {push: cancels(bench, world, push) for push in PUSHES}
    largest, weights = calmest(bench, world)
    calm = bench.with_weights(weights)
    return [
        {
            "wiring": short_name(polymer),
            "monomers": len(polymer.kinds),
            "has the same monomer twice": int(has_copies(polymer)),
            "world": world.name if world else BY_ITSELF,
            **{f"cancels {push}": int(canceled[push][place]) for push in PUSHES},
            "largest eigenvalue": f"{largest[place]:.4f}",
            "weights": " ".join(f"{weight:.4g}" for weight in strengths(polymer, calm, place)),
        }
        for place, polymer in enumerate(polymers)
    ]


if __name__ == "__main__":
    os.environ["OMP_NUM_THREADS"] = "1"
    with ProcessPoolExecutor(2) as pool:
        write(TABLE, [row for rows in pool.map(rows_of, [*WORLDS, None]) for row in rows])

"""What can be moved and seen in each polymer without a switch: `python -m research.control.write_steer`.

Writes tables/steer.csv. This takes about a minute.
"""

from pathlib import Path

import numpy as np

from research.control.csv_table import write
from research.control.steer import A, seen, steered
from research.given import all_polymers, short_name
from research.weights.weighted import drawn, weighted

TABLE = Path(__file__).parent / "tables" / "steer.csv"


def rows():
    polymers = [polymer for polymer in all_polymers() if "switch" not in polymer.kinds]
    exact = weighted(polymers)
    free = drawn(exact, 3, np.random.default_rng(0))
    columns = {"numbers inside": exact.neurons}
    for name, bench in (("weights of 1 and -1", exact), ("random weights", free)):
        columns |= {
            f"A and B move, {name}": steered(bench),
            f"A moves, {name}": steered(bench, (A,)),
            f"the readout shows, {name}": seen(bench),
        }
    return [
        {"polymer": short_name(polymer)} | {name: int(column[place]) for name, column in columns.items()}
        for place, polymer in enumerate(polymers)
    ]


if __name__ == "__main__":
    write(TABLE, rows())

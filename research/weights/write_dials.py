"""Every polymer with exactly one dial, turned from 1/4 to 4: `python -m research.weights.write_dials`.

Writes tables/one_dial.csv. This takes about five minutes on two cores.
"""

import csv
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name
from research.weights.learning import GRADED, STRICT, finds_back, losses, sees_nothing, words
from research.weights.walls import STRENGTHS, sweep, walls, with_one_dial
from research.weights.weighted import weighted

TABLE = Path(__file__).parent / "tables" / "one_dial.csv"
CLOSE = (STRENGTHS > 1 / 1.2) & (STRENGTHS < 1.2)


def rows(polymers):
    bench = weighted(polymers)
    places, wires = with_one_dial(bench)
    some = bench.some(places)
    changes = walls(sweep(some, wires))
    between = np.sqrt(STRENGTHS[1:] * STRENGTHS[:-1])
    signals = words(np.random.default_rng(0))
    learned = {
        name: losses(some, wires, signals, softness) for name, softness in (("strict", STRICT), ("graded", GRADED))
    }
    result = []
    for row, place in enumerate(places):
        found = {
            "polymer": short_name(polymers[place]),
            "walls": " ".join(f"{one:.3g}" for one in between[changes[:, row]]),
        }
        for name, (loss, slope) in learned.items():
            back = finds_back(slope[row : row + 1])[0]
            found |= {
                f"says something else, {name}": int(loss[row].max() > 1e-12),
                f"finds back, {name}": f"{back.mean():.3g}",
                f"finds back from nearby, {name}": int(back[CLOSE].all()),
                f"sees nothing, {name}": f"{sees_nothing(loss[row], slope[row]).mean():.3g}",
            }
        result.append(found)
    return result


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)

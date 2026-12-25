"""Measure every distinct polymer and write tables/polymers.csv: `python -m research.information.write_table` (10 minutes)."""

import csv
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name
from research.information.measures import flip_long_ago, readouts
from research.information.memory import memories

TABLE = Path(__file__).parent / "tables" / "polymers.csv"
BACK = (1, 2, 4, 8, 16)  # steps back for which the table has the effect of a flip


def distinct(polymers):
    """The first polymer for every set of readouts, without those that no signal reaches."""
    found = readouts(polymers)
    first = {}
    for number, same in enumerate(found.same.tolist()):
        first.setdefault(same, number)
    return [number for number in first.values() if found.difference[number].any()], found


def rows(polymers):
    places, found = distinct(polymers)
    some = [polymers[place] for place in places]
    kinds, number, bits = memories(some)
    flips = flip_long_ago(some).max(axis=1)
    result = []
    for row, (place, polymer) in enumerate(zip(places, some)):
        a, b = found.alone[place]
        entropy = found.entropy[place]
        result.append(
            {
                "polymer": short_name(polymer),
                "monomers": len(polymer.kinds),
                "switch": "yes" if "switch" in polymer.kinds else "no",
                "memory": kinds[row],
                "situations after 0, 1, 2, ... steps": " ".join(str(one) for one in number[row] if one >= 0),
                "bits needed after 5 steps": _round(bits[row][5]),
                "bits needed after 10 steps": _round(bits[row][10]),
                "bits needed after 20 steps": _round(bits[row][20]),
                "bits of the readout": _round(entropy),
                "from A alone": _round(a),
                "from B alone": _round(b),
                "only from both": _round(entropy - a - b),
                "most bits from one signal": _round(found.read[place].max()),
                **{f"changes if a signal {back} back is flipped": _round(flips[row][back - 1], 2) for back in BACK},
            }
        )
    return result


def _round(value, digits=3):
    return "" if value == -1 else float(np.round(value, digits)) + 0.0


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    found = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, found[0].keys())
        writer.writeheader()
        writer.writerows(found)

"""Measure every distinct polymer and write tables/polymers.csv: `python -m research.information.write_table`.

This takes about ten minutes on two cores.
"""

import csv
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name
from research.information.measures import flip_long_ago, readouts
from research.information.memory import memories
from research.information.past import most_important

TABLE = Path(__file__).parent / "tables" / "polymers.csv"
BACK = (1, 2, 4, 8, 16, 20)  # steps back for which the table has the effect of a flip


def distinct(polymers, as_weight=False):
    """(places of the first polymer for every set of readouts, the Readouts of all polymers)."""
    found = readouts(polymers, as_weight=as_weight)
    first = {}
    for place, same in enumerate(found.same.tolist()):
        first.setdefault(same, place)
    return np.array(list(first.values())), found


def rows(polymers):
    places, found = distinct(polymers)
    some = [polymers[place] for place in places]
    kinds, situations = memories(some)
    flips = flip_long_ago(some)
    matters = most_important(flips)
    result = []
    for row, (place, polymer) in enumerate(zip(places, some)):
        a, b = found.alone[place]
        entropy, limit = found.entropy[place], situations.effect[row]
        result.append(
            {
                "polymer": short_name(polymer),
                "monomers": len(polymer.kinds),
                "switch": "yes" if "switch" in polymer.kinds else "no",
                "signals that matter": " ".join(
                    name for name, some in zip("AB", found.difference[place]) if some.any()
                ),
                "memory": kinds[row],
                "a signal matters for at most": f"{limit} steps" if limit > 0 else "",
                "what matters most": matters[row] or "",
                "situations after 0, 1, 2, ... steps": " ".join(str(one) for one in situations.number[row] if one >= 0),
                **{f"bits to keep after {step} steps": _round(situations.bits[row][step]) for step in (5, 10, 20)},
                "bits of the readout": _round(entropy),
                "from A alone": _round(a),
                "from B alone": _round(b),
                "only from both": _round(entropy - a - b),
                "most bits from one signal": _round(found.read[place].max()),
                **{f"flip {back} back changes it": _round(flips[row, :, back - 1].max(), 2) for back in BACK},
            }
        )
    return result


def _round(value, digits=3):
    return "" if value == -1 else float(np.round(value, digits)) + 0.0


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)

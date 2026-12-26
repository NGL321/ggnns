"""Which properties survive which way of joining: `python -m research.categories.write_survival`.

Writes tables/survives.csv. This takes about four minutes on two cores.
"""

import csv
from pathlib import Path

from research.categories.properties import PROPERTIES, properties
from research.categories.survives import JOINS, kept
from research.given import all_polymers

TABLE = Path(__file__).parent / "tables" / "survives.csv"


def rows(polymers):
    holds = properties(polymers)
    result = []
    for join in JOINS:
        for name, found in kept(polymers, join, holds).items():
            result.append(
                {
                    "property": name,
                    "joined": join,
                    "all parts have it": found.had,
                    "the whole loses it": found.lost,
                    "the whole has it although a part doesn't": found.returns,
                    "simplest losses": " | ".join(" and ".join(parts) for parts in found.examples),
                }
            )
    return result + [
        {"property": name, "joined": "polymers", "all parts have it": int(holds[name].sum())} for name in PROPERTIES
    ]


if __name__ == "__main__":
    written = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)

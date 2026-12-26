"""What every polymer means, and its simplest drawing: `python -m research.categories.write_table`.

Writes tables/polymers.csv. This takes about four minutes on two cores.
"""

import csv
from pathlib import Path

import numpy as np

from research.categories.meaning import any_numbers, meanings, on_or_off, whole_numbers
from research.categories.simplify import simplify
from research.given import all_polymers, short_name

TABLE = Path(__file__).parent / "tables" / "polymers.csv"
SIGNALS = {"meaning": any_numbers, "whole numbers": whole_numbers, "on or off": on_or_off}


def numbered(labels):
    """The same labels as 1, 2, 3 in the order in which they turn up."""
    numbers = {}
    return [numbers.setdefault(label, len(numbers) + 1) for label in labels]


def rows(polymers):
    columns = {name: numbered(meanings(polymers, kind(np.random.default_rng(3)))) for name, kind in SIGNALS.items()}
    drawings, used = zip(*map(simplify, polymers))
    columns["drawing"] = numbered(drawings)
    return [
        {"polymer": short_name(polymer), "monomers": len(polymer.kinds)}
        | {name: column[place] for name, column in columns.items()}
        | {"rules": " ".join(sorted(rule.replace("_", "-") for rule in used[place]))}
        for place, polymer in enumerate(polymers)
    ]


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)

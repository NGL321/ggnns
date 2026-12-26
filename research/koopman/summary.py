"""Counts from tables/polymers.csv, for the page, the README and the tests."""

import csv
from collections import Counter
from dataclasses import dataclass

from research.koopman.settings import NAMES
from research.koopman.write_table import TABLE

NO_END, SILENT = "no end", "says nothing"
KINDS = {"0": "0", "1": "1", "2": "−1", "4": "±i", "3": "3rd roots of 1", "6": "6th roots of 1"}
OTHER, ABOVE = "other roots of 1", "above 1"


@dataclass(frozen=True)
class Row:
    """size    how many numbers the linear version needs, or None if there's no end to it
    limited  for each gate: whether what decides it has a limited memory
    short    how many numbers it takes if both pasts and futures have at most 0, 1, 2 or 3 steps
    kinds    for each setting: which kinds of eigenvalues there are. Empty for more than 8 numbers
    """

    polymer: str
    monomers: int
    size: int | None
    limited: tuple
    short: tuple
    kinds: tuple


def read():
    """All polymers with a switch that ever say something."""
    with TABLE.open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    return [
        Row(
            row["polymer"],
            int(row["monomers"]),
            None if row["numbers needed"] == NO_END else int(row["numbers needed"]),
            tuple(word == "yes" for word in row["gates with limited memory"].split()),
            tuple(map(int, row["with short words"].split())),
            tuple(_kinds(row[f"eigenvalues with {name}"]) for name in NAMES),
        )
        for row in rows
        if row["numbers needed"] != SILENT
    ]


def _kinds(text):
    orders = [part.split(":")[0] for part in text.split()]
    return frozenset(ABOVE if order == "+" else KINDS.get(order, OTHER) for order in orders)


def rule(rows):
    """{(all gates have a limited memory, it becomes linear): how many}"""
    return Counter((all(row.limited), row.size is not None) for row in rows)


def exceptions(rows):
    return [row for row in rows if all(row.limited) != (row.size is not None)]


def sizes(rows):
    return Counter(row.size for row in rows if row.size is not None)


def enough(rows, longest):
    """The share of linear ones for which this many steps of past and future show all that matters."""
    linear = [row for row in rows if row.size is not None]
    return sum(row.short[longest] == row.size for row in linear) / len(linear)


def eigenvalue_kinds(rows):
    """{kind of eigenvalue: how many polymers have it in at least one setting}, and how many were worked out."""
    known = [row for row in rows if any(row.kinds)]
    return Counter(kind for row in known for kind in frozenset().union(*row.kinds)), len(known)

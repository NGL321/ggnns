"""Counts from tables/polymers.csv, for the page, the README and the tests."""

import csv
from collections import Counter
from dataclasses import dataclass

from research.automata.machine import SETTINGS
from research.automata.write_table import TABLE

GATES = {  # on or off for nothing, A, B, and both. Swapping A and B changes nothing but the names
    "never": ((0, 0, 0, 0),),
    "always": ((1, 1, 1, 1),),
    "A": ((0, 1, 0, 1), (0, 0, 1, 1)),
    "not A": ((1, 0, 1, 0), (1, 1, 0, 0)),
    "A and B": ((0, 0, 0, 1),),
    "A or B": ((0, 1, 1, 1),),
    "A without B": ((0, 1, 0, 0), (0, 0, 1, 0)),
    "neither": ((1, 0, 0, 0),),
    "not both": ((1, 1, 1, 0),),
    "just one": ((0, 1, 1, 0),),
    "both or neither": ((1, 0, 0, 1),),
    "not A, or B": ((1, 0, 1, 1), (1, 1, 0, 1)),
}
FACTOR, UNCLEAR = "factor", "unclear"
NAME_OF = {pattern: name for name, patterns in GATES.items() for pattern in patterns}


@dataclass(frozen=True)
class Row:
    """states       how many, or None if there's no end to them
    forgets      after how many steps nothing is left of what came before, or None if something can last
    circles      prime numbers of steps after which some of its states are back in place
    unbreakable  sizes of what can't be taken apart into circles
    settled      for each setting: what the readout ends up doing if nothing else came before
    situations   how many it can still tell apart in slow motion, or 1 if only the present setting counts
    power        of time with which an endless machine grows. FACTOR if it grows by a factor, UNCLEAR if it hardly grows
    """

    polymer: str
    monomers: int
    states: int | None
    machine: str
    proved: bool
    forgets: int | None
    circles: tuple
    unbreakable: tuple
    settled: tuple
    situations: int
    power: float | str | None

    @property
    def has_a_switch(self):
        return "switch" in self.polymer

    @property
    def kind(self):
        if self.states is None:
            return "endless"
        if self.forgets is not None:
            return "forgets"
        return "unbreakable" if self.unbreakable else "circles" if self.circles else "holds"

    @property
    def gate(self):
        """What it computes in slow motion if only on and off count, or None if it still knows something or has a rhythm."""
        if self.states is None or self.situations > 1 or any(len(said) > 1 for said in self.settled):
            return None
        return NAME_OF[tuple(int(said != ("0",)) for said in self.settled)]


def read():
    with TABLE.open(encoding="utf-8") as file:
        return [_row(row) for row in csv.DictReader(file)]


def _row(row):
    ends = row["states"] != "no end"
    return Row(
        row["polymer"],
        int(row["monomers"]),
        int(row["states"]) if ends else None,
        row["machine"],
        row["proved"] == "yes",
        int(row["forgets after"]) if row["forgets after"] else None,
        tuple(map(int, row["circles"].split())),
        tuple(map(int, row["unbreakable"].split())),
        tuple(tuple(row[f"settles with {name}"].split()) for name in SETTINGS),
        int(row["still knows"] or 1),
        None if ends else FACTOR if row["factor"] else UNCLEAR if row["power"] == UNCLEAR else float(row["power"]),
    )


def simplest(rows):
    """The one with the fewest monomers and the shortest name."""
    return min(rows, key=lambda row: (row.monomers, len(row.polymer), row.polymer))


def kinds(rows):
    """{kind: (without a switch, with one)}"""
    counts = Counter((row.kind, row.has_a_switch) for row in rows)
    return {
        kind: (counts[kind, False], counts[kind, True])
        for kind in ("forgets", "holds", "circles", "unbreakable", "endless")
    }


def primes(rows):
    """{prime part: (how many polymers have it, the simplest of them)}. A part is a prime number of steps or an unbreakable
    size."""
    result = {}
    for part in sorted({part for row in rows for part in row.circles}):
        some = [row for row in rows if part in row.circles]
        result[part] = len(some), simplest(some)
    for size in sorted({size for row in rows for size in row.unbreakable}):
        some = [row for row in rows if size in row.unbreakable]
        result[size] = len(some), simplest(some)
    return result


def gates(rows):
    """{what it computes: (how many polymers, the simplest of them)}"""
    result = {}
    for name in GATES:
        some = [row for row in rows if row.gate == name and row.states]
        if some:
            result[name] = len(some), simplest(some)
    return result


def growth(rows):
    """{power of time, FACTOR or UNCLEAR: how many endless polymers}"""
    return Counter(row.power if isinstance(row.power, str) else round(row.power) for row in rows if row.states is None)

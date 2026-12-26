"""Check what the README says: `python -m research.information.check`. Reads tables/polymers.csv."""

import csv
from collections import Counter

import numpy as np

from research.given import all_polymers, short_name
from research.information.measures import strengths
from research.information.write_table import TABLE


def read_table():
    with TABLE.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def kinds(rows):
    """{(kind of memory, has a switch): number}"""
    return Counter((row["memory"], row["switch"]) for row in rows)


def matters(rows):
    """{(what matters most, has a switch): number}"""
    return Counter((row["what matters most"], row["switch"]) for row in rows)


def only_together(rows):
    """Polymers about which neither signal tells anything alone."""
    silent = {"0.0", ""}
    return [
        row["polymer"]
        for row in rows
        if row["from A alone"] in silent and row["from B alone"] in silent and float(row["only from both"]) > 0
    ]


def share_that_gets_through(rows):
    """Medians for the signal and the control of all switches where both carry something."""
    names = {row["polymer"] for row in rows if row["switch"] == "yes"}
    carried, through = strengths([polymer for polymer in all_polymers() if short_name(polymer) in names])
    busy = (carried > 1e-9).all(axis=2)
    return np.median(through[busy] / carried[busy], axis=0)


if __name__ == "__main__":
    table = read_table()
    print(len(table), "distinct polymers")
    for (kind, switch), number in sorted(kinds(table).items()):
        print(f"  {kind:14} {'with' if switch == 'yes' else 'without'} a switch: {number}")
    for (what, switch), number in sorted(matters(table).items()):
        print(
            f"  matters most: {what or 'nothing any more':18} {'with' if switch == 'yes' else 'without'} a switch: {number}"
        )
    print("  both signals matter:", sum(row["signals that matter"] == "A B" for row in table))
    print("  needs both signals together:", only_together(table))
    print("  share that gets through a switch (signal, control):", share_that_gets_through(table).round(2))

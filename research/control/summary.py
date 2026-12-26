"""What the tables say, as numbers for the write-up and the page."""

from functools import cache
from pathlib import Path

from research.control.calm import CALM
from research.control.csv_table import read
from research.control.write_exact import BY_ITSELF
from research.control.write_hold import tasks

TABLES = Path(__file__).parent / "tables"


@cache
def _table(name):
    return read(TABLES / f"{name}.csv")


def can_cancel(push, world="obeys"):
    """The wirings without a switch that can cancel this push in this world, whatever their weights are."""
    return [row["wiring"] for row in _table("exact") if row["world"] == world and row[f"cancels {push}"] == "1"]


def can_hold(world, push):
    """Those of them that can also keep it from running away, the simplest first. Wirings with the same monomer twice are left
    out, because one would do."""
    found = [
        row
        for row in _table("exact")
        if row["world"] == world
        and row[f"cancels {push}"] == "1"
        and float(row["largest eigenvalue"]) < CALM
        and row["has the same monomer twice"] == "0"
    ]
    return [
        row["wiring"] for row in sorted(found, key=lambda row: (int(row["monomers"]), float(row["largest eigenvalue"])))
    ]


def silent(push):
    """The wirings without a switch that predict this signal away all by themselves."""
    return can_hold(BY_ITSELF, push)


def held():
    """{(world, push): rows} of all wirings that the search found, the simplest first."""
    found = {(world.name, push): [] for world, push in tasks()}
    for row in _table("hold"):
        found[row["world"], row["push"]].append(row)
    return {task: sorted(rows, key=_simplest) for task, rows in found.items()}


def _simplest(row):
    """Few monomers first, then those without a switch, and then the quick ones."""
    return int(row["monomers"]), "switch" in row["wiring"], float(row["off on average"])


def by_wiring(rows):
    """Those that do it whatever the exact weights are."""
    return [row for row in rows if row["by wiring"] == "1"]


def tuned(rows):
    """Those that only do it with exactly the right weights."""
    return [row for row in rows if row["by wiring"] == "0"]


def all_have(names):
    """The kinds of monomers that every one of them has, and at least how many."""
    counts = {kind: min((name.count(f"{kind}(") for name in names), default=0) for kind in ("keeper", "turner")}
    return {kind: count for kind, count in counts.items() if count}


def go_on(rows):
    """The share of tries in which they go on when cut off."""
    return sum(float(row["goes on when cut off"]) for row in rows) / len(rows)


def guesses():
    """{hidden: {number of monomers: rows}}, the best first."""
    found = {}
    for row in _table("guess"):
        found.setdefault(row["hidden"], {}).setdefault(int(row["monomers"]), []).append(row)
    return found


def moved_and_seen():
    """{what: share of the polymers without a switch in which it's everything}."""
    rows = _table("steer")
    names = [name for name in rows[0] if name not in ("polymer", "numbers inside")]
    return {name: sum(row[name] == row["numbers inside"] for row in rows) / len(rows) for name in names}

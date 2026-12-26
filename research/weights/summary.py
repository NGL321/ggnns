"""The numbers behind the text and the page, read from the tables."""

import csv
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name
from research.weights.kept import CONDITIONS
from research.weights.lasting import KEEPS

TABLES = Path(__file__).parent / "tables"
WIDE = "1/3 to 3"
MEMORIES = {
    "a loop alone": lambda polymer: not (_has(polymer, "keeper", "turner") or _has(polymer, "switch")),
    "a loop with switches": lambda polymer: not _has(polymer, "keeper", "turner") and _has(polymer, "switch"),
    "a keeper or turner": lambda polymer: _has(polymer, "keeper", "turner") and not _has(polymer, "switch"),
    "a keeper or turner, with switches": lambda polymer: _has(polymer, "keeper", "turner") and _has(polymer, "switch"),
}


def _has(polymer, *kinds):
    return any(kind in polymer.kinds for kind in kinds)


def read(name):
    with (TABLES / f"{name}.csv").open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


@dataclass
class Table:
    """tables/polymers.csv by columns. `same` and `keeps` are shares of the draws, for each condition."""

    polymers: list
    names: list
    dials: np.ndarray
    family: np.ndarray
    tap: np.ndarray
    held: list
    same: dict
    keeps: dict
    chaos: np.ndarray
    lengths: list


def table():
    rows, polymers = read("polymers"), all_polymers()
    names = [row["polymer"] for row in rows]
    if names != [short_name(polymer) for polymer in polymers]:
        raise ValueError("tables/polymers.csv is about other polymers. Write it again.")
    return Table(
        polymers=polymers,
        names=names,
        dials=np.array([int(row["dials"]) for row in rows]),
        family=np.array([row["family"] for row in rows]),
        tap=np.array([row["a tap"] for row in rows]),
        held=[row["held"].split() for row in rows],
        same={name: np.array([float(row[f"same family, {name}"]) for row in rows]) for name in CONDITIONS},
        keeps={name: np.array([float(row[f"keeps a tap, {name}"]) for row in rows]) for name in CONDITIONS},
        chaos=np.array([float(row["chaos"]) for row in rows]),
        lengths=[[int(length) for length in row["lengths of rhythms"].split()] for row in rows],
    )


def families(found):
    """family: (how many, the share of draws in which they stay, for each condition), the largest first."""
    counts = Counter(found.family.tolist())
    return {
        name: (count, {condition: share[found.family == name].mean() for condition, share in found.same.items()})
        for name, count in counts.most_common()
    }


def memories(found):
    """kind of memory: (how many keep a tap for good at 1 and -1, the share of draws in which they still do, by condition)."""
    result = {}
    for name, belongs in MEMORIES.items():
        these = (found.tap == KEEPS) & np.array([belongs(polymer) for polymer in found.polymers])
        result[name] = int(these.sum()), {condition: share[these].mean() for condition, share in found.keeps.items()}
    return result


@dataclass
class OneDial:
    """tables/one_dial.csv by columns. `strict` and `graded` are the two kinds of switch."""

    names: list
    walls: list
    has_a_switch: np.ndarray
    matters: dict
    finds_back: dict
    from_nearby: dict
    sees_nothing: dict


def one_dial():
    rows = read("one_dial")

    def column(name, kind, convert=float):
        return np.array([convert(row[f"{name}, {kind}"]) for row in rows])

    kinds = "strict", "graded"
    return OneDial(
        names=[row["polymer"] for row in rows],
        walls=[[float(wall) for wall in row["walls"].split()] for row in rows],
        has_a_switch=np.array(["switch" in row["polymer"] for row in rows]),
        matters={kind: column("says something else", kind) > 0 for kind in kinds},
        finds_back={kind: column("finds back", kind) for kind in kinds},
        from_nearby={kind: column("finds back from nearby", kind) > 0 for kind in kinds},
        sees_nothing={kind: column("sees nothing", kind) for kind in kinds},
    )


def where_walls_are(found):
    """How many polymers with one dial have no wall at all, one at 1, one at 1/2, and only others."""
    at = lambda place: np.array([any(abs(wall - place) < 0.02 * place for wall in walls) for walls in found.walls])
    any_wall = np.array([bool(walls) for walls in found.walls])
    return {
        "none": int((~any_wall).sum()),
        "at 1": int(at(1).sum()),
        "at 1/2": int(at(0.5).sum()),
        "only elsewhere": int((any_wall & ~at(1) & ~at(0.5)).sum()),
    }


def earlier():
    """statement: {spread: share}"""
    return {row.pop("statement"): {spread: float(share) for spread, share in row.items()} for row in read("earlier")}


def borders():
    """number of dials: (share of polymers within 2% of a border with weights of 1 and -1, and with any others)"""
    return {row["dials"]: (float(row["at 1 and -1"]), float(row["anywhere from 1/3 to 3"])) for row in read("borders")}

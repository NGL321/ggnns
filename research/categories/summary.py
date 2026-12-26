"""What's in tables/polymers.csv, counted."""

import csv
from collections import Counter, defaultdict

from research.categories.survives import Kept
from research.categories.write_survival import TABLE as SURVIVAL
from research.categories.write_table import TABLE

SILENT = "switch(A, on)"  # a switch that never opens


def read():
    with TABLE.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def simplicity(name):
    """Fewer monomers first, then fewer minus signs, then shorter names."""
    return name.count("("), name.count("-") + name.count("−"), len(name), name


def by_drawing(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["drawing"]].append(row)
    return groups


def uses(rows):
    """In how many polymers each rule is needed."""
    return Counter(rule for row in rows for rule in row["rules"].split())


def counts(rows):
    """merges      how many polymers mean the same as an earlier one
    explained   how many of those the rules bring to the same drawing
    straight    how many of those need no rule for switches
    silent      how many never say anything
    """
    different = {
        name: len({row[name] for row in rows}) for name in ("meaning", "whole numbers", "on or off", "drawing")
    }
    meanings, drawings = defaultdict(set), defaultdict(set)
    for row in rows:
        meanings[row["meaning"]].add(row["drawing"])
        drawings[row["drawing"]].add(row["meaning"])
    plain = [row for row in rows if not row["rules"]]
    silent = next(row["drawing"] for row in rows if row["polymer"] == SILENT)
    return different | {
        "polymers": len(rows),
        "merges": len(rows) - different["meaning"],
        "explained": len(rows) - different["drawing"],
        "straight": len(plain) - len({row["drawing"] for row in plain}),
        "several drawings": sum(len(some) > 1 for some in meanings.values()),
        "several meanings": sum(len(some) > 1 for some in drawings.values()),
        "silent": sum(row["drawing"] == silent for row in rows),
    }


def survival():
    """{(property, way of joining): Kept}"""
    with SURVIVAL.open(encoding="utf-8") as file:
        rows = [row for row in csv.DictReader(file) if row["joined"] != "polymers"]
    return {
        (row["property"], row["joined"]): Kept(
            had=int(row["all parts have it"]),
            lost=int(row["the whole loses it"]),
            returns=int(row["the whole has it although a part doesn't"]),
            examples=[tuple(one.split(" and ")) for one in row["simplest losses"].split(" | ") if one],
        )
        for row in rows
    }

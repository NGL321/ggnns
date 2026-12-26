"""What the tables say, in the numbers that the write-up and the page quote."""

from collections import Counter, defaultdict

import numpy as np

from research.hiding.csv_table import read

KINDS = ("on/off", "passes amounts on", "holds amounts")


def half_way(rows, what, against="clutter"):
    """The strength up to which at least half of the parts still do it, read between the two nearest that were tried."""
    points = sorted((np.log(float(row[against])), int(row[what]) / int(row["parts"])) for row in rows)
    for (one, before), (other, after) in reversed(list(zip(points, points[1:]))):
        if before >= 0.5 > after:
            return float(np.exp(one + (before - 0.5) / (before - after) * (other - one)))
    return None


def _grouped(name, *columns):
    groups = defaultdict(list)
    for row in read(name):
        groups[tuple(row[column] for column in columns)].append(row)
    return groups


def clutter():
    """{(kind, neurons): {"works": level, "found": level}}"""
    return {
        (kind, int(neurons)): {what: half_way(rows, what) for what in ("works", "found")}
        for (kind, neurons), rows in _grouped("clutter", "kind", "neurons").items()
    }


def found_in_clutter(neurons):
    """All kinds together, because for the search they're alike."""
    return float(np.mean([clutter()[kind, neurons]["found"] for kind in KINDS]))


def missed_in_clutter(fewest=0):
    """(networks that work, those of them in which the part isn't found), for networks of at least this size"""
    rows = [row for row in read("clutter") if int(row["neurons"]) >= fewest]
    return tuple(sum(int(row[what]) for row in rows) for what in ("works", "works but not found"))


def without_units():
    """The best that a search does at any level of clutter if it doesn't undo the units, as a share of all parts."""
    return max(int(row["found by size alone"]) / int(row["parts"]) for row in read("clutter"))


def repetition():
    """{(kind, copies): {"works": level, "found": level}}, for layers that are all the same"""
    return {
        (kind, int(copies)): {what: half_way(rows, what) for what in ("works", "found")}
        for (kind, layers, copies), rows in _grouped("repetition", "kind", "layers", "copies").items()
        if layers == "all the same"
    }


def missed_in_layers(fewest, most):
    """(deep networks that work, those of them in which the loop isn't found), for this many layers"""
    rows = [
        row for row in read("repetition") if row["layers"] == "all the same" and fewest <= int(row["copies"]) <= most
    ]
    return tuple(sum(int(row[what]) for row in rows) for what in ("works", "works but not found"))


def explained_by_one_layer(fewest=8):
    """(the least that one layer explains if all are the same and nearly exact, the most if they're all different)"""
    rows = [row for row in read("repetition") if int(row["copies"]) >= fewest]
    smallest = min(float(row["clutter"]) for row in rows)
    alike = [
        float(row["shared"]) for row in rows if row["layers"] == "all the same" and float(row["clutter"]) == smallest
    ]
    return min(alike), max(float(row["shared"]) for row in rows if row["layers"] == "all different")


def false_proofs(fewest=8):
    """How often a loop does the same as a deep network whose layers have nothing to do with each other."""
    rows = [row for row in read("repetition") if row["layers"] == "all different" and int(row["copies"]) >= fewest]
    return sum(int(row["proven"]) for row in rows) / sum(int(row["parts"]) for row in rows)


def disguise():
    """How often each thing happened"""
    rows = read("disguise")
    return {
        "parts": len(rows),
        "views": Counter(row["simplest view"] for row in rows),
        "by rounding": sum(row["by rounding"] == "True" for row in rows),
        "right meaning": sum(row["it's one of them"] == "True" for row in rows),
        "meanings": len({row["name from what it does"] for row in rows}),
        "only one": sum(row["parts that do the same"] == "1" for row in rows),
    }


def sharing():
    """{(neurons, teams each): shares of all parts, and of those that work, how many are found}"""
    results = {}
    for row in read("sharing"):
        number = {what: int(row[what]) for what in row if what not in ("neurons", "teams each")}
        results[int(row["neurons"]), float(row["teams each"])] = {
            **{what: number[what] / number["parts"] for what in number},
            "found if it works": 1 - number["works but not found"] / number["works"] if number["works"] else None,
            "working": number["works"],
        }
    return results


def cable():
    """{wires in the cable: (share that works, share that's found)}"""
    return {
        int(row["wires in the cable"]): (int(row["works"]) / int(row["parts"]), int(row["found"]) / int(row["parts"]))
        for row in read("cable")
    }

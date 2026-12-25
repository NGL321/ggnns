"""Which Laplacian tells the most about what a polymer does? `python compare_degrees.py`."""

from collections import Counter

from always_real import magnetic, rounded, without_direction
from characteristic import characteristic
from degree import DEGREES
from graph import graph
from guess import share_guessed
from laplacian import laplacian
from polymers import census, family, shape


def labels(polymer):
    """{what is known about the polymer: its value}"""
    _, matrix, signals = graph(polymer)
    parts = polymer.kinds[0], tuple(sorted(polymer.kinds[1:]))
    known = {"its monomers": parts, "its shape": shape(polymer), "its monomers and shape": (parts, shape(polymer))}
    for count in DEGREES:
        known[f"eigenvalues, degree counted {count}"] = characteristic(laplacian(matrix, signals, count))
    known["eigenvalues, without direction"] = rounded(without_direction(matrix))
    known["eigenvalues, magnetic"] = rounded(magnetic(matrix))
    return known


def compare(rows):
    """{what is known: share of families guessed right} for a list of (polymer, family)."""
    families = [name for _, name in rows]
    known = [labels(polymer) for polymer, _ in rows]
    return {name: share_guessed([one[name] for one in known], families) for name in known[0]}


if __name__ == "__main__":
    for size, rows in census(3).items():
        new = [(polymer, family(behaviors)) for polymer, behaviors, is_new in rows if is_new]
        for title, keep in (("without a switch", False), ("with a switch", True)):
            some = [row for row in new if ("switch" in row[0].kinds) == keep]
            if size == 1:
                continue
            largest = Counter(name for _, name in some).most_common(1)[0][1] / len(some)
            print(f"\n{size} monomers, {title}: {len(some)} polymers. Always the largest family: {largest:.1%}")
            for name, share in compare(some).items():
                print(f"  {share:6.1%}  {name}")

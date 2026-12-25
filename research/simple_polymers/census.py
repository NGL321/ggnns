"""Build every simple polymer, test it, and count what comes out: `python census.py`."""

from collections import Counter

from behaviors import find_behaviors
from families import family
from fingerprints import fingerprints
from list_polymers import list_polymers
from rules import RULES
from shape import shape


def census(largest):
    """[(polymer, behaviors, whether it does something that no earlier polymer does)] for every size."""
    known, result = set(), {}
    for size in range(1, largest + 1):
        polymers = list(list_polymers(size))
        rows = []
        for polymer, behaviors, written in zip(polymers, find_behaviors(polymers), fingerprints(polymers)):
            rows.append((polymer, behaviors, written is not None and written not in known))
            known.add(written)
        result[size] = rows
    return result


def report(result):
    for size, rows in result.items():
        new = [(polymer, behaviors) for polymer, behaviors, is_new in rows if is_new]
        print(f"\n{size} monomers: {len(rows)} polymers, {len(new)} that do something new")
        for name, number in Counter(family(behaviors) for _, behaviors in new).most_common():
            shapes = Counter(shape(polymer) for polymer, behaviors in new if family(behaviors) == name)
            print(f"  {number:5} {name:17} " + ", ".join(f"{count} {kind}" for kind, count in shapes.most_common()))
    print("\nWhat each behavior needs, over all polymers of two or more:")
    joined = [row for size, rows in result.items() if size > 1 for row in rows]
    for behavior, (needs, fits) in RULES.items():
        having = [polymer for polymer, behaviors, _ in joined if behavior in behaviors]
        print(f"  {behavior:13} {needs}: {sum(map(fits, having))} of {len(having)}")


if __name__ == "__main__":
    report(census(3))

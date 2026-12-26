"""Check what the README says: `python -m research.categories.check` (about a minute).

Most numbers are read from the tables. The rest is worked out here.
"""

from collections import Counter

import numpy as np

from research.categories import summary
from research.categories.exchange import exchanged, some_signals
from research.categories.joining import hears, with_a_loop
from research.categories.meaning import on_or_off
from research.categories.properties import properties
from research.given import OUTSIDE, all_polymers, short_name


def only_shuts(polymer, signal):
    """True if everything that this signal does to the readout goes through a control."""
    line = [0]
    for monomer in line:
        for source, listener, does in polymer.wires:
            if listener != monomer or does == "control":
                continue
            if source == signal:
                return False
            if source not in OUTSIDE and source[0] not in line:
                line.append(source[0])
    return True


def loops_through_controls(polymers, name="stays within bounds"):
    """(polymers with this property in which B only shuts switches, how many lose it if they hear themselves as B)"""
    some = [polymer for polymer in polymers if hears(polymer, "B") and only_shuts(polymer, "B")]
    had = properties(some)[name]
    kept = properties([with_a_loop(polymer) for polymer in some])[name]
    return int(had.sum()), int((had & ~kept).sum())


def swaps():
    """Swaps of parts with the same meaning, and of parts that only agree for on and off: (tried, changed the whole)."""
    polymers = all_polymers(2)
    rows = summary.read()[: len(polymers)]
    assert [row["polymer"] for row in rows] == list(map(short_name, polymers))
    result = []
    for name, signals in (("meaning", some_signals()), ("on or off", some_signals(on_or_off))):
        tried, changed = exchanged(polymers, [row[name] for row in rows], signals)
        result.append((name, tried, len(changed), Counter(where for _, _, where, _ in changed)))
    return result


def main():
    rows = summary.read()
    counts = summary.counts(rows)
    print(counts)
    print(
        f"Explained: {counts['explained'] / counts['merges']:.4f}, by straight wires alone: {counts['straight'] / counts['merges']:.4f}"
    )
    for rule, count in summary.uses(rows).most_common():
        print(f"  {rule:30}{count:6}")

    print("\nWhat survives (lost of tried)")
    for (name, join), one in summary.survival().items():
        print(
            f"  {name:22} {join:22} {one.lost:5} of {one.had:6}  {np.round(100 * one.lost / one.had):3.0f}%  {one.examples[:1]}"
        )

    print(
        "\nLoops that only come back as a control: (stay within bounds, lose it) =",
        loops_through_controls(all_polymers()),
    )
    print("\nSwapping parts")
    for name, tried, changed, where in swaps():
        print(f"  the same {name}: {changed} of {tried} changed the whole", dict(where))


if __name__ == "__main__":
    main()

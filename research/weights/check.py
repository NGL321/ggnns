"""Check what the README says: `python -m research.weights.check` (about a minute).

Most numbers are read from the tables. The rest is worked out here.
"""

from collections import Counter

import numpy as np

from research.given import all_polymers, named
from research.weights import summary
from research.weights.dials import count_dials, count_levels
from research.weights.earlier import is_a_latch
from research.weights.long_run import ENDS, RHYTHM, long_run
from research.weights.weighted import drawn, weighted

FLIP_FLOP = "switch(A, switch(B, ↩1st switch))"
LOOP = "relay(mixer(A, ↩relay))"


def percent(share, digits=0):
    return f"{100 * share:.{digits}f}%"


def numbers_that_count(bench):
    """{how many: polymers}, wires with a strength per polymer, and numbers that count per polymer."""
    numbers = count_dials(bench) + count_levels(bench)
    return dict(sorted(Counter(numbers.tolist()).items())), bench.wires.sum() / len(bench), numbers.mean()


def still_a_latch(name, polymers, spread, draws=200):
    """In what share of draws a polymer still rests in different states."""
    bench = weighted([named(name, polymers)] * draws)
    return is_a_latch(drawn(bench, spread, np.random.default_rng(0))).mean()


def lengths_at_one(bench):
    found = long_run(bench)
    return sorted(set(found.lengths[found.ends == RHYTHM].tolist()))


def main():
    polymers = all_polymers()
    bench, found, dial = weighted(polymers), summary.table(), summary.one_dial()

    counts, wires, numbers = numbers_that_count(bench)
    print("Numbers that count:", counts, f"{wires:.1f} wires and {numbers:.1f} numbers per polymer")

    print("\nStays in its family")
    for name, (count, shares) in summary.families(found).items():
        print(
            f"  {name:18}{count:7,}  "
            + "  ".join(f"{condition}: {percent(share)}" for condition, share in shares.items())
        )
    print(
        "  all                      "
        + "  ".join(f"{condition}: {percent(share.mean())}" for condition, share in found.same.items())
    )

    print("\nA tap that's kept for good")
    for name, (count, shares) in summary.memories(found).items():
        print(
            f"  in {name:34}{count:6,}  "
            + "  ".join(f"{condition}: {percent(share)}" for condition, share in shares.items())
        )
    for name in (FLIP_FLOP, LOOP):
        print(
            f"  {name} still rests in different states: "
            + ", ".join(f"{spread}: {percent(still_a_latch(name, polymers, spread))}" for spread in (0.01, 0.2, 3))
        )

    print("\nBorders:", summary.where_walls_are(dial), "of", len(dial.names))
    for name, (at_one, anywhere) in summary.borders().items():
        print(
            f"  dials {name}: a border within 2% for {percent(at_one)} with 1 and -1, and for {percent(anywhere, 1)} with other weights"
        )

    print("\nThe long run")
    print("  with 1 and -1:", dict(Counter(end.replace("-", " ") for held in found.held for end in held)), "of", ENDS)
    print("  lengths of rhythms with 1 and -1:", lengths_at_one(bench))
    lengths = {length for some in found.lengths for length in some}
    print(f"  lengths with other weights: {len(lengths)} different ones, up to {max(lengths)}")
    most = np.argsort(-found.chaos)[:3]
    print(
        f"  chaos in {(found.chaos > 0).sum()} polymers, most often in",
        [(found.names[place], float(found.chaos[place])) for place in most],
    )

    print("\nEarlier statements")
    for name, shares in summary.earlier().items():
        print(f"  {name}: " + "  ".join(f"{spread}: {percent(share, 2)}" for spread, share in shares.items()))

    print("\nLearning one dial")
    for kind in ("strict", "graded"):
        for name, these in (("without a switch", ~dial.has_a_switch), ("with a switch", dial.has_a_switch)):
            these = these & dial.matters[kind]
            print(
                f"  {kind}, {name} ({these.sum():,}): downhill leads home from anywhere {percent((dial.finds_back[kind][these] == 1).mean())}, "
                f"from nearby {percent(dial.from_nearby[kind][these].mean())}, and sees nothing somewhere {percent((dial.sees_nothing[kind][these] > 0).mean())}"
            )


if __name__ == "__main__":
    main()

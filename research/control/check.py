"""Check what the README says: `python -m research.control.check` (about a minute).

Most numbers are read from the tables. The rest is worked out here.
"""

import numpy as np

from research.control import summary
from research.control.by_hand import film_by_hand
from research.control.comparison import comparisons
from research.control.csv_table import read
from research.control.hold import film, left_when_leaky
from research.control.noise import NOISY, best_guess, best_guess_tested
from research.control.strengths import with_strengths
from research.control.wirings import wirings
from research.control.worlds import NONE, PUSHES, STEADY, SWING_4, WORLDS, episode
from research.control.write_hold import LEAK
from research.given import short_name


def straight_ones(rows):
    return {row["wiring"] for row in rows if "switch" not in row["wiring"]}


def search_against_algebra():
    """How the search does where algebra has the answer, summed over all worlds and pushes: (how many can hold according to
    algebra, how many of these the search found, wirings that the search found although they can't cancel the push).

    A few get lost, because they run away too easily with weights that are off by 5%."""
    expected = found = 0
    wrong = []
    for (world, push), rows in summary.held().items():
        if push != NONE:
            searched, can = straight_ones(summary.by_wiring(rows)), set(summary.can_hold(world, push))
            expected, found = expected + len(can), found + len(can & searched)
            wrong += sorted(searched - set(summary.can_cancel(push, world)))
    return expected, found, wrong


def with_a_switch(push):
    """The wirings with a switch that cancel this push in one of the worlds."""
    rows = [row for (_, one), some in summary.held().items() if one == push for row in summary.by_wiring(some)]
    return sorted({row["wiring"] for row in rows} - straight_ones(rows))


def go_on_when_cut_off():
    """((cases, share that goes on) for those that hold whatever the weights are, the same for those with tuned weights)."""
    groups = []
    for group in (summary.by_wiring, summary.tuned):
        rows = [row for (_, push), some in summary.held().items() if push != NONE for row in group(some)]
        groups.append((len(rows), summary.go_on(rows)))
    return groups


def differs_by_hand(polymers, rows=150, seed=0):
    """The largest difference between the fast version and the one in plain Python, for some lines of the table."""
    table, random = read(summary.TABLES / "hold.csv"), np.random.default_rng(seed)
    known, worlds, most = (
        {short_name(polymer): polymer for polymer in polymers},
        {world.name: world for world in WORLDS},
        0.0,
    )
    for place in random.choice(len(table), rows, replace=False):
        row = table[place]
        polymer, world = known[row["wiring"]], worlds[row["world"]]
        weights = [float(one) for one in row["weights"].split()]
        pushes, kicks = episode(row["push"], 2, 150, random)
        fast = film(with_strengths([polymer], [weights]), world, pushes, kicks)[0][0]
        most = max(most, np.abs(fast - film_by_hand(polymer, weights, world, pushes, kicks)).max())
    return most


def leaks(polymers):
    """What's left of a steady push behind a keeper that leaks: (its weight, by the formula, in a run)."""
    row = next(row for row in summary.held()["obeys", STEADY] if row["wiring"] == "keeper(A)")
    keeper = next(polymer for polymer in polymers if short_name(polymer) == "keeper(A)")
    bench, weight = with_strengths([keeper], [[float(row["weights"])]]), abs(float(row["weights"]))
    size = max(abs(push) for push in episode(STEADY, 3, 3000, np.random.default_rng(4))[0])
    return weight, LEAK / (LEAK + weight), left_when_leaky(bench, WORLDS[0], STEADY, LEAK)[0] / size


def main():
    polymers = wirings()
    straight = sum("switch" not in polymer.kinds for polymer in polymers)
    print(f"{len(polymers):,} wirings that hear A but not B, {straight} of them without a switch")

    print("\nWithout a switch, by algebra")
    for push in PUSHES:
        if push != NONE:
            names = summary.can_cancel(push)
            same = all(summary.can_cancel(push, world.name) == names for world in WORLDS)
            can = {world.name: len(summary.can_hold(world.name, push)) for world in WORLDS}
            print(
                f"  {push}: {len(names)} can cancel it, all with {summary.all_have(names)}, the same in every world: {same}"
            )
            print(f"      and can keep the world from running away: {can}. By themselves: {len(summary.silent(push))}")
    everywhere = set.intersection(*(set(summary.can_hold(world.name, STEADY)) for world in WORLDS))
    print("  hold every world against a steady push:", everywhere)

    print("\nBy search, with switches")
    for (world, push), rows in summary.held().items():
        good, only = summary.by_wiring(rows), summary.tuned(rows)
        says = f"{len(good):,} whatever the weights are, {len(good) - len(straight_ones(good)):,} of them with a switch"
        print(f"  {world}, {push}: {says}, and {len(only)} only with tuned weights")
    expected, searched, wrong = search_against_algebra()
    print(
        f"  of {expected} that can hold according to algebra, the search found {searched}. It was wrong about {wrong}"
    )
    for push in (STEADY, SWING_4):
        names = with_a_switch(push)
        print(f"  {push}: {len(names)} with a switch cancel it in some world, all with {summary.all_have(names)}")
    for says, (count, share) in zip(("whatever the weights are", "with tuned weights"), go_on_when_cut_off()):
        print(f"  {count:,} cases that hold {says}: {100 * share:.0f}% go on when cut off")

    print("\nMoved and seen, for polymers without a switch")
    for name, share in summary.moved_and_seen().items():
        print(f"  {name}: everything in {100 * share:.1f}%")

    print("\nGuess what's hidden, as multiples of the smallest possible error")
    for noisy in NOISY:
        name = noisy.world.name
        print(
            f"  {name}: smallest {best_guess(noisy).error:.4f} by the formula, {best_guess_tested(noisy):.4f} in the test"
        )
        for monomers, rows in summary.guesses()[name].items():
            print(f"    {monomers}: {rows[0]['wiring']} {rows[0]['error over the smallest']}")
    for name, errors in comparisons().items():
        print(
            f"  {name}: with exact weights {errors[0]:.3g}, dials off by 5% {errors[1]:.3g}, comparison off by 5% {errors[2]:.3g}"
        )

    print(
        "\nLeft of a steady push if a keeper leaks 1%: weight {:.3f}, formula {:.4f}, run {:.4f}".format(
            *leaks(polymers)
        )
    )
    print(f"Fast and by hand differ by at most {differs_by_hand(polymers):.1g}")


if __name__ == "__main__":
    main()

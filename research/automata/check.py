"""Check what the README says: `python -m research.automata.check` (about two minutes).

Most numbers are counts from tables/polymers.csv. The rest is worked out here.
"""

from collections import Counter

from research.automata import summary
from research.automata.groups import circles
from research.automata.loops import has_a_double_loop, has_inhibition_in_a_loop
from research.automata.machine import machines
from research.automata.shuffle import all_orders, rounds, simplest
from research.given import all_polymers, short_name

SHUFFLES_FIVE = "turner(switch(switch(A, 2nd of ↩turner), 2nd of ↩turner))"
SHUFFLES_EIGHT = "turner(switch(mixer(A, -2nd of ↩turner), 2nd of ↩turner))"


def forgets_all_but_the_time(machine):
    """After how many steps the state only depends on what came since and on how much time went by, or None."""
    pairs = _at_the_same_time(machine)
    steps = 0
    while pairs:
        after = {_pair(machine.leads[one][s], machine.leads[other][s]) for one, other in pairs for s in range(4)} - {
            None
        }
        if after == pairs:
            return None
        pairs, steps = after, steps + 1
    return steps


def _at_the_same_time(machine):
    """All pairs of different states that can come up after the same number of steps."""
    found, line = {(0, 0)}, [(0, 0)]
    for one, other in line:
        for left in range(4):
            for right in range(4):
                both = machine.leads[one][left], machine.leads[other][right]
                both = max(both), min(both)
                if both not in found:
                    found.add(both)
                    line.append(both)
    return {(one, other) for one, other in found if one != other}


def _pair(one, other):
    return None if one == other else (max(one, other), min(one, other))


def without_a_switch(rows, polymers):
    """{(kind, how many steps back it matters)}: all of it, apart from what the time does."""
    some = [row for row in rows if row.states and not row.has_a_switch]
    found = machines([polymers[row.polymer] for row in some]).machines
    return Counter((row.kind, forgets_all_but_the_time(machine)) for row, machine in zip(some, found))


def shuffling(polymer):
    """What the largest group of a machine does: how many states it moves, all orders that words make, and the words."""
    machine = machines([polymer]).machines[0]
    states = circles(machine)[0].states
    orders = all_orders(machine, states)
    circle, swap = simplest(orders)
    lengths = sorted(map(len, orders.values()))
    return {
        "states of the machine": len(machine),
        "states that change places": len(states),
        "orders": len(orders),
        "longest word": lengths[-1],
        "passes everyone on": (len(orders[circle]), rounds(circle)),
        "swaps two": (len(orders[swap]), rounds(swap)),
    }


def report(rows, polymers):
    finite = [row for row in rows if row.states]
    print("polymers:", len(rows), "finite:", len(finite), "proved:", sum(row.proved for row in finite))
    print("different machines:", len({row.machine for row in finite}))
    print(
        "most common:",
        [
            (count, summary.simplest([row for row in finite if row.machine == name]).polymer)
            for name, count in Counter(row.machine for row in finite).most_common(3)
        ],
    )
    print("kind: (without a switch, with one):", summary.kinds(rows))
    print(
        "forgets after so many steps:",
        sorted(Counter(row.forgets for row in finite if row.forgets is not None).items()),
    )
    print("parts:", {part: (count, row.polymer) for part, (count, row) in summary.primes(rows).items()})
    print("gates:", {name: (count, row.polymer) for name, (count, row) in summary.gates(rows).items()})
    print("still know something in slow motion:", sum(row.situations > 1 for row in finite))
    print("endless, by power of time:", sorted(summary.growth(rows).items(), key=str))
    turning = [polymers[row.polymer] for row in finite if row.circles or row.unbreakable]
    print("circles:", len(turning), "with inhibition in a loop:", sum(map(has_inhibition_in_a_loop, turning)))
    hard = [polymers[row.polymer] for row in finite if row.unbreakable]
    print("can't be split:", len(hard), "with a double loop:", sum(map(has_a_double_loop, hard)))
    print("double loops:", sum(map(has_a_double_loop, polymers.values())))


if __name__ == "__main__":
    everything = summary.read()
    by_name = {short_name(polymer): polymer for polymer in all_polymers()}
    report(everything, by_name)
    print("without a switch, apart from the time:", without_a_switch(everything, by_name))
    for name in (SHUFFLES_FIVE, SHUFFLES_EIGHT):
        print(name, shuffling(by_name[name]))

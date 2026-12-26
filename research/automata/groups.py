"""What a finite machine is made of: resets, holds, and circles.

Every word of settings moves each state somewhere. Some words send all states to one, which forgets the past. Some leave
several states where they are, which holds what they stand for. And some turn a set of states around, which counts.
Krohn and Rhodes proved that every finite machine is a cascade of flip-flops and of machines that run through a simple
group, and that no other groups are needed than those that turn some of its states around, and parts of them.
"""

from dataclasses import dataclass
from math import gcd

MOST_SETS = 50000  # sets of states that are looked at for one machine
MOST_TURNS = 50000  # permutations of one group


def forgets_after(machine):
    """After how many steps the state only depends on what came since, or None if some of it can last."""
    pairs = {(one, other) for one in range(len(machine)) for other in range(one)}
    steps = 0
    while pairs:
        after = {_pair(machine.leads[one][s], machine.leads[other][s]) for one, other in pairs for s in range(4)} - {
            None
        }
        if after == pairs:
            return None
        pairs, steps = after, steps + 1
    return steps


def _pair(one, other):
    return None if one == other else (max(one, other), min(one, other))


@dataclass(frozen=True)
class Circle:
    """Some words turn these states around.

    states  which ones
    turns   all permutations of them that words make
    steps   a few of these that make all others
    """

    states: tuple
    turns: frozenset
    steps: tuple

    @property
    def rounds(self):
        """After how many repeats of a word everything is back in place: all numbers that come up."""
        return frozenset(map(rounds_of, self.turns))

    @property
    def is_plain(self):
        """True if one word makes all the turns, as on a clock face."""
        return max(self.rounds) == len(self.turns)

    @property
    def core(self):
        """How many turns are left if all that comes from doing two things in another order is kept, again and again.

        1 if the group is made of plain circles, one on top of the other. Otherwise the rest can't be taken apart like that.
        """
        turns, steps = self.turns, self.steps
        while len(turns) > 1:
            inner, steps = _order_matters(steps)
            if len(inner) == len(turns):
                break
            turns = inner
        return len(turns)


def circles(machine):
    """One for every way in which states turn around, the largest group first."""
    after = _what_is_left(machine)
    found = {}
    for part in _connected(after):
        home = part[0]
        if len(home) > 1 and (steps := _steps(home, part, machine)):
            turns = _all_of(steps, len(home))
            found.setdefault(turns, Circle(home, turns, tuple(sorted(steps))))
    return sorted(found.values(), key=lambda one: -len(one.turns))


def _what_is_left(machine):
    """{set of states: the sets that follow, one for each setting}, starting from all states."""
    line = [tuple(range(len(machine)))]
    after = {}
    for one in line:
        if one not in after:
            after[one] = [tuple(sorted({machine.leads[state][setting] for state in one})) for setting in range(4)]
            line += after[one]
            if len(after) > MOST_SETS:
                raise OverflowError
    return after


def _connected(after):
    """The sets in groups that lead to each other and back (Tarjan 1972, without calling itself)."""
    number, low, stack, on_stack, parts = {}, {}, [], set(), []
    for root in after:
        if root in number:
            continue
        work = [(root, iter(after[root]))]
        number[root] = low[root] = len(number)
        stack.append(root)
        on_stack.add(root)
        while work:
            one, others = work[-1]
            for other in others:
                if other not in number:
                    number[other] = low[other] = len(number)
                    stack.append(other)
                    on_stack.add(other)
                    work.append((other, iter(after[other])))
                    break
                if other in on_stack:
                    low[one] = min(low[one], number[other])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[one])
                if low[one] == number[one]:
                    part = []
                    while not part or part[-1] != one:
                        part.append(stack.pop())
                        on_stack.discard(part[-1])
                    parts.append(part[::-1])
    return parts


def _steps(home, part, machine):
    """Permutations of the places in `home` by words that lead from it through this part and back. They make all others."""
    inside, ways, line = set(part), {home: home}, [home]  # ways[set]: where each state of `home` has gone
    steps = set()
    for one in line:
        for setting in range(4):
            way = tuple(machine.leads[state][setting] for state in ways[one])
            other = tuple(sorted(set(way)))
            if other not in inside:
                continue
            if other not in ways:
                ways[other] = way
                line.append(other)
            else:
                back = {state: place for place, state in enumerate(ways[other])}
                steps.add(tuple(back[state] for state in way))
    return steps - {tuple(range(len(home)))}


def _all_of(steps, size):
    everything = {tuple(range(size))}
    line = list(everything)
    for one in line:
        for step in steps:
            other = _then(one, step)
            if other not in everything:
                everything.add(other)
                line.append(other)
        if len(everything) > MOST_TURNS:
            raise OverflowError
    return frozenset(everything)


def _then(one, other):
    return tuple(other[place] for place in one)


def _undo(one):
    result = [0] * len(one)
    for place, to in enumerate(one):
        result[to] = place
    return tuple(result)


def _order_matters(steps):
    """The group of everything that's left if two turns are done, and then undone in the wrong order, with its steps."""
    size = len(steps[0])
    line = list({_then(_then(one, other), _then(_undo(one), _undo(other))) for one in steps for other in steps})
    made, turns = [], {tuple(range(size))}
    for one in line:
        if one in turns:
            continue
        made.append(one)
        turns = _all_of(made, size)
        line += [_then(_then(_undo(step), one), step) for step in steps]
    return turns, tuple(made) or (tuple(range(size)),)


def rounds_of(permutation):
    result, left = 1, set(range(len(permutation)))
    while left:
        start = place = left.pop()
        size = 1
        while (place := permutation[place]) != start:
            left.discard(place)
            size += 1
        result = result * size // gcd(result, size)
    return result


def primes_of(number):
    return tuple(
        one for one in range(2, number + 1) if number % one == 0 and all(one % other for other in range(2, one))
    )

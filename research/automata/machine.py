"""The smallest machine that says the same as a polymer."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.packed import packed

FAST = Path(__file__).parent / "fast" / "machine.c"
SETTINGS = ("nothing", "A", "B", "A and B")
ROOM = 5000  # states of the largest finite machine


@dataclass(frozen=True)
class Machine:
    """It starts in state 0.

    leads  leads[state][setting] is the next state
    says   what it says in each state
    """

    leads: tuple
    says: tuple

    def __len__(self):
        return len(self.leads)

    def run(self, word):
        state, said = 0, []
        for setting in word:
            state = self.leads[state][setting]
            said.append(self.says[state])
        return said


@dataclass
class Found:
    """machines  one for each polymer, or None if there's no end to its states
    exact     True if the neurons take finitely many values together, so that nothing was left to tests
    met       [polymer, step]: how many states come up within so many steps, or -1 if that's not known
    """

    machines: list
    exact: np.ndarray
    met: np.ndarray


def machines(polymers, steps=60, most=300, far=20000, length=32, block=500):
    """Where the neurons take at most `far` values together, this is exact.

    Otherwise states count as the same if they say the same in all futures of up to 5 steps, and in 76 long ones that drive
    every counter up or down for `length` steps. The machine then has to be right about 300 words of 700 steps. If it isn't,
    a future is added that tells two of its states apart. This stops at `most` states.
    """
    parts = [
        _some(polymers[start : start + block], steps, most, far, length) for start in range(0, len(polymers), block)
    ]
    return Found(
        [machine for part in parts for machine in part.machines],
        *(np.concatenate([getattr(part, name) for part in parts]) for name in ("exact", "met")),
    )


def _some(polymers, steps, most, far, length):
    count = len(polymers)
    states, exact = np.zeros(count, np.int32), np.zeros(count, np.int32)
    met = np.zeros((count, steps + 1), np.int32)
    leads, says, agrees = np.zeros((count, ROOM, 4), np.int32), np.zeros((count, ROOM)), np.zeros(count)
    arrays = map(pointer, (states, exact, met, leads, says, agrees))
    compiled(FAST).find_all(*packed(polymers), steps, most, ROOM, far, length, *arrays)
    assert states.max(initial=0) <= ROOM, "a finite machine has more states than there is room for"
    found = [
        smallest(Machine(tuple(map(tuple, leads[row, :size].tolist())), tuple(says[row, :size].tolist())))
        if size and right
        else None
        for row, (size, right) in enumerate(zip(states, agrees))
    ]
    return Found(found, exact.astype(bool), met)


def smallest(machine):
    """Merges states that no future tells apart, and numbers them in the order in which they come up."""
    group = _numbered(machine.says)
    while True:
        finer = _numbered(
            [(group[state], *(group[after] for after in leads)) for state, leads in enumerate(machine.leads)]
        )
        if max(finer) == max(group):
            break
        group = finer
    order, states = {group[0]: 0}, [0]
    for state in states:
        for after in machine.leads[state]:
            if group[after] not in order:
                order[group[after]] = len(order)
                states.append(after)
    leads = tuple(tuple(order[group[after]] for after in machine.leads[state]) for state in states)
    return Machine(leads, tuple(machine.says[state] for state in states))


def _numbered(values):
    numbers = {}
    return [numbers.setdefault(value, len(numbers)) for value in values]


def swapped(machine):
    """The same with A and B swapped."""
    turned = Machine(tuple((none, b, a, both) for none, a, b, both in machine.leads), machine.says)
    return smallest(turned)


def pattern(machine):
    """What stays the same if what is said is renamed, or if A and B are swapped: which states sound alike, and what leads
    where."""
    return min((one.leads, tuple(_numbered(one.says))) for one in (machine, swapped(machine)))

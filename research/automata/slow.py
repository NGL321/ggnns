"""A machine in slow motion: every setting stays until nothing changes any more, apart from a rhythm.

This leaves out all delays. What's left is logic: what the readout ends up doing for each setting, and what the machine
still knows about earlier ones.
"""

from dataclasses import dataclass

from research.automata.machine import Machine, smallest


@dataclass(frozen=True)
class Slow:
    """leads  leads[state][setting] is the state that it settles in. State 0 is where nothing has come yet
    says   what the readout does there: one number if it stays, or all numbers of its rhythm
    """

    leads: tuple
    says: tuple

    def __len__(self):
        return len(self.leads)

    @property
    def is_a_gate(self):
        """True if only the present setting matters."""
        return all(len({self.does(leads[setting], setting) for leads in self.leads}) == 1 for setting in range(4))

    def does(self, state, setting):
        return self.says[state], tuple(self.leads[state])


def slow(machine):
    settle = [_settled(machine, setting) for setting in range(4)]
    start = settle[0][0]
    numbers, line, leads, says = {(start, 0): 0}, [(start, 0)], [], []
    for state, last in line:
        leads.append([])
        says.append(_rhythm(machine, state, last))
        for setting in range(4):
            after = settle[setting][state], setting
            if after not in numbers:
                numbers[after] = len(line)
                line.append(after)
            leads[-1].append(numbers[after])
    merged = smallest(Machine(tuple(map(tuple, leads)), tuple(says)))
    return Slow(merged.leads, merged.says)


def _settled(machine, setting):
    """Where each state ends up if the setting stays for a number of steps that is a whole number of rounds for every
    rhythm: the power of this move that changes nothing when it's repeated."""
    move = [leads[setting] for leads in machine.leads]
    power = move
    for _ in range(100000):
        if all(power[power[state]] == power[state] for state in range(len(move))):
            return power
        power = [move[state] for state in power]
    raise OverflowError


def _rhythm(machine, state, setting):
    """What it says while the setting stays, from the same place in the round for all that differ only in that."""
    said, place = [], state
    while not said or place != state:
        said.append(machine.says[place])
        place = machine.leads[place][setting]
    short = next(
        size for size in range(1, len(said) + 1) if len(said) % size == 0 and said == said[:size] * (len(said) // size)
    )
    return min(tuple(said[turn:short] + said[:turn]) for turn in range(short))

"""Run a machine next to its polymer for thousands of steps, with whole numbers of any size.

The test words in fast/machine.c are 700 steps long, and they stop where a number doesn't fit into 128 bits. A pattern can
look like a circle for longer than that.
"""

import random

from research.given import STRONG, weights

STEPS = 3000


def right_for_long(polymer, machine, steps=STEPS, seed=0):
    """True if both say the same all the way, for every setting held and for a few random words."""
    chance = random.Random(seed)
    words = [[setting] * steps for setting in range(4)]
    for longest in (1, 3, 12, 100):
        word = []
        while len(word) < steps:
            word += [chance.randrange(4)] * chance.randint(1, longest)
        words.append(word[:steps])
    return all(_agrees(polymer, machine, word) for word in words)


def _agrees(polymer, machine, word):
    rows = _rows(polymer)
    values, state = [0] * len(rows), 0
    for setting in word:
        heard = (*values, setting & 1, setting >> 1, 1)
        after = []
        for wires, is_switch, controls in rows:
            total = 0
            for place, weight in wires:
                total += weight * heard[place]
            after.append(0 if is_switch and (total < 0 or any(heard[place] > 0 for place in controls)) else total)
        values, state = after, machine.leads[state][setting]
        if values[0] != machine.says[state]:
            return False
    return True


def _rows(polymer):
    matrix, switches = weights(polymer)
    result = []
    for row, is_switch in zip(matrix, switches):
        controls = [place for place, weight in enumerate(row) if is_switch and weight == -STRONG]
        result.append(
            (
                [(place, int(weight)) for place, weight in enumerate(row) if weight and place not in controls],
                bool(is_switch),
                controls,
            )
        )
    return result

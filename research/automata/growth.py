"""Machines that never end: how fast new states come up.

One counter that goes up by one gives about t different states after t steps. A counter that turns has two numbers, so
about t squared. If one counter adds up what another counts, it goes up to t squared itself, and both together have about
t to the power of 3 states. And if every past leaves a trace of its own, there are ever more by a constant factor.
"""

from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.packed import packed

FAST = Path(__file__).parent / "fast" / "machine.c"
STEPS = 60
FAR = 60000


def values_met(polymers, steps=STEPS, far=FAR):
    """[polymer, step]: how many different values its neurons take together within so many steps, or -1 beyond `far`."""
    met = np.zeros((len(polymers), steps + 1), np.int32)
    compiled(FAST).count_states(*packed(polymers), steps, far, pointer(met))
    return met


def power(met):
    """How often the number of states doubles if the time doubles: about 1 for t, 2 for t squared. The last two values."""
    last = np.flatnonzero(met > 0)[-1]
    result = []
    for at in (last - last // 4, last):
        result.append(np.log2(met[at] / met[at // 2]) / np.log2(at / (at // 2)))
    return result


def per_step(met):
    """By which factor the number of states grows per step at the end."""
    last = np.flatnonzero(met > 0)[-1]
    back = max(1, last // 3)
    return (met[last] / met[last - back]) ** (1 / back)

"""Four kinds of memory, told apart by how many situations a polymer has to tell apart as time goes on."""

import numpy as np

from research.information.explode import explodes
from research.information.measures import situations

WINDOW, SINCE, TALLY, RECORDING, UNCLEAR = "window", "since the last reset", "tally", "recording", "unclear"
STEPS = 20
TALLY_ADDS = (
    0.25  # bits in the last 30% of the steps. A single count, the slowest tally, adds log2(1 / 0.7) / 2 = 0.257
)
RESET_ADDS = 0.12


def memories(polymers):
    """(kind of memory, number of situations after each step, their bits) for every polymer."""
    number, bits = situations(polymers, STEPS)
    blow_up = explodes(polymers)
    kinds = np.array([_kind(*one) for one in zip(number, bits, blow_up)], dtype=object)
    open_cases = np.flatnonzero(kinds == UNCLEAR)
    if len(open_cases):  # look twice as far
        some = [polymers[place] for place in open_cases]
        further = situations(some, 2 * STEPS, most=4000)
        kinds[open_cases] = [_kind(*one) for one in zip(*further, blow_up[open_cases])]
    return kinds, number, bits


def _kind(number, bits, blows_up):
    last = np.flatnonzero(number >= 0)[-1]
    steps = len(number) - 1
    if last == steps and number[steps - 7 :].max() <= number[: steps - 7].max():
        return WINDOW
    if blows_up and (bits[last] - bits[max(0, last - 5)]) / min(5, last) > 0.15:
        return RECORDING
    if last < steps:
        return UNCLEAR if blows_up else TALLY
    added = bits[steps] - bits[round(0.7 * steps)]
    return TALLY if added >= TALLY_ADDS else SINCE if added < RESET_ADDS else UNCLEAR

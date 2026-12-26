"""Kinds of memory, told apart by how many situations a polymer has to tell apart as time goes on."""

import numpy as np

from research.information.explode import explodes
from research.information.measures import situations

NONE, WINDOW, MODES, RESET = "none", "window", "modes", "since a reset"
TALLY, RECORDING = "tally", "recording"
KINDS = (NONE, WINDOW, MODES, RESET, TALLY, RECORDING)
STEPS = 20

"""Bits that are added in the last 30% of the steps. A single count that adds up half of its signals adds
log2(1 / 0.7) / 2 = 0.26. If every second history locks the count, it's half of that. After 40 steps, 12 of
9,073 polymers are between 0.06 and 0.12."""
ADDS_UP = 0.09
CLEARLY_FLAT, CLEARLY_UP = 0.02, 0.26


def memories(polymers, as_weight=False):
    """(kind of memory, Situations) for every polymer.

    none           no signal ever makes a difference
    window         a signal matters for a fixed number of steps, and never after that
    modes          a fixed number of situations, but no limit on how long a signal can matter
    since a reset  ever more situations, but the bits level off, since something wipes the memory again and again
    tally          the bits grow like the logarithm of time: something is counted
    recording      the bits grow steadily: the order of the signals is kept
    """
    found = situations(polymers, STEPS, as_weight=as_weight)
    blow_up = explodes(polymers, as_weight)
    kinds = np.array([_kind(*one) for one in zip(found.number, found.bits, found.effect, blow_up)], dtype=object)
    open_cases = np.flatnonzero(kinds == None)
    if len(open_cases):  # look twice as far
        further = situations([polymers[place] for place in open_cases], 2 * STEPS, most=12000, as_weight=as_weight)
        kinds[open_cases] = [TALLY if _added(bits) >= ADDS_UP else RESET for bits in further.bits]
    return kinds, found


def _kind(number, bits, effect, blows_up):
    """None if it takes more steps to tell."""
    if effect >= -1:
        return MODES if effect == -1 else WINDOW if effect else NONE
    last = np.flatnonzero(number >= 0)[-1]
    added = _added(bits)
    if blows_up:
        return RECORDING if (bits[last] - bits[max(0, last - 5)]) / min(5, last) > 0.05 else RESET
    if last < len(number) - 1 or added >= CLEARLY_UP:
        return TALLY
    return RESET if added < CLEARLY_FLAT else None


def _added(bits):
    last = np.flatnonzero(bits >= 0)[-1]
    return bits[last] - bits[round(0.7 * last)]

"""What a polymer says, in whole numbers, and whether it repeats itself the way its hole says."""

import numpy as np

from research.given import weights


def answer(polymer, signals):
    """The readout after every step, exactly. Signals are whole numbers."""
    matrix, switches = weights(polymer)
    rows = [[(place, int(weight)) for place, weight in enumerate(row) if weight] for row in matrix]
    values, said = [0] * len(rows), []
    for a, b in zip(signals["A"], signals["B"]):
        heard = [*values, a, b, 1]
        values = [sum(weight * heard[place] for place, weight in row) for row in rows]
        values = [max(value, 0) if is_switch else value for value, is_switch in zip(values, switches)]
        said.append(values[0])
    return said


def tap(polymer, signal, steps=40):
    """The difference that a tap of one signal makes to the readout."""
    silence = {"A": [0] * steps, "B": [0] * steps}
    tapped = {**silence, signal: [1] + [0] * (steps - 1)}
    return np.subtract(answer(polymer, tapped), answer(polymer, silence))


def repeats(polymer, what, delay, sign):
    """Whether the answers to taps look like the hole.

    A loop:      what it holds comes back after `delay` steps, times `sign`, forever.
    Two routes:  a tap arrives twice, `delay` steps apart, the second time with `sign`.
    """
    taps = [heard for signal in "AB" if (heard := tap(polymer, signal)).any()]
    if what == "loop":
        return all((heard[12:] == sign * heard[12 - delay : -delay]).all() for heard in taps if heard[-12:].any())
    return any(_arrives_twice(heard, delay, sign) for heard in taps)


def _arrives_twice(heard, delay, sign):
    places = np.flatnonzero(heard)
    if delay == 0:
        return len(places) == 1 and abs(heard[places[0]]) == 2
    return len(places) == 2 and places[1] - places[0] == delay and heard[places[0]] * heard[places[1]] == sign

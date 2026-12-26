"""Many on/off parts at once, each with an A and a B of its own. They don't hear each other."""

from dataclasses import dataclass
from functools import cache

import numpy as np

from research.hiding.part import SOURCES
from research.hiding.parts import on_off
from research.hiding.running import run
from research.hiding.signals import on_and_off


@dataclass
class Crowd:
    parts: list
    between: np.ndarray  # neurons × neurons. Rows hear and columns send
    outside: np.ndarray  # neurons × (A and B of the first part, A and B of the second, ...)
    first: np.ndarray  # the neuron that is read out, for each part

    @property
    def neurons(self):
        return len(self.between)


def crowd(neurons, draw):
    """Parts at random, until there are at least this many neurons."""
    parts = []
    while sum(part.neurons for part in parts) < neurons:
        parts.append(quiet()[draw.integers(len(quiet()))])
    first = np.cumsum([0, *(part.neurons for part in parts)])
    between = np.zeros((first[-1], first[-1]), np.float32)
    outside = np.zeros((first[-1], 2 * len(parts)), np.float32)
    for number, part in enumerate(parts):
        here = slice(first[number], first[number + 1])
        between[here, here] = part.wires[:, : part.neurons]
        outside[here, 2 * number : 2 * number + 2] = part.wires[:, part.neurons : part.neurons + 2]
    return Crowd(parts, between, outside, first[:-1])


def busy_signals(parts, steps, busy, draw, length=10):
    """steps × (A and B of every part). Each part hears something for 10 steps, now and then.

    busy  how many of them do at the same time, on average
    """
    heard = np.zeros((steps, 2 * parts), np.float32)
    for number in range(parts):
        for start in np.flatnonzero(draw.random(steps - length) < busy / parts / length):
            for signal in (2 * number, 2 * number + 1):
                heard[start : start + length, signal] = on_and_off(draw, length)
    return heard


@cache
def quiet():
    """Parts that say nothing unless A or B is on, and in which no two neurons always say the same."""
    return [part for part in on_off() if not part.wires[:, -1].any() and _comes_to_rest(part) and _all_differ(part)]


def _history(part, heard):
    return np.concatenate(list(run(part.wires, part.respond, heard[None])))


def _comes_to_rest(part, steps=150):
    heard = _signals(steps)
    heard[steps // 2 :, :2] = 0
    return not _history(part, heard)[steps // 2 + 15 :].any()


def _all_differ(part, steps=150):
    said = _history(part, _signals(steps))
    return len(np.unique(said, axis=1).T) == part.neurons


def _signals(steps):
    draw = np.random.default_rng(3)
    heard = np.ones((steps, SOURCES))
    heard[:, 0], heard[:, 1] = on_and_off(draw, steps), on_and_off(draw, steps)
    return heard

"""Compare what single frames promise with what whole films do."""

from collections import Counter
from dataclasses import dataclass

import numpy as np

from research.switching.film import HELD, films, frame, wires_between_neurons
from research.switching.growth import growth_per_step, largest_eigenvalue, steps_until_gone, verdict


@dataclass(frozen=True)
class Film:
    """A film that keeps switching, for one period.

    shut       for every step, a bit for each neuron that is a switch and held shut
    frames     the largest eigenvalue of each frame
    average    that of their average. This one isn't a whole number, so it can be anything
    growth     by how much the whole film multiplies with each step
    gone       steps after which every nudge is gone, or None
    """

    polymer: int
    held: str
    begins: int
    shut: tuple
    frames: tuple
    average: float
    growth: float
    gone: int | None


def watch(polymers, as_weight=False):
    """(all films that keep switching, how many end on one frame, how many have no pattern that repeats)."""
    wires = [wires_between_neurons(polymer, as_weight) for polymer in polymers]
    result, still, irregular = [], Counter(), 0
    for setting, held in enumerate(HELD):
        found = films(polymers, setting, as_weight)
        irregular += int((found.period == 0).sum())
        for place in np.flatnonzero(found.period == 1):
            still[verdict(largest_eigenvalue(frame(wires[place], found.shut[place, 0])))] += 1
        for place in np.flatnonzero(found.period > 1):
            shut = tuple(found.shut[place, : found.period[place]].tolist())
            some = [frame(wires[place], one) for one in shut]
            growth = growth_per_step(some)
            result.append(
                Film(
                    polymer=int(place),
                    held=held,
                    begins=int(found.begins[place]),
                    shut=shut,
                    frames=tuple(map(largest_eigenvalue, some)),
                    average=float(np.abs(np.linalg.eigvals(np.mean(some, axis=0))).max()),
                    growth=growth,
                    gone=steps_until_gone(some) if growth == 0 else None,
                )
            )
    return result, still, irregular


def promised(film):
    """What the best single frame says would happen."""
    return verdict(max(film.frames))


def said_by_average(film):
    return "erases" if film.average < 1e-3 else "fades" if film.average < 1 - 1e-6 else verdict(film.average)

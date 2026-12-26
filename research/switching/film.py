"""One matrix for every step: the film of a polymer while its signals are held."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from research.compiled import compiled, pointer
from research.given import STRONG, weights
from research.packed import packed

FAST = Path(__file__).parent / "fast" / "film.c"
STEPS, LONGEST = 400, 60  # as in fast/film.c
HELD = ("nothing", "A", "B", "A and B")


@dataclass
class Films:
    """period  [polymer]: after how many steps the record of its switches repeats, or 0 if it doesn't
    begins   from which step on
    shut     [polymer, step]: a bit for each neuron that is a switch and held shut, for one period
    ran      steps until a value got too large, at most STEPS
    """

    period: np.ndarray
    begins: np.ndarray
    shut: np.ndarray
    ran: np.ndarray


def films(polymers, settings, as_weight=False):
    """`settings` is one setting that is held (1 for A plus 2 for B), or a list with one for each of the STEPS steps."""
    settings = np.broadcast_to(np.asarray(settings, np.int32), STEPS).copy()
    count = len(polymers)
    period, begins, ran = (np.zeros(count, np.int32) for _ in range(3))
    shut = np.zeros((count, LONGEST), np.int32)
    compiled(FAST).film_all(*packed(polymers, as_weight), *map(pointer, (settings, period, begins, shut, ran)))
    return Films(period, begins, shut, ran)


def wires_between_neurons(polymer, as_weight=False):
    """Rows hear. Where a switch is on or off, its control isn't a weight, so it's left out."""
    matrix, switches = weights(polymer)
    inner = np.array(matrix[:, : len(switches)], dtype=np.int64)
    return inner if as_weight else np.where(inner == -STRONG, 0, inner)


def frame(wires, shut):
    """The matrix in use while these switches are held shut: their rows are empty."""
    rows = np.array([not shut >> row & 1 for row in range(len(wires))])
    return wires * rows[:, None]

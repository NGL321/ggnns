"""Let many on/off neurons talk through a cable with fewer wires than there are neurons."""

import numpy as np

from research.hiding.cut import behind, standing_out
from research.hiding.units import usual


def through_a_cable(crowd, wires, draw):
    """Each neuron speaks into the whole cable, in a direction of its own. Whoever hears it listens in that direction.

    Gives the matrix from neuron to neuron. Directions of different neurons overlap a little, so everybody hears a bit
    of everybody.
    """
    directions = draw.standard_normal((wires, crowd.neurons))
    directions /= np.linalg.norm(directions, axis=0)
    return (crowd.between @ directions.T @ directions).astype(np.float32)


def parts_behind(between, crowd):
    """Which parts are there again, if everything is cut that could be an overlap?"""
    overlaps = np.maximum(usual(between, axis=1), 1e-6)  # a neuron that only hears signals has none
    wires = standing_out(np.hstack([between, crowd.outside]) / overlaps[:, None])
    return np.array([_is_there(crowd, number, behind(first, wires)) for number, first in enumerate(crowd.first)])


def _is_there(crowd, number, found):
    part, first = crowd.parts[number], crowd.first[number]
    if not np.array_equal(found.neurons, np.arange(first, first + part.neurons)):
        return False
    expected = np.zeros_like(found.wires)
    expected[:, : part.neurons] = part.wires[:, : part.neurons]
    signals = part.neurons + 2 * number
    expected[:, signals : signals + 2] = part.wires[:, part.neurons : part.neurons + 2]
    return np.array_equal(found.wires, expected)

"""Hide a straight part by turning its coordinates. Every neuron then says a mix of what the old ones said."""

from dataclasses import dataclass

import numpy as np


@dataclass
class Turned:
    wires: np.ndarray  # neurons × (neurons + 3)
    readout: np.ndarray  # the direction in which the answer is read


def random_turn(size, draw):
    """Every turn is equally likely."""
    turn, sizes = np.linalg.qr(draw.standard_normal((size, size)))
    return turn * np.sign(np.diag(sizes))


def turn(part, draw):
    around = random_turn(part.neurons, draw)
    between, outside = part.wires[:, : part.neurons], part.wires[:, part.neurons :]
    return Turned(np.hstack([around @ between @ around.T, around @ outside]), around[:, 0])

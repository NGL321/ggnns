"""What a neuron can do with its total."""

import numpy as np


def straight(total):
    return total


def relu(total):
    return np.maximum(total, 0)


def square(total):
    return total * total


RESPONSES = {
    "straight": straight,
    "relu": relu,
    "square": square,
    "tanh": np.tanh,
}

"""Fold a deep network into a loop: line up its layers, and take their average."""

from dataclasses import dataclass

import numpy as np
from scipy.optimize import linear_sum_assignment


@dataclass
class Folded:
    average: np.ndarray  # neurons × (neurons + 3): one layer that stands for all
    places: np.ndarray  # copies × neurons: which neuron of each layer takes which place in it
    shared: float  # how much of all weight, squared, the average explains


def line_up(layers, draw, tries=10, rounds=50):
    """The best of several tries. Each starts with another layer as the first guess."""
    starts = draw.permutation(len(layers))[:tries]
    return max((_from(layers, start, rounds) for start in starts), key=lambda folded: folded.shared)


def _from(layers, start, rounds):
    """Match every layer with the average, then take the average again, until nothing changes.

    At first, only what the neurons hear from outside can be compared.
    """
    copies, neurons, columns = layers.shape
    average = np.zeros((neurons, columns))
    average[:, neurons:] = layers[start][:, neurons:]
    places = np.tile(np.arange(neurons), (copies, 1))
    for turn in range(rounds):
        before = places.copy()
        for layer in range(copies):
            places[layer] = _match(layers, places, average, layer, only_outside=turn == 0)
        average = _average(layers, places)
        if turn and (places == before).all():
            break
    explained = copies * np.sum(average**2) / np.sum(layers**2)
    return Folded(average, places, explained)


def _match(layers, places, average, layer, only_outside):
    """Which neuron of this layer fits which place best, from what it hears and from who listens to it?"""
    neurons = layers.shape[1]
    fit = layers[layer][:, neurons:] @ average[:, neurons:].T
    if not only_outside:
        if layer > 0:
            fit += layers[layer][:, places[layer - 1]] @ average[:, :neurons].T
        if layer + 1 < len(layers):
            fit += layers[layer + 1][places[layer + 1], :neurons].T @ average[:, :neurons]
    neuron, place = linear_sum_assignment(fit, maximize=True)
    return neuron[np.argsort(place)]


def _average(layers, places):
    """Layer by layer in the order of the average. What the first layer hears from before is left out."""
    neurons = layers.shape[1]
    average = np.zeros(layers.shape[1:])
    average[:, neurons:] = np.mean([layer[here, neurons:] for layer, here in zip(layers, places)], axis=0)
    pairs = zip(layers[1:], places[1:], places[:-1])
    average[:, :neurons] = np.mean([layer[np.ix_(here, before)] for layer, here, before in pairs], axis=0)
    return average

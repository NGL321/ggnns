"""Recognize the pattern behind a list of wires."""

from math import prod

import numpy as np

from ..rules import Axis, Listed, combine, copy
from .candidates import candidates


def find_rules(wires, senders, listeners):
    """The simplest axes that give exactly these wires, and the weight ID behind each number.

    wires.number holds weight IDs here. If no pattern fits, the answer is a single axis that
    lists the wires.
    """
    order = np.lexsort((wires.sender, wires.listener))
    wires = type(wires)(*(column[order] for column in wires))
    weight_ids, numbers = np.unique(wires.number, return_inverse=True)
    for axes in candidates(senders, listeners, len(weight_ids)):
        found = _match(axes, wires, len(weight_ids))
        if found is not None:
            return _without_single_steps(axes), found
    listed = Listed(wires.listener, wires.sender, numbers)
    return [Axis(senders, listeners, listed)], weight_ids


def _without_single_steps(axes):
    """Leave out axes that only go from one neuron to one neuron, unless that's all there is."""
    return [axis for axis in axes if (axis.senders, axis.listeners) != (1, 1)] or [Axis(1, 1, copy)]


def _match(axes, wires, weight_count):
    """The weight ID behind each number if the axes give exactly these wires, or None."""
    if prod(axis.wire_count() for axis in axes) != len(wires.number):
        return None
    given = combine(axes)
    if len(np.unique(given.number)) != weight_count:
        return None
    order = np.lexsort((given.sender, given.listener))
    listener, sender, number = (column[order] for column in given)
    if (listener != wires.listener).any() or (sender != wires.sender).any():
        return None
    weight_ids = np.full(prod(axis.number_count() for axis in axes), wires.number[0])
    weight_ids[number] = wires.number
    return weight_ids if (weight_ids[number] == wires.number).all() else None

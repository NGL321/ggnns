"""Compute what a flat graph does."""

import numpy as np

from .find_levels import find_levels
from .responses import RESPONSES


def run(flat, inputs, steps=1, start=None):
    """The value of every neuron after each step, one row per step.

    inputs   {name: values}, held all the time, including just before the first step, or a list
             with one such dictionary per step
    start    the values just before the first step; all zero if left out
    """
    size = len(flat.names)
    weights = flat.wire_weights()
    pushes = flat.push_values()
    responses = np.array(flat.responses)
    levels = find_levels(flat)
    order = [np.flatnonzero(levels == level) for level in range(levels.max() + 1)]
    wires_into = [np.flatnonzero(~flat.next & (levels[flat.listeners] == level)) for level in range(len(order))]
    from_last_step = np.flatnonzero(flat.next)

    def hear(values, wires):
        """The total that each neuron hears through some of the wires."""
        signals = weights[wires] * values[flat.senders[wires]]
        return np.bincount(flat.listeners[wires], signals, minlength=size)

    def hold(values, given):
        for name, signals in given.items():
            values[flat.where(name)] = np.ravel(signals)

    values = np.zeros(size) if start is None else np.array(start, dtype=float)
    if isinstance(inputs, dict):
        hold(values, inputs)
        inputs = [inputs] * steps
    history = []
    for step in range(steps):
        totals = pushes + hear(values, from_last_step)
        values = np.zeros(size)
        for neurons, wires in zip(order, wires_into):
            totals += hear(values, wires)
            for response in set(responses[neurons]):
                chosen = neurons[responses[neurons] == response]
                values[chosen] = RESPONSES[response](totals[chosen])
            hold(values, inputs[step])
        history.append(values)
    return np.array(history)

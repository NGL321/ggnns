"""The order in which neurons can be computed."""

import numpy as np


def find_levels(flat):
    """Each neuron's level: one more than the highest level it hears within a step.

    Only wires that act within a step count. If those form a loop, there is no order, and
    this raises ValueError.
    """
    now = ~flat.next
    senders, listeners = flat.senders[now], flat.listeners[now]
    levels = np.zeros(len(flat.names), dtype=int)
    for _ in range(len(flat.names) + 1):
        raised = levels.copy()
        np.maximum.at(raised, listeners, levels[senders] + 1)
        if (raised == levels).all():
            return levels
        levels = raised
    raise ValueError("some wires form a loop within one step; mark one of its cables next=True")

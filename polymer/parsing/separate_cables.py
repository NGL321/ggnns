"""Tell apart cables that run between the same two rows."""

import numpy as np

from .find_rules import find_rules


def separate_cables(wires, senders, listeners):
    """The rules behind some wires, as (axes, weight IDs), one per cable.

    Usually, that's one cable. But if no rule fits all the wires, there may be several cables on
    top of each other. Then the wires are sorted by how often their weight is used, because
    every rule uses each of its weights about equally often.
    """
    axes, weight_ids = find_rules(wires, senders, listeners)
    if axes[0].rule.kind != "listed":
        return [(axes, weight_ids)]

    _, numbers, uses = np.unique(wires.number, return_inverse=True, return_counts=True)
    uses = uses[numbers]
    separate = []
    for count in np.unique(uses):
        some = type(wires)(*(column[uses == count] for column in wires))
        separate.append(find_rules(some, senders, listeners))
    if any(axes[0].rule.kind == "listed" for axes, _ in separate):
        return [(axes, weight_ids)]
    return separate

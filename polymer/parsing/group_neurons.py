"""Decide which neurons belong together."""

from collections import defaultdict

import numpy as np

from .number_groups import number_groups


def group_neurons(flat, counting):
    """A group number for each neuron.

    counting   for each neuron, whether it matters how many wires it hears a group through

    Neurons start out grouped by how they respond. Then groups are split, over and over, until
    all neurons of a group hear the same groups. Whenever that settles, each group is also cut
    where the set of groups that hear it changes.
    """
    groups = number_groups(zip(flat.responses, flat.pushes >= 0, flat.tops.tolist()))
    kinds = zip(flat.next.tolist(), flat.fixed[flat.weight_ids].tolist(), np.sign(flat.wire_weights()).tolist())
    wires = list(zip(flat.senders.tolist(), flat.listeners.tolist(), kinds))
    while True:
        hears, heard_by = _neighbors(groups, wires, counting)
        split = number_groups(zip(groups.tolist(), hears))
        if split.max() == groups.max():
            split = _cut_by_listeners(split, heard_by)
            if split.max() == groups.max():
                return split
        groups = split


def _neighbors(groups, wires, counting):
    """For each neuron, the groups it hears, and the groups that hear it.

    Wires are kept apart by when they act and whether they are fixed. Their weights don't count,
    with one exception: if a neuron hears a group through a single fixed wire, it matters
    whether that wire excites or inhibits.
    """
    signs = [defaultdict(list) for _ in groups]
    heard_by = [set() for _ in groups]
    for sender, listener, (next, fixed, sign) in wires:
        signs[listener][groups[sender], next, fixed].append(sign)
        heard_by[sender].add(groups[listener])
    hears = [
        frozenset(
            (kind, found[0] if kind[2] and len(found) == 1 else None, len(found) if counts else None)
            for kind, found in heard.items()
        )
        for heard, counts in zip(signs, counting)
    ]
    return hears, [frozenset(some) for some in heard_by]


def _cut_by_listeners(groups, heard_by):
    """Split a group whose neurons have different listeners, if that gives whole stretches.

    A split that would give stripes, such as every second neuron, is left alone: the stripes
    are better described by a rule. A neuron that nobody hears stays with the one before it.
    """
    stretch_of = [None] * len(groups)
    for group in range(groups.max() + 1):
        neurons = np.flatnonzero(groups == group).tolist()
        listeners = [heard_by[neuron] for neuron in neurons]
        for place in range(1, len(listeners)):
            listeners[place] = listeners[place] or listeners[place - 1]
        changes = sum(before != after for before, after in zip(listeners, listeners[1:]))
        if changes + 1 == len(set(listeners)):
            for neuron, stretch in zip(neurons, listeners):
                stretch_of[neuron] = stretch
    return number_groups(zip(groups.tolist(), stretch_of))

"""Flat graph to rows and cables."""

import numpy as np

from ..building import Neurons
from ..rules import Wires
from .block import Block
from .group_neurons import group_neurons
from .row import Row
from .row_cable import RowCable
from .separate_cables import separate_cables


def find_rows(flat):
    """Group neurons that are wired alike, and find the simplest rule for each cable between groups.

    At first, it doesn't matter how many wires a neuron has, because neurons at the edge of an
    image have fewer. Where that leaves cables without a rule, the rows are split by the number
    of wires as well, as long as that makes the network simpler to describe.

    Returns the whole network as one block of rows, and the list of cables.
    """
    counting = np.zeros(len(flat.names), dtype=bool)
    best = _group(flat, counting)
    while True:
        rows, cables = best
        unclear = [cable.target.members for cable in cables if _is_listed(cable)]
        counting = counting.copy()
        for members in unclear:
            counting[members] = True
        finer = _group(flat, counting) if unclear else best
        if _description_size(*finer) >= _description_size(*best):
            return Block(rows), cables
        best = finer


def _group(flat, counting):
    groups = group_neurons(flat, counting)
    members = [np.flatnonzero(groups == group) for group in range(groups.max() + 1)]
    rows = [Row(neurons, _describe_neurons(flat, neurons)) for neurons in members]
    return rows, _find_cables(flat, groups, rows)


def _is_listed(cable):
    return cable.axes[0].rule.kind == "listed"


def _description_size(rows, cables):
    """Rows and cables, where a listed cable counts as much as all of its wires."""
    return len(rows) + sum(cable.wire_count() if _is_listed(cable) else 1 for cable in cables)


def _describe_neurons(flat, members):
    first = members[0]
    return Neurons((len(members),), flat.responses[first], _find_push(flat, members), float(flat.tops[first]))


def _find_push(flat, members):
    """None, a number if the pushes are fixed and equal, or "each"."""
    push_ids = flat.pushes[members]
    if push_ids[0] < 0:
        return None
    values = np.unique(flat.weights[push_ids])
    return float(values[0]) if flat.fixed[push_ids].all() and len(values) == 1 else "each"


def _find_cables(flat, groups, rows):
    """The cables between rows, kept apart by when the wires act and whether they are fixed."""
    if not len(flat.senders):
        return []
    place = np.empty(len(groups), dtype=int)
    for row in rows:
        place[row.members] = np.arange(len(row.members))
    fixed = flat.fixed[flat.weight_ids]
    keys = np.stack([groups[flat.senders], groups[flat.listeners], flat.next, fixed], axis=1)
    found, cable_of = np.unique(keys, axis=0, return_inverse=True)
    cables = []
    for number, (source, target, next, is_fixed) in enumerate(found):
        chosen = np.flatnonzero(cable_of == number)
        wires = Wires(place[flat.listeners[chosen]], place[flat.senders[chosen]], flat.weight_ids[chosen])
        for axes, weight_ids in separate_cables(wires, len(rows[source].members), len(rows[target].members)):
            weights = flat.weights[weight_ids] if is_fixed else None
            cables.append(RowCable(rows[source], rows[target], axes, bool(next), weights, weight_ids))
    return cables

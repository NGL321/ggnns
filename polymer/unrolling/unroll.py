"""Shape to flat graph."""

import numpy as np

from ..storing import Flat
from .expand import expand


def unroll(shape, seed=0):
    """Write out every neuron and every wire. Learned weights start random, from `seed`."""
    blueprint = expand(shape)
    random = np.random.default_rng(seed)
    layers, links, blocks = blueprint.layers, blueprint.links, blueprint.weights
    wires = [link.wires() for link in links]
    senders, listeners, weight_ids, next = (_join(column) for column in zip(*wires)) if wires else [_join([])] * 4
    return Flat(
        names=[name for layer in layers for name in layer.neuron_names()],
        responses=[layer.response for layer in layers for _ in range(len(layer))],
        pushes=_join([layer.pushes() for layer in layers]),
        tops=np.repeat([float(layer.top) for layer in layers], [len(layer) for layer in layers]),
        senders=senders,
        listeners=listeners,
        weight_ids=weight_ids,
        next=next.astype(bool),
        weights=_join([block.fill(random) for block in blocks]).astype(float),
        fixed=_join([np.broadcast_to(block.fixed, block.count) for block in blocks]).astype(bool),
    )


def _join(columns):
    return np.concatenate(columns) if len(columns) else np.zeros(0, dtype=int)

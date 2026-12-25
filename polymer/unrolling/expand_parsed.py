"""Parsed shape to blueprint."""

from .expansion import Expansion
from .weight_block import WeightBlock


def expand_parsed(shape):
    """The blueprint of a parsed shape, with the names and weights it was parsed from."""
    blueprint = Expansion(shape).blueprint
    flat, originals = shape.flat, shape.originals
    for layer in blueprint.layers:
        positions = originals.neurons[layer.name]
        layer.names = [flat.names[position] for position in positions]
        if layer.push_ids is not None:
            layer.push_ids = flat.pushes[positions]
    for link in blueprint.links:
        link.weight_ids = originals.weight_ids[link.origin]
    blueprint.weights = [WeightBlock(len(flat.weights), values=flat.weights, fixed=flat.fixed)]
    blueprint.weight_count = len(flat.weights)
    return blueprint

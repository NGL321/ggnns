"""The size of a network."""

from .expand import expand


def count(shape):
    """How many neurons, wires and learned weights a shape has.

    Nothing is unrolled, so this works for networks far too large to write out.
    """
    blueprint = expand(shape)
    return {
        "neurons": blueprint.neuron_count,
        "wires": sum(link.wire_count() for link in blueprint.links),
        "learned": sum(block.learned_count() for block in blueprint.weights),
    }

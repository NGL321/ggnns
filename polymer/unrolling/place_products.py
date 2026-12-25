"""Multiply neurons by other neurons."""

import numpy as np

from ..rules import Axis, Listed, combine


def place_products(blueprint, cable, source, target, factors, prefix, group):
    """Stand in for a cable whose weights are the values of other neurons.

    blueprint        where to add the products
    source, target   the neurons at the ends of the cable
    factors          the neurons whose values are the weights
    prefix, group    where the cable sits

    A wire from u to v with weight neuron w becomes two squaring neurons, because
    u * w = ((u + w)^2 - (u - w)^2) / 4
    """
    name = _free_name(blueprint, cable, group)
    products = blueprint.add_group(name, "Products", group)
    wires = combine(cable.axes)
    product = np.arange(len(wires.sender))
    shared = np.zeros_like(product)

    def fixed(value):
        return blueprint.add_weights(1, values=value, fixed=True)

    def link(start, end, listener, sender, weight, **details):
        axis = Axis(len(start), len(end), Listed(listener, sender, shared))
        blueprint.add_link(start, end, [axis], weight, **details)

    one = fixed(1)
    for label, sign, back in ("sum", one, fixed(1 / 4)), ("difference", fixed(-1), fixed(-1 / 4)):
        square = blueprint.add_layer(f"{prefix}{name}.{label}", products, product.shape, "square")
        link(source, square, product, wires.sender, one, next=cable.next)
        link(factors, square, product, wires.number, sign, sets_weights=True)
        link(square, target, wires.listener, product, back)


def _free_name(blueprint, cable, group):
    """Name the products after the cable, and tell apart two cables with the same ends."""
    base = f"{'_'.join(cable.source)}_to_{'_'.join(cable.target)}"
    taken = {other.name for other in blueprint.groups if other.parent == group}
    name, number = base, 2
    while name in taken:
        name, number = f"{base}_{number}", number + 1
    return name

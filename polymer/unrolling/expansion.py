"""The walk through a shape that produces its blueprint."""

from math import prod, sqrt

from ..building import PlacedShape
from ..rules import Axis, copy, every
from .blueprint import Blueprint
from .bundle import Bundle
from .fresh_weights import FreshWeights
from .place_products import place_products
from .predicted_weights import PredictedWeights
from .shared_weights import SharedWeights


class Expansion:
    """Places shapes inside shapes until only layers and links are left.

    `weights` is whatever hands out the weights at that point: FreshWeights, SharedWeights
    or PredictedWeights.
    """

    def __init__(self, shape):
        self.blueprint = Blueprint()
        self.place(shape, prefix="", group=None, plugs={}, weights=FreshWeights(self.blueprint))

    def place(self, shape, prefix, group, plugs, weights):
        """Place one shape. Returns the neurons behind each vertex, as {name: Bundle}.

        A vertex with a shape inside gets a dictionary of its own.
        """
        ends = {}
        for name, vertex in shape.vertices.items():
            if isinstance(vertex, PlacedShape):
                ends[name] = self.place_inner(name, vertex, ends, prefix, group, weights)
            elif vertex.open and name in plugs:
                ends[name] = plugs[name]
            else:
                ends[name] = self.place_neurons(prefix + name, group, vertex, weights)
        for number, cable in enumerate(shape.cables):
            self.place_cable(cable, ends, (prefix, number), group, weights)
        return ends

    def place_inner(self, name, vertex, ends, prefix, group, weights):
        """Place a shape that sits inside another, once or once per copy."""
        plugs = {end: _find(ends, reference.path) for end, reference in vertex.plugs.items()}
        if vertex.weights_from:
            weights = PredictedWeights(_find(ends, vertex.weights_from.path), weights)
        inner_group = self.blueprint.add_group(
            name, vertex.shape.name, group, copies=vertex.copies, shared=bool(vertex.copies) and not vertex.own
        )
        if vertex.copies:
            placed = self.place_copies(name, vertex, plugs, prefix, inner_group, weights)
        else:
            placed = self.place(vertex.shape, f"{prefix}{name}.", inner_group, plugs, weights)
        if vertex.weights_from:
            weights.check_all_used(prefix + name)
        return placed

    def place_copies(self, name, vertex, plugs, prefix, group, weights):
        """Place several copies side by side, and join their ends."""
        shared = SharedWeights(weights)
        plugs = {end: neurons.split(vertex.copies) for end, neurons in plugs.items()}
        copies = []
        for number in range(vertex.copies):
            shared.start_copy()
            copies.append(
                self.place(
                    vertex.shape,
                    f"{prefix}{name}{number}.",
                    self.blueprint.add_group(f"{name}{number}", vertex.shape.name, group),
                    {end: parts[number] for end, parts in plugs.items()},
                    weights if vertex.own else shared,
                )
            )
        return _join_ends(copies)

    def place_neurons(self, name, group, vertex, weights):
        """Place a row of neurons, with their constant inputs."""
        size, push = vertex.size, vertex.push
        if push is None:
            push_ids = None
        elif push == "each":
            push_ids = weights.learned(prod(size), values=0)
        elif push == "first":
            push_ids = weights.learned(size[0], values=0)
        else:
            push_ids = weights.fixed(1, push)

        predicted = isinstance(push_ids, Bundle)
        layer = self.blueprint.add_layer(
            name, group, size, vertex.response, vertex.top, push_ids=None if predicted else push_ids
        )
        if predicted:
            repeats = len(layer) // len(push_ids)
            axes = [Axis(len(push_ids), len(push_ids), copy), Axis(1, repeats, every)]
            self.blueprint.add_link(push_ids, layer, axes, weights.fixed(1, 1), sets_weights=True)
        return layer

    def place_cable(self, cable, ends, origin, group, weights):
        """Place a cable, or the products that stand in for it if its weights are predicted."""
        source, target = _find(ends, cable.source), _find(ends, cable.target)
        numbers = prod(axis.number_count() for axis in cable.axes)
        if cable.fixed is not None:
            weight_ids = weights.fixed(numbers, cable.fixed)
        else:
            wires_each = prod(axis.wire_count() / axis.listeners for axis in cable.axes)
            weight_ids = weights.learned(numbers, scale=1 / sqrt(wires_each or 1))

        if isinstance(weight_ids, Bundle):
            place_products(self.blueprint, cable, source, target, weight_ids, origin[0], group)
        else:
            self.blueprint.add_link(source, target, cable.axes, weight_ids, next=cable.next, origin=origin)


def _join_ends(copies):
    """Put the same end of every copy together. Ends of shapes inside have dictionaries of their own."""
    return {
        end: Bundle.join(ends[end] for ends in copies)
        if isinstance(neurons, Bundle)
        else _join_ends([ends[end] for ends in copies])
        for end, neurons in copies[0].items()
    }


def _find(ends, path):
    """Follow a reference's path to its neurons."""
    for name in path:
        ends = ends[name]
    return ends

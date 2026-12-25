"""What the page needs to know about a network."""

import numpy as np

from ..building import describe
from ..parsing import monomers, parse
from ..recursion import find_recursions
from ..storing import Flat
from ..unrolling import count, expand, unroll
from .arrange import arrange
from .find_weights import find_weights
from .rule_data import rule_data


def network_data(name, network):
    """A network as plain lists and dictionaries, taken from its blueprint.

    Wires are not listed, only the rules that make them, so this stays small for networks of
    any size.
    """
    if isinstance(network, Flat):
        shape = parse(network)
        flat = unroll(shape)
    elif isinstance(network, tuple):
        shape, flat = network
    else:
        shape, flat = network, None

    blueprint = expand(shape)
    names = monomers(flat) if flat else None
    return {
        "name": name,
        "counts": count(shape),
        "recursions": [str(recursion) for recursion in find_recursions(shape)],
        "text": describe(shape, deep=True),
        "groups": [vars(group) for group in blueprint.groups],
        "layers": [_layer_data(layer, blueprint, flat, names) for layer in blueprint.layers],
        "links": [_link_data(link, blueprint, flat) for link in blueprint.links],
    }


def _layer_data(layer, blueprint, flat, names):
    name = _layer_name(layer)
    data = {
        "name": name,
        "label": name if layer.group is None else name.split(".")[-1],
        "group": layer.group,
        "first": layer.first,
        "size": arrange(layer, blueprint.links),
        "response": layer.response,
        "note": layer.note,
        "push": None,
        "monomers": None,
        "names": layer.names,
    }
    if layer.push_ids is not None:
        data["push"] = _weight_data(layer.push_ids, blueprint, flat)
    if names:
        data["monomers"] = [" + ".join(names[layer.first + place]) for place in range(len(layer))]
    return data


def _layer_name(layer):
    """The layer's own name, or, after parsing, the name its neurons had before."""
    rows = {name.split("[")[0] for name in layer.names or [layer.name]}
    return rows.pop() if len(rows) == 1 else layer.name


def _link_data(link, blueprint, flat):
    return {
        "source": [[stretch.start, stretch.stop] for stretch in link.source.stretches],
        "target": [[stretch.start, stretch.stop] for stretch in link.target.stretches],
        "axes": [
            {
                "senders": axis.senders,
                "listeners": axis.listeners,
                "wires": axis.wire_count(),
                "numbers": axis.number_count(),
                "rule": rule_data(axis.rule),
            }
            for axis in link.axes
        ],
        "wires": link.wire_count(),
        "next": link.next,
        "setsWeights": link.sets_weights,
        "weights": _weight_data(link.weight_ids, blueprint, flat),
    }


def _weight_data(weight_ids, blueprint, flat):
    """How many weights, whether they are fixed, and their values if they are known."""
    values, fixed = find_weights(weight_ids, blueprint, flat)
    return {
        "count": len(np.unique(weight_ids)) if isinstance(weight_ids, np.ndarray) else len(weight_ids),
        "fixed": fixed,
        "values": None if values is None else [float(f"{value:.4g}") for value in values],
    }

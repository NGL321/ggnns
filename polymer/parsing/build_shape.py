"""Blocks to shape."""

from dataclasses import replace

import numpy as np

from ..building import Cable, PlacedShape, Shape, describe
from .cables_in import cables_in
from .row import Row
from .rule_key import rule_key
from .strip_copies import strip_copies


def build_shape(block, cables, shape, monomers, known=None):
    """Fill a shape with what's in a block.

    shape      the empty shape to fill
    monomers   the monomer name of every neuron in the flat graph
    known      the shapes that are finished already, so that equal blocks share one
    """
    known = {} if known is None else known
    around = block.copies_around()
    for name, part in zip(block.names, block.parts):
        if isinstance(part, Row):
            size = len(part.members) // around
            shape.vertices[name] = replace(
                part.neurons, size=(size,) if size > 1 else (), note=_tally(monomers, part.members)
            )
        else:
            inner = build_shape(part, cables, Shape(part.shape), monomers, known)
            shape.vertices[name] = PlacedShape(inner, part.copies, part.own)
    for cable in cables_in(block, cables):
        axes, _ = strip_copies(cable.axes, around)
        fixed = None if cable.fixed is None else cable.fixed[: _number_count(axes)]
        shape.cables.append(Cable(_path(block, cable.source), _path(block, cable.target), axes, cable.next, fixed))
    weights = [None if cable.fixed is None else cable.fixed.tobytes() for cable in shape.cables]
    rules = [rule_key(axis.rule, exact=True) for cable in shape.cables for axis in cable.axes]
    inner = [id(vertex.shape) for vertex in shape.vertices.values() if isinstance(vertex, PlacedShape)]
    return known.setdefault(f"{describe(shape)} {rules} {weights} {inner}", shape)


def _number_count(axes):
    return int(np.prod([axis.number_count() for axis in axes]))


def _path(block, row):
    return tuple(part.parent.names[part.parent.parts.index(part)] for part in block.path_to(row))


def _tally(monomers, members):
    """["mixer", "switch", "mixer"] becomes "2 mixer, 1 switch"."""
    names = [monomers[neuron] for neuron in members]
    return ", ".join(f"{names.count(name)} {name}" for name in dict.fromkeys(names))

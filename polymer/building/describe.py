"""A shape as text."""

from .describe_vertex import describe_vertex
from .shapes_inside import shapes_inside


def describe(shape, deep=False):
    """One line per vertex and one per cable.

    With `deep`, every shape used inside this one is described once as well. Shapes with the
    same name count as one.
    """
    parts = [_describe_one(shape)]
    if deep:
        by_name = {inner.name: inner for inner in reversed(shapes_inside(shape))}
        parts += [_describe_one(inner) for inner in reversed(by_name.values())]
    return "\n\n".join(parts)


def _describe_one(shape):
    lines = [shape.name]
    lines += [f"  {name}: {describe_vertex(vertex)}" for name, vertex in shape.vertices.items()]
    lines += [f"  {_describe_cable(cable)}" for cable in shape.cables]
    return "\n".join(lines)


def _describe_cable(cable):
    source, target = ".".join(cable.source), ".".join(cable.target)
    text = f"{source} -[{cable.rules}]-> {target}"
    if cable.next:
        text += " next"
    if cable.fixed is not None:
        text += " fixed"
    return text

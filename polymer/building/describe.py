"""A shape as text."""

from .neurons import Neurons


def describe(shape, deep=False):
    """One line per vertex and one per cable.

    With `deep`, every shape used inside this one is described once as well.
    """
    parts = [_describe_one(shape)]
    if deep:
        parts += [_describe_one(inner) for inner in _shapes_inside(shape)]
    return "\n\n".join(parts)


def _describe_one(shape):
    lines = [shape.name]
    lines += [f"  {name}: {_describe_vertex(vertex)}" for name, vertex in shape.vertices.items()]
    lines += [f"  {_describe_cable(cable)}" for cable in shape.cables]
    return "\n".join(lines)


def _describe_vertex(vertex):
    if isinstance(vertex, Neurons):
        size = "x".join(str(length) for length in vertex.size) or "1"
        kind = "open" if vertex.open else vertex.response
        note = f"  ({vertex.note})" if vertex.note else ""
        return f"{size} {kind}{note}"
    copies = f"{vertex.copies} x " if vertex.copies else ""
    details = [f"{end} = {reference}" for end, reference in vertex.plugs.items()]
    if vertex.own:
        details.append("own weights")
    if vertex.weights_from:
        details.append(f"weights from {vertex.weights_from}")
    note = f"  ({', '.join(details)})" if details else ""
    return f"{copies}{vertex.shape.name}{note}"


def _describe_cable(cable):
    source, target = ".".join(cable.source), ".".join(cable.target)
    text = f"{source} -[{cable.rules}]-> {target}"
    if cable.next:
        text += " next"
    if cable.fixed is not None:
        text += " fixed"
    return text


def _shapes_inside(shape):
    """Every different shape used inside, nearest first."""
    found = {}
    waiting = [shape]
    while waiting:
        for vertex in waiting.pop(0).vertices.values():
            if isinstance(vertex, Neurons) or vertex.shape.name in found:
                continue
            found[vertex.shape.name] = vertex.shape
            waiting.append(vertex.shape)
    return list(found.values())

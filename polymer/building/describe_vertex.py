"""One vertex as text."""

from .neurons import Neurons


def describe_vertex(vertex):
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

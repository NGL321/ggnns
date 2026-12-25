"""Choose how to lay out a layer's neurons."""

from math import prod


def arrange(layer, links):
    """The layer's size along each axis.

    Parsing gives every vertex a single axis. If a cable treats that row as an image, say 192
    neurons as 3 x 8 x 8, the row is drawn as that image.
    """
    if len(layer.size) != 1:
        return list(layer.size)
    whole = (range(layer.first, layer.first + len(layer)),)
    best = [len(layer)]
    for link in links:
        for bundle, end in (link.source, "senders"), (link.target, "listeners"):
            if bundle.stretches != whole:
                continue
            size = [getattr(axis, end) for axis in link.axes if getattr(axis, end) > 1]
            if prod(size) == len(layer) and len(best) < len(size) <= 3:
                best = size
    return best

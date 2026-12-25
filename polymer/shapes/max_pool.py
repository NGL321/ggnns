"""Max pooling, built from ReLU neurons."""

from ..building import Shape
from ..rules import copy, pick, slide


def MaxPool(channels, side, width, stride, pad=0):
    """The largest signal in each window of an image, from `x` to `y`.

    Built from max(p, q) = p + relu(q - p), first down the columns and then along the rows.
    Assumes that signals are never negative, as they are after a ReLU.
    """
    shape = Shape(f"MaxPool {width}")
    image = shape.open("x", channels, side, side)
    pooled_side = slide(width, stride, pad).listeners_for(side)

    def pool(image, size, axis, letter, last_name):
        """Pool along one axis: start with the first place in the window, then compare the rest."""

        def look(place):
            rules = [copy, copy, copy]
            rules[axis] = pick(stride, place - pad)
            return rules

        best = shape.neurons(f"{letter}0", *size)
        shape.cable(image, best, *look(0), fixed=1)
        for place in range(1, width):
            excess = shape.neurons(f"{letter}{place}_excess", *size, response="relu")
            shape.cable(image, excess, *look(place), fixed=1)
            shape.cable(best, excess, copy, fixed=-1)
            name = last_name if place == width - 1 else f"{letter}{place}"
            better = shape.neurons(name, *size)
            shape.cable(best, better, copy, fixed=1)
            shape.cable(excess, better, copy, fixed=1)
            best = better
        return best

    columns = pool(image, (channels, pooled_side, side), 1, "down", f"down{width - 1}")
    pool(columns, (channels, pooled_side, pooled_side), 2, "across", "y")
    return shape

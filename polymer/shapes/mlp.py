"""The multilayer perceptron."""

from ..building import Shape


def MLP(*sizes, response="relu"):
    """Rows of neurons with full cables between them, from `x` through `h1`, `h2`, ... to `y`."""
    shape = Shape("MLP " + "-".join(str(size) for size in sizes))
    first, *hidden, last = sizes
    row = shape.open("x", first)
    for number, size in enumerate(hidden, start=1):
        row = shape.cable(row, shape.neurons(f"h{number}", size, response=response, push="each"))
    shape.cable(row, shape.neurons("y", last, push="each"))
    return shape

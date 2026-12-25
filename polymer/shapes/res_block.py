"""One block of a residual network."""

from ..building import Shape
from ..rules import copy, each, full, slide


def ResBlock(channels_in, channels_out, side, stride=1):
    """Two convolutions plus a shortcut around them, from `x` to `y`.

    Each normalization is a scale and a push per channel, which is what it amounts to once the
    network is trained.
    """
    step = slide(3, stride, 1)
    side_out = step.listeners_for(side)
    size = channels_out, side_out, side_out
    name = f"ResBlock {channels_in}-{channels_out}"
    shape = Shape(f"{name} by {stride}" if stride > 1 else name)

    x = shape.open("x", channels_in, side, side)
    conv1 = shape.cable(x, shape.neurons("conv1", *size), full, step, step)
    h = shape.cable(conv1, shape.neurons("h", *size, response="relu", push="first"), each, copy, copy)
    conv2 = shape.cable(h, shape.neurons("conv2", *size), full, slide(3, 1, 1), slide(3, 1, 1))
    y = shape.cable(conv2, shape.neurons("y", *size, response="relu", push="first"), each, copy, copy)

    if channels_in == channels_out and stride == 1:
        shape.cable(x, y, copy, fixed=1)
    else:
        skip = slide(1, stride)
        short = shape.cable(x, shape.neurons("short", *size), full, skip, skip)
        short_norm = shape.cable(short, shape.neurons("short_norm", *size, push="first"), each, copy, copy)
        shape.cable(short_norm, y, copy, fixed=1)
    return shape

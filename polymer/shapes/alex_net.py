"""AlexNet."""

from ..building import Shape
from ..rules import full, slide
from .max_pool import MaxPool

# channels, window width, stride, pad, and whether max pooling follows
CONVOLUTIONS = [
    (64, 11, 4, 2, True),
    (192, 5, 1, 2, True),
    (384, 3, 1, 1, False),
    (256, 3, 1, 1, False),
    (256, 3, 1, 1, True),
]


def AlexNet(classes=1000):
    """Five convolutions, three of them pooled, and three full rows, from `x` to `y`."""
    shape = Shape("AlexNet")
    row = shape.open("x", 3, 224, 224)
    for number, (channels, width, stride, pad, pooled) in enumerate(CONVOLUTIONS, start=1):
        window = slide(width, stride, pad)
        side = window.listeners_for(row.size[1])
        conv = shape.neurons(f"conv{number}", channels, side, side, response="relu", push="first")
        row = shape.cable(row, conv, full, window, window)
        if pooled:
            row = shape.add(f"pool{number}", MaxPool(channels, side, 3, 2), x=row).y
    for name in ("full6", "full7"):
        row = shape.cable(row, shape.neurons(name, 4096, response="relu", push="each"))
    shape.cable(row, shape.neurons("y", classes, push="each"))
    return shape

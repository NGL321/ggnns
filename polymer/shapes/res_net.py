"""The residual network."""

from ..building import Shape
from ..rules import copy, each, every, full, slide
from .max_pool import MaxPool
from .res_block import ResBlock


def ResNet(image, channels, blocks, classes, stem=(7, 2, 3), pool=(3, 2, 1)):
    """A stem, several stages of residual blocks, and a readout, from `x` to `y`.

    image      (channels, side) of the input
    channels   channels in each stage; every stage after the first halves the side
    blocks     residual blocks in each stage
    classes    how many outputs
    stem       (width, stride, pad) of the first convolution
    pool       (width, stride, pad) of the max pooling after it, or None

    ResNet((3, 224), (64, 128, 256, 512), (2, 2, 2, 2), 1000) is ResNet-18.
    """
    image_channels, image_side = image
    shape = Shape("ResNet")
    x = shape.open("x", image_channels, image_side, image_side)

    window = slide(*stem)
    size = channels[0], window.listeners_for(image_side), window.listeners_for(image_side)
    conv = shape.cable(x, shape.neurons("stem", *size), full, window, window)
    row = shape.neurons("stem_norm", *size, response="relu", push="first")
    shape.cable(conv, row, each, copy, copy)
    if pool:
        row = shape.add("pool", MaxPool(size[0], size[1], *pool), x=row).y

    for stage, (stage_channels, repeats) in enumerate(zip(channels, blocks), start=1):
        for repeat in range(repeats):
            stride = 2 if stage > 1 and repeat == 0 else 1
            block = ResBlock(row.size[0], stage_channels, row.size[1], stride)
            row = shape.add(f"stage{stage}_{repeat}", block, x=row).y

    last_channels, side, _ = row.size
    mean = shape.neurons("mean", last_channels, 1, 1)
    shape.cable(row, mean, copy, every, every, fixed=1 / side**2)
    shape.cable(mean, shape.neurons("y", classes, push="each"))
    return shape

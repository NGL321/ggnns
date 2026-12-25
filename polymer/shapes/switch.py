"""The on/off switch."""

from ..building import Shape
from ..rules import copy


def Switch():
    """`b` repeats `a` unless `c` silences it. The two weights start random; try 1 and -5."""
    shape = Shape("Switch")
    signal = shape.open("a", top=5)
    control = shape.open("c")
    output = shape.neurons("b", response="relu", top=5)
    shape.cable(signal, output, copy, next=True)
    shape.cable(control, output, copy, next=True)
    return shape

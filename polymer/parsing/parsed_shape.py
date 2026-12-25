"""What parsing returns."""

from ..building import Shape, describe


class ParsedShape(Shape):
    """A shape that remembers the flat graph it came from.

    It is built like any other shape, out of neurons, cables and other shapes. In addition, it
    knows which original neurons each vertex stands for, so unrolling it gives back exactly
    the same graph, with the same names and weights.

    flat        the original graph
    originals   which of its neurons and weights each part stands for
    """

    def __init__(self, name, flat, originals):
        super().__init__(name)
        self.flat = flat
        self.originals = originals

    def __str__(self):
        return describe(self, deep=True)

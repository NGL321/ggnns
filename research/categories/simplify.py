"""The simplest drawing of a polymer that the rules lead to."""

from functools import cache

from research.categories.net import net_of
from research.categories.rules import SEEN, TRIED
from research.categories.sketch import Sketch, sketch_of
from research.categories.trial import Trial


def simplify(polymer):
    """(the drawing, which rules were used). Two polymers with the same drawing can be redrawn into each other."""
    net = net_of(polymer)
    return _simplest(
        Sketch(net.readout, {number: (gate.signal, gate.controls) for number, gate in net.gates.items()}).drawing()
    )


@cache
def _simplest(drawing):
    for rule in SEEN:
        sketch = sketch_of(drawing)
        if rule(sketch):
            return _after(rule, sketch)
    sketch = sketch_of(drawing)
    if sketch.gates:
        trial = Trial(sketch)
        for rule in TRIED:
            if rule(sketch, trial):
                return _after(rule, sketch)
    return drawing, frozenset()


def _after(rule, sketch):
    result, used = _simplest(sketch.drawing())
    return result, used | {rule.__name__}

"""Neural networks as graphs: build them, unroll them, run them, and find their structure again.

Shape   vertices joined by cables: the compressed form
Flat    every neuron and every wire: the unrolled form

unroll(shape) -> Flat        parse(flat) -> Shape
find_recursions(shape) -> the rule behind a shape that contains itself
run(flat, inputs, steps) -> values        view(shape, path) -> a page to look at
"""

from .building import Shape, describe
from .parsing import monomers, parse
from .recursion import find_recursions, with_levels
from .rules import copy, each, every, full, pick, ring, slide
from .running import run
from .shapes import MLP, AlexNet, MaxPool, ResBlock, ResNet, Switch
from .storing import Flat
from .unrolling import count, unroll
from .viewing import view

__all__ = [
    "MLP",
    "AlexNet",
    "Flat",
    "MaxPool",
    "ResBlock",
    "ResNet",
    "Shape",
    "Switch",
    "copy",
    "count",
    "describe",
    "each",
    "every",
    "find_recursions",
    "full",
    "monomers",
    "parse",
    "pick",
    "ring",
    "run",
    "slide",
    "unroll",
    "view",
    "with_levels",
]

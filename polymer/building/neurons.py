"""A vertex made of plain neurons."""

from dataclasses import dataclass


@dataclass
class Neurons:
    """Neurons that share a response, laid out along one or more axes.

    size       neurons along each axis; an empty tuple is a single neuron
    response   what each neuron does with its total
    push       a constant input: None, "each" (learned, one per neuron),
               "first" (learned, one per position on the first axis), or a number
    top        the largest signal a neuron is expected to send
    open       True for an open end, which something else can be plugged into
    note       anything extra to show beside the vertex
    """

    size: tuple
    response: str = "straight"
    push: object = None
    top: float = 1.0
    open: bool = False
    note: str = ""

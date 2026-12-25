"""What the parts of a parsed shape stand for."""

from dataclasses import dataclass, field


@dataclass
class Originals:
    """Points from a parsed shape back to the flat graph it came from.

    The keys are the ones that unrolling uses.

    neurons      {layer name: positions of its neurons}
    weight_ids   {(prefix of the shape, number of the cable): the weight ID behind each of its numbers}
    """

    neurons: dict = field(default_factory=dict)
    weight_ids: dict = field(default_factory=dict)

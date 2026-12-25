"""A polymer as points with wires between them."""

from dataclasses import dataclass, field

from research.given import OUTSIDE


@dataclass
class Drawing:
    """points     {neuron: "sum" or "switch"}. A, B and the steady push are points as well, but aren't listed
    wires      {(source, listener, role): {delay: weight}}. The role is "signal" or "control".
               Two wires between the same points have different delays, or count twice
    readout    the point that is read out
    later      how many steps the polymer's own readout comes after this one
    flip       1, or -1 if the polymer's own readout has the opposite sign
    cancelled  how many pairs of wires have cancelled each other
    """

    points: dict
    wires: dict
    readout: object
    later: int = 0
    flip: int = 1
    cancelled: int = 0
    signals: list = field(init=False)

    def __post_init__(self):
        self.signals = [name for name in OUTSIDE if any(source == name for source, _, _ in self.wires)]

    def into(self, point):
        return [wire for wire in self.wires if wire[1] == point]

    def out_of(self, point):
        return [wire for wire in self.wires if wire[0] == point]

    def add(self, wire, delays):
        """Put a wire in, or add it to the one that is there. Opposite wires with the same delay cancel."""
        there = self.wires.setdefault(wire, {})
        for delay, weight in delays.items():
            old = there.get(delay, 0)
            if old * weight < 0:
                self.cancelled += min(abs(old), abs(weight))
            there[delay] = old + weight
            if not there[delay]:
                del there[delay]
        if not there:
            del self.wires[wire]


def draw(polymer):
    """Every neuron is a point, and every wire takes one step. A keeper and a turner bring wires of their own."""
    points = {}
    for number, kind in enumerate(polymer.kinds):
        points[number, 0] = "switch" if kind == "switch" else "sum"
        if kind == "turner":
            points[number, 1] = "sum"
    drawing = Drawing(points, {}, (0, 0))
    for source, listener, does in polymer.wires:
        role, weight = ("control", 1) if does == "control" else ("signal", does)
        drawing.add((source, (listener, 0), role), {1: weight})
    for number, kind in enumerate(polymer.kinds):
        if kind == "keeper":
            drawing.add(((number, 0), (number, 0), "signal"), {1: 1})
        if kind == "turner":
            drawing.add(((number, 1), (number, 0), "signal"), {1: -1})
            drawing.add(((number, 0), (number, 1), "signal"), {1: 1})
    drawing.__post_init__()
    return drawing

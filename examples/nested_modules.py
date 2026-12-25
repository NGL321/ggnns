"""Modules made of modules made of modules, down to small rings of neurons."""

import numpy as np

from polymer import Shape, count, every, ring, run, unroll


def nested_modules(depth=3, branches=4):
    """A shape that uses itself: a hub that talks both ways with the hubs one level down.

    At the bottom, each hub talks with a ring of eight neurons.
    """
    if depth == 0:
        return Column()
    inside = nested_modules(depth - 1, branches)
    shape = Shape(f"Level {depth}")
    hub = shape.neurons("hub", 1, response="tanh")
    parts = shape.add("part", inside, copies=branches)
    shape.cable(parts.hub, hub, next=True, fixed=1 / branches)
    shape.cable(hub, parts.hub, next=True, fixed=0.5)
    return shape


def Column(size=8):
    """A ring of neurons and its hub."""
    shape = Shape("Column")
    hub = shape.neurons("hub", 1, response="tanh")
    cells = shape.neurons("cells", size, response="tanh")
    shape.cable(cells, cells, ring(5), next=True, fixed=[0.1, 0.2, 0.3, 0.2, 0.1])
    shape.cable(cells, hub, every, next=True, fixed=1 / size)
    shape.cable(hub, cells, every, next=True, fixed=0.5)
    return shape


if __name__ == "__main__":
    network = nested_modules()
    print(network)
    print(f"\n{count(network)}")

    flat = unroll(network)
    start = np.zeros(len(flat.names))
    start[flat.where("part0.part0.part0.cells")] = 1
    history = run(flat, {}, steps=8, start=start)
    for name in ("part0.part0.part0.hub", "part0.part0.part3.cells", "part3.part3.part3.cells"):
        steps = 1 + np.flatnonzero(history[:, flat.where(name)].any(axis=1))[0]
        print(f"a signal in the first column reaches {name} after {steps} steps")

"""A circle of neurons that remembers a direction."""

import numpy as np

from polymer import Shape, copy, every, ring, run, unroll


def ring_attractor(size=64, width=15):
    """Neighbors excite each other, and everyone inhibits everyone a little.

    A cue leaves a bump of activity behind. The bump can sit anywhere on the circle, and stays
    where it is after the cue is gone.
    """
    network = Shape("Ring attractor")
    cue = network.open("cue", size)
    direction = network.neurons("direction", size, response="relu", push=0.2)
    network.cable(cue, direction, copy, next=True, fixed=1)
    network.cable(direction, direction, ring(width), next=True, fixed=1.6 * bump(width))
    network.cable(direction, direction, every, next=True, fixed=-0.04)
    return network


def bump(width):
    """A bell-shaped window of weights that add up to 1."""
    distance = np.arange(width) - width // 2
    weights = np.exp(-0.5 * (4 * distance / width) ** 2)
    return weights / weights.sum()


if __name__ == "__main__":
    network = ring_attractor()
    print(network)

    flat = unroll(network)
    direction = flat.where("direction")
    for place in (10, 45):
        cue = np.zeros(64)
        cue[place] = 1
        inputs = [{"cue": cue}] * 5 + [{"cue": 0 * cue}] * 95
        activity = run(flat, inputs, steps=100)[-1, direction]
        print(f"cue at {place}: 95 steps after it ended, the peak is at {activity.argmax()}")

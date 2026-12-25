"""Areas that predict each other: predictions go down, and errors go up."""

import numpy as np

from polymer import Shape, copy, full, run, unroll


def two_way_hierarchy(sizes=(64, 32, 16, 8), rate=0.1, seed=0):
    """A stack of areas. Each one keeps a guess about what causes the signals in the area below."""
    random = np.random.default_rng(seed)
    network = Shape("Two-way hierarchy")
    below = network.open("x", sizes[0])
    for number, (signals, causes) in enumerate(zip(sizes, sizes[1:]), start=1):
        weights, _ = np.linalg.qr(random.normal(size=(signals, causes)))
        area = network.add(f"area{number}", Area(weights, rate), below=below)
        if number > 1:
            network.cable(area.error, below, copy, next=True, fixed=-rate)
        below = area.guess
    return network


def Area(weights, rate):
    """`error` is what's left of the signal below after the guess is taken away.

    The guess moves a little with every step, in the direction that makes the error smaller.
    """
    signals, causes = weights.shape
    shape = Shape(f"Area {signals}-{causes}")
    below = shape.open("below", signals)
    error = shape.neurons("error", signals)
    guess = shape.neurons("guess", causes)
    shape.cable(below, error, copy, fixed=1)
    shape.cable(guess, error, full, fixed=-weights)
    shape.cable(error, guess, full, next=True, fixed=rate * weights.T)
    shape.cable(guess, guess, copy, next=True, fixed=1)
    return shape


if __name__ == "__main__":
    network = two_way_hierarchy()
    print(network)

    flat = unroll(network)
    x = np.random.default_rng(1).normal(size=64)
    history = run(flat, {"x": x}, steps=200)
    print("\nsize of the error in each area:")
    for step in (1, 20, 200):
        errors = [np.linalg.norm(history[step - 1, flat.where(f"area{area}.error")]) for area in (1, 2, 3)]
        print(f"  step {step:3}:  " + "  ".join(f"{error:.3f}" for error in errors))

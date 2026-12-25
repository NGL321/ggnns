"""A network that completes pictures it has seen before."""

import numpy as np

from polymer import Shape, full, run, unroll

PICTURES = {
    "cross": "#......#.#....#...#..#.....##......##.....#..#...#....#.#......#",
    "frame": "#########......##......##......##......##......##......#########",
    "stripes": "##..##..##..##..##..##..##..##..##..##..##..##..##..##..##..##..",
}


def hopfield(pictures):
    """Everyone hears everyone. Two neurons excite each other if most pictures treat them alike."""
    patterns = np.array([to_signals(picture) for picture in pictures])
    size = patterns.shape[1]
    weights = patterns.T @ patterns / size
    np.fill_diagonal(weights, 0)

    network = Shape("Hopfield")
    memory = network.neurons("memory", size, response="tanh")
    network.cable(memory, memory, full, next=True, fixed=4 * weights)
    return network


def to_signals(picture):
    return np.array([1.0 if mark == "#" else -1.0 for mark in picture])


def show(signals):
    rows = np.where(signals > 0, "##", " .").reshape(8, 8)
    return "\n".join("  " + "".join(row) for row in rows)


if __name__ == "__main__":
    network = hopfield(PICTURES.values())
    print(network)

    start = to_signals(PICTURES["cross"])
    start[32:] = np.random.default_rng(0).choice([-1.0, 1.0], size=32)
    end = run(unroll(network), {}, steps=20, start=start)[-1]
    print(f"\nstart, with the lower half scrambled:\n{show(start)}\n\nafter 20 steps:\n{show(end)}")

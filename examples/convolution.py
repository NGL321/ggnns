"""A window of three weights that slides over seven neurons."""

import numpy as np

from polymer import Shape, run, slide, unroll


def convolution(senders=7, width=3):
    network = Shape("Convolution")
    x = network.open("x", senders)
    y = network.neurons("y", senders - width + 1)
    network.cable(x, y, slide(width))
    return network


if __name__ == "__main__":
    network = convolution()
    print(network)

    flat = unroll(network)
    x = np.arange(7) ** 2
    y = run(flat, {"x": x})[0, flat.where("y")]
    print("\nthis network:", y.round(3))
    print("NumPy:       ", np.convolve(x, flat.weights[::-1], "valid").round(3))

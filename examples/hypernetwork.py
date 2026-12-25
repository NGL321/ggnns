"""A network whose weights are set by another network."""

import numpy as np

from polymer import MLP, Shape, count, run, unroll


def hypernetwork():
    """Two small networks read `z` and set the weights of `main`, which reads `x`."""
    target = MLP(4, 5, 3)
    weights_needed = count(target)["learned"]

    network = Shape("Hypernetwork")
    z = network.open("z", 3)
    x = network.open("x", 4)
    first = network.add("first", MLP(3, 8, 6), x=z)
    hyper = network.add("hyper", MLP(6, 10, weights_needed))
    network.cable(first.y, hyper.x)
    main = network.add("main", target, x=x, weights_from=hyper.y)
    network.low_rank(main.y, network.neurons("out", 6), rank=2)
    return network


if __name__ == "__main__":
    network = hypernetwork()
    print(network)
    print(f"\n{count(network)}")

    flat = unroll(network)
    x = [1, -1, 2, 0.5]
    for z in ([1, 0, 0], [0, 1, 0]):
        out = run(flat, {"z": z, "x": x})[0, flat.where("main.y")]
        print(f"z = {z}: main.y = {np.round(out, 3)}")

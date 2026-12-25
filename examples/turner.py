"""Two neurons that push each other around in a circle."""

from polymer import Shape, copy, run, unroll


def turner():
    network = Shape("Turner")
    x, y = network.neurons("x"), network.neurons("y")
    network.cable(x, y, copy, next=True, fixed=1)
    network.cable(y, x, copy, next=True, fixed=-1)
    return network


if __name__ == "__main__":
    network = turner()
    print(network)
    print()
    for x, y in run(unroll(network), {}, steps=8, start=[2, 1]):
        print(f"x = {x:4.0f}   y = {y:4.0f}")

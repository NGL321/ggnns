"""A network that contains itself twice.

It follows FractalNet (Larsson, Maire and Shakhnarovich, 2017, arxiv.org/abs/1605.07648), with
plain layers instead of convolutions, and sums instead of means where two ways meet.
"""

from polymer import Shape, copy, count, find_recursions, parse, unroll, with_levels


def fractal_network(levels=3, width=4):
    """An input, and a fractal that reads it."""
    network = Shape(f"Fractal network, {levels} levels")
    network.add("body", Fractal(levels, width), x=network.open("x", width))
    return network


def Fractal(level, width):
    """Two smaller fractals in a row, next to a single layer that takes the short way.

    Level 0 is nothing but that layer.
    """
    shape = Shape(f"Fractal {level}")
    x = shape.open("x", width)
    layer = shape.neurons("layer", width, response="relu")
    y = shape.neurons("y", width)
    shape.cable(x, layer)
    shape.cable(layer, y, copy, fixed=1)
    if level:
        inside = Fractal(level - 1, width)
        first = shape.add("first", inside, x=x)
        second = shape.add("second", inside, x=first.y)
        shape.cable(second.y, y, copy, fixed=1)
    return shape


if __name__ == "__main__":
    flat = unroll(fractal_network(levels=3))
    print(f"{len(flat.names)} neurons and {len(flat.weight_ids)} wires, with no trace of how they were made\n")

    found = parse(flat)
    print(found)
    print(f"\n{find_recursions(found)[0]}")

    print("\nThe same rule at other depths, and what building it that deep gives:")
    for levels in range(1, 7):
        print(f"  {levels}  {count(with_levels(found, levels))}  {count(fractal_network(levels))}")

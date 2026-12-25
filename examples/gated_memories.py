"""Three memory cells, each with a switch in front of it, that share their weights."""

from polymer import Shape, Switch, copy, parse, run, unroll


def gated_memories(cells=3):
    """Each cell keeps adding up `a`, and forgets a little, as long as `c` is quiet."""
    cell = Shape("Cell")
    signal = cell.open("a", top=5)
    control = cell.open("c")
    gate = cell.add("gate", Switch(), a=signal, c=control)
    memory = cell.neurons("k")
    cell.cable(gate.b, memory, copy, next=True)
    cell.cable(memory, memory, copy, next=True)

    network = Shape("Gated memories")
    network.add("cell", cell, copies=cells)
    return network


def with_weights(network):
    """The unrolled network with weights that make the switch switch and the memory keep."""
    flat = unroll(network)
    signal, control, into_memory, keep = 1, -5, 1, 0.9
    flat.weights[:] = signal, control, into_memory, keep
    return flat


if __name__ == "__main__":
    network = gated_memories()
    print(network)

    flat = with_weights(network)
    inputs = {"cell0.a": 3, "cell1.a": 3, "cell2.a": 3, "cell1.c": 1}
    history = run(flat, inputs, steps=4)
    print("\ncell 0, open:  ", history[:, flat.where("cell0.k")].ravel())
    print("cell 1, closed:", history[:, flat.where("cell1.k")].ravel())

    print(f"\n{parse(flat)}")

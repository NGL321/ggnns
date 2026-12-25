"""A sheet of neurons whose opposite edges are joined, like the map on a grid cell sheet."""

import numpy as np
from ring_attractor import bump

from polymer import Shape, copy, every, ring, run, unroll


def grid_sheet(side=16, width=7):
    """A ring attractor in two directions at once, held in check by one inhibitory neuron."""
    network = Shape("Grid sheet")
    cue = network.open("cue", side, side)
    sheet = network.neurons("sheet", side, side, response="relu", push=0.1)
    inhibitor = network.neurons("inhibitor", 1, 1, response="relu")
    network.cable(cue, sheet, copy, next=True, fixed=1)
    network.cable(sheet, sheet, ring(width), next=True, fixed=1.8 * np.outer(bump(width), bump(width)))
    network.cable(sheet, inhibitor, every, fixed=1)
    network.cable(inhibitor, sheet, every, next=True, fixed=-0.01)
    return network


if __name__ == "__main__":
    network = grid_sheet()
    print(network)

    flat = unroll(network)
    cue = np.zeros((16, 16))
    cue[15, 3] = 1
    inputs = [{"cue": cue}] * 5 + [{"cue": 0 * cue}] * 45
    sheet = run(flat, inputs, steps=50)[-1, flat.where("sheet")].reshape(16, 16)
    print("\n45 steps after a cue at the bottom edge, the bump runs over it and on at the top:\n")
    for row in sheet:
        print("  " + "".join(" .:*#"[min(4, int(5 * value / sheet.max()))] * 2 for value in row))

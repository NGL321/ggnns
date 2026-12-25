# Viewing

`view` writes a page that shows a network as a graph, and returns the page's path:

```python
from polymer import AlexNet, view

page = view(AlexNet(), "alexnet.html")
print(page)
```

```text
alexnet.html
```

Open it in any browser. It is one file and needs no server.

## Three levels

| Level | What you see |
|---|---|
| **Blocks** | the shape as you built it: layers as boxes, placed shapes as cards |
| **Layers** | every placed shape unfolded, down to its rows of neurons |
| **Neurons** | the flat graph: every neuron, and the wires between them |

You can also mix them. Tap something to read about it, and tap it again to unroll just that part. Tap a frame's title, or the name under a sheet of neurons, to fold it back.

The panel always says what the drawing stands for. AlexNet opens as 12 boxes and 11 cables, standing for 1,998,312 neurons and 660,355,200 wires.

## Graph or matrix

**Matrix** shows the same network as its weighted adjacency matrix. Rows hear and columns send, as in `flat.matrix()`, so a row is everything one neuron hears. It folds and unfolds together with the graph:

- Folded, it is a block matrix: one row and column per box, and a filled cell wherever there is a cable.
- Unrolled, it has one entry per wire. Pink excites, blue inhibits, dark is learned, and a stronger color is a larger weight. Zoom in, and the weights are written into the entries. Learned weights are called a1, a2, ..., with a letter for each cable, so entries that share a weight have the same name.

An open block is a dashed square on the diagonal. Its own wires are inside the square, and whatever crosses its boundary is outside.

Tap an entry, a name or a square, just like in the graph. If some wires arrive in the next step, a menu shows the two matrices separately: *This step* is `flat.matrix()`, and *Next step* is `flat.matrix(next=True)`.

The matrix works at any size. Where many entries share a pixel, one row stands for its neighbors.

## How to read the graph

- **Boxes** are images: as tall and deep as the image, as thick as its channels. **Bars** are plain rows, and **rings** are rows whose neurons hear each other. **Cards** are placed shapes, and stacked cards are copies.
- **Cables** get thicker with the number of wires in them. The small picture on a cable shows its rule.
- **Pink with an arrow** excites, and **blue with a bar** inhibits. Dark cables are learned, or have some of both.
- **Dashed** cables arrive in the next step.
- **Purple** cables carry the weights of another cable.
- **Neurons** that are keepers, switches or turners have a color, if the weights are known.

Two-way cables run side by side, one per direction. At the Neurons level, a row that hears itself becomes a circle, with its wires running through the middle. Copies that don't talk to each other fill a square.

In a dense cable, one listener's wires stand out against the rest. With more than 5,000 wires, only that listener's wires are drawn, as an example. Tap any neuron to see every wire it has. Those are worked out from the rules on the spot, so this works for AlexNet too, although nothing was ever unrolled.

## What to pass in

```python
from polymer import MLP, unroll

net = MLP(4, 8, 2)
flat = unroll(net)

view(net, "shape.html")               # a shape: the weights aren't known yet
view((net, flat), "weights.html")     # the same shape with the weights of its flat graph
view(flat, "parsed.html")             # a flat graph: parsed first, so you see the blocks that parsing finds
view({"One": net, "Two": flat}, "both.html", title="Two networks")
```

## Moving around

| | |
|---|---|
| Move | drag, or the arrow keys |
| Zoom | scroll or pinch, or `+` and `-` |
| Everything | *Fit* |
| Back to the start | `0` |
| Across or down | *Rotate* |

The panel also has the network as text. If a network [contains itself](recursion.md), it says how many levels deep.

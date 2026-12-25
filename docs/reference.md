# Reference

Everything below comes from `from polymer import ...`.

## Shape

| | |
|---|---|
| `Shape(name)` | an empty shape |
| `.open(name, *size, top=1.0)` | add an open end; returns a reference |
| `.neurons(name, *size, response="straight", push=None, top=1.0)` | add neurons; returns a reference |
| `.add(name, shape, copies=0, own=False, weights_from=None, **plugs)` | place a shape inside this one; returns its ends |
| `.cable(source, target, *rules, next=False, fixed=None)` | run a cable; returns `target` |
| `.low_rank(source, target, rank)` | two full cables through a few plain neurons; returns `target` |
| `.vertices`, `.cables` | what has been added so far |
| `describe(shape, deep=False)` | the shape as text; `deep` adds every shape inside |

## Rules

| | |
|---|---|
| `full` | everyone to everyone, a weight per wire |
| `every` | everyone to everyone, one weight |
| `each` | one to one, a weight per pair |
| `copy` | one to one, one weight |
| `slide(width, stride=1, pad=0)` | a sliding window of `width` weights |
| `ring(width)` | a sliding window on a row whose ends are joined |
| `pick(stride, start=0)` | listener *i* hears sender `start + i * stride`, one weight |

## Flat

| | |
|---|---|
| `Flat` | three tables: neurons, wires, weights |
| `.where(name)` | positions of a neuron, or of a row of neurons |
| `.matrix(next=False)` | weighted adjacency matrix; rows listen, columns send |
| `.push_values()` | each neuron's constant input |
| `.wire_weights()` | the weight on each wire |
| `.save(path)`, `Flat.load(path)` | to and from a JSON file |
| `flat == other` | same neurons, wires and weights, in any order |

## Functions

| | |
|---|---|
| `unroll(shape, seed=0)` | shape to `Flat` |
| `count(shape)` | `{"neurons", "wires", "learned"}`, without unrolling |
| `run(flat, inputs, steps=1, start=None)` | values after each step, one row per step |
| `parse(flat, name="parsed", blocks=True)` | `Flat` to shape; without `blocks`, only rows and cables |
| `find_recursions(shape)` | the rule behind every shape that contains itself; see [Recursion](recursion.md) |
| `with_levels(shape, levels)` | the same network with another number of levels |
| `monomers(flat)` | a tuple of monomer names per neuron |
| `view(networks, path="network.html", flat=None)` | write an interactive page; see [Viewing](viewing.md) |

## Recursion

What `find_recursions` returns, one per rule:

| | |
|---|---|
| `.levels` | how many levels there are above the base |
| `.holes` | how many smaller levels are in each level |
| `.shapes` | the shape of every level, the largest first |
| `.base` | the shape at the bottom |
| `.at(level)` | the recursive shape at any level, as a new shape |

## Ready-made shapes

| | |
|---|---|
| `Switch()` | `b` repeats `a` unless `c` silences it |
| `MLP(*sizes, response="relu")` | rows with full cables between them |
| `MaxPool(channels, side, width, stride, pad=0)` | max pooling out of ReLU neurons |
| `ResBlock(channels_in, channels_out, side, stride=1)` | two convolutions and a shortcut |
| `ResNet(image, channels, blocks, classes, stem=(7, 2, 3), pool=(3, 2, 1))` | a residual network |
| `AlexNet(classes=1000)` | AlexNet |

# Parsing

`parse(flat)` goes the other way: from bare wires to vertices, cables and blocks.

```python
from polymer import MLP, Shape, parse, unroll

net = Shape("Four copies")
net.add("part", MLP(2, 3, 1), copies=4)
flat = unroll(net)
print(parse(flat))
```

```text
parsed
  part: 4 x A

A
  x: 2 straight  (8 source)
  h1: 3 relu  (8 switch, 4 mixer)
  y: 1 straight  (4 mixer)
  x -[full]-> h1
  h1 -[full]-> y
```

It never looks at how the graph was made. Names only serve as labels: rename every neuron, and the same structure comes out. (The weights here are random, so which neurons happen to work as switches is chance.)

**Nothing gets lost.** Unrolling the result gives back the same graph, with the same names and weights:

```python
print(unroll(parse(flat)) == flat)
```

```text
True
```

## Step 1: rows and cables

1. **Group the neurons.** Start with one group per response, and keep splitting until all neurons in a group hear the same groups. Then cut a group where the set of its listeners changes.
2. **Find the rules.** For each pair of groups, try rules from the simplest up, over one to three axes, until one gives exactly these wires with exactly this sharing. If two cables lie on top of each other, tell them apart by how often they use each weight.

Weights don't count here, only the wiring. The one exception is a neuron that hears a group through a single fixed wire: then it matters whether that wire excites or inhibits.

`parse(flat, blocks=False)` stops here:

```python
print(parse(flat, blocks=False))
```

```text
parsed
  part*.x: 8 straight  (8 source)
  part*.h1: 12 relu  (8 switch, 4 mixer)
  part*.y: 4 straight  (4 mixer)
  part*.x -[copy, full]-> part*.h1
  part*.h1 -[copy, full]-> part*.y
```

## Step 2: blocks

A block is worth finding if it repeats. There are three ways to repeat.

**Side by side.** Rows that split into equal parts become copies, if the copies mostly keep to themselves: at least twice as many wires inside a copy as across its boundary. The largest block goes first, and then the same search runs inside it. So modules made of modules come out nested, as deep as they go.

**Inside itself.** If a block is made of smaller versions of itself, the levels are called `A level 0`, `A level 1`, and so on. [Recursion](recursion.md) explains what counts, and how to use the same rule at another depth.

**Somewhere else.** Take the pair of neighbors that appears most often, and join each such pair into a block. Do that again with the blocks, and again, until nothing appears twice. This is how blocks grow step by step, the way a molecule grows bond by bond. Two rules keep it honest:

- *A cut has to be better than its neighbors.* In a chain, A-B-A-B can be cut into A-B pairs or into B-A pairs. The better cut is the one with the smaller boundary: the fewest rows that can be seen across it. If all cuts are equally good, as in a plain stack of equal layers, there is no block.
- *A name has to pay off.* A block that takes more words to name than to write out is unfolded again.

Sizes don't have to match. If the same kinds of neurons are joined by the same kinds of cables, it's the same letter, and the sizes follow the name:

```python
net = Shape("Two sizes")
x = net.open("x", 12)
for number, (signals, causes) in enumerate([(12, 8), (8, 4), (4, 2)]):
    error = net.neurons(f"error{number}", signals)
    guess = net.neurons(f"guess{number}", causes, response="relu")
    net.cable(x, error)
    net.cable(error, guess, next=True)
    net.cable(guess, error)
    x = guess

found = parse(unroll(net))
print([vertex.shape.name for vertex in found.vertices.values() if hasattr(vertex, "shape")])
```

```text
['A 12-8', 'A 8-4', 'A 4-2']
```

## Step 3: monomers

Each vertex says what its neurons do. That depends on the weights, so changing a weight can turn a switch into a mixer without changing the shape.

```python
from polymer import Switch, monomers

flat = unroll(Switch())
flat.weights[:] = [1, -5]
print(monomers(flat))

flat.weights[:] = [1, -0.1]
print(monomers(flat))
```

```text
[('source',), ('source',), ('switch',)]
[('source',), ('source',), ('mixer',)]
```

Whether a sender is strong enough to flip a switch depends on how loud it can get. That is what `top` is for: the largest signal a neuron is expected to send, 1 unless you say otherwise.

## Using the result

The result is a shape like any other. You can print it, view it, count it, or place it in another shape, where it gets new weights.

## Limits

- **Order matters.** Within a row, rules are found by position, so neighbors have to be stored next to each other. Shuffle the neurons, and you still get the right graph, but with listed wires instead of rules.
- **Wiring that repeats, not behavior.** Two blocks that do the same thing in different ways are different blocks.
- **It is a search by rules of thumb.** It finds a good way to cut up a network, not provably the best one.
- Max pooling with padding leaves some wires listed.

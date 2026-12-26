# polymer

Neural networks as graphs. Every architecture is the same kind of object here: neurons joined by weighted wires. The library stores that object in two forms and moves between them.

- A **shape** is the compressed form: vertices joined by cables, where a vertex can be another shape. AlexNet is about 20 lines.
- A **flat graph** is the unrolled form: every neuron and every wire. AlexNet is 660 million wires.

| Do this | With |
|---|---|
| Build a network out of parts | [`Shape`](docs/building.md) |
| Write out every neuron and wire | [`unroll`](docs/running.md) |
| Compute what it does | [`run`](docs/running.md) |
| Find rows, rules and repeated blocks in a flat graph | [`parse`](docs/parsing.md) |
| Find the rule of a network that contains itself, and use it at another depth | [`find_recursions`, `with_levels`](docs/recursion.md) |
| Look at it, folded or unrolled | [`view`](docs/viewing.md) |

## Install

```
pip install -e .
```

Python 3.10 or newer. NumPy is the only dependency.

## A first network

```python
from polymer import Shape, copy, count, full, parse, run, unroll, view

net = Shape("Residual")
x = net.open("x", 2)
h = net.neurons("h", 3, response="relu")
y = net.neurons("y", 2)
net.cable(x, h, full)
net.cable(h, y, full)
net.cable(x, y, copy, fixed=1)   # the shortcut

print(net)
print(count(net))
```

```text
Residual
  x: 2 open
  h: 3 relu
  y: 2 straight
  x -[full]-> h
  h -[full]-> y
  x -[copy]-> y fixed
{'neurons': 7, 'wires': 14, 'learned': 12}
```

Unroll it, run it, and find its structure again from the bare wires:

```python
flat = unroll(net)
values = run(flat, {"x": [1, -2]})
print(values.shape)

print(unroll(parse(flat)) == flat)
```

```text
(1, 7)
True
```

And look at it, in a page that opens in any browser:

```python
view(net, "residual.html")
```

## Documentation

1. [Concepts](docs/concepts.md): neurons, wires, vertices, cables, and the five monomers
2. [Building](docs/building.md): shapes, open ends, cable rules, copies, shared and predicted weights
3. [Running](docs/running.md): unrolling, stepping through time, saving
4. [Parsing](docs/parsing.md): getting structure back out of a flat graph
5. [Recursion](docs/recursion.md): shapes that contain themselves
6. [Viewing](docs/viewing.md): the graph viewer
7. [Reference](docs/reference.md): every public name on one page
8. [Extending](docs/extending.md): where things live, and how to add a rule, a response or a shape
9. [Research on simple polymers](docs/polymer-research.md): every exploration in one place, with its write-up, page and state
10. [A learning path](docs/learning.md): the book and the explorations in an order to learn them, with questions to answer first

The [examples](examples) are short scripts, one per network: from a ring attractor, a Hopfield network, a two-way hierarchy, modules inside modules and a fractal network to residual networks and a hypernetwork.

The ideas behind the library are in [the book](book/README.md), an interactive page. It only has what's settled. Everything that is still being tried out with small networks is linked from [Research on simple polymers](docs/polymer-research.md).

What changed and which bugs were fixed is in the [changelog](CHANGELOG.md).

## Limits

This is an early version. It doesn't train networks, softmax attention isn't included, and running and parsing are plain Python and NumPy, meant for networks of thousands of wires, not millions. Building, counting and viewing work at any size.

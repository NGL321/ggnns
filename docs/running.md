# Running

## Unrolling

`unroll(shape)` writes out every neuron and every wire, and returns a `Flat`:

```python
from polymer import MLP, unroll

flat = unroll(MLP(2, 3, 1), seed=0)
print(flat)
print(flat.names)
```

```text
Flat(6 neurons, 9 wires, 13 weights)
['x[0]', 'x[1]', 'h1[0]', 'h1[1]', 'h1[2]', 'y[0]']
```

Learned weights start random, from `seed`, and learned pushes start at zero.

A flat graph is three tables:

| Table | Columns |
|---|---|
| neurons | `names`, `responses`, `pushes` (a weight ID, or −1 for none), `tops` |
| wires | `senders`, `listeners`, `weight_ids`, `next` |
| weights | `weights`, `fixed` |

Change the weights by changing `flat.weights`. `flat.where("h1")` finds the neurons of a row, and `flat.matrix()` gives the weighted adjacency matrix, with a separate one for `next=True`.

`count(shape)` gives the sizes without unrolling, so it works for any size:

```python
from polymer import AlexNet, count

print(count(AlexNet()))
```

```text
{'neurons': 1998312, 'wires': 660355200, 'learned': 61100840}
```

## Computing

`run(flat, inputs, steps)` returns the value of every neuron after each step, one row per step:

```python
from polymer import run

values = run(flat, {"x": [1.0, -1.0]})
print(values.shape)
print(values[0, flat.where("x")])
```

```text
(1, 6)
[ 1. -1.]
```

Within a step, ordinary wires settle in order, from the inputs onward. Wires marked `next` deliver what their sender said in the step before.

Inputs come in two kinds:

- a dictionary is **held** all the time, including just before the first step
- a list with one dictionary per step is **played**, and each item arrives once

Here a keeper with a weight of 0.5 hears a single pulse:

```python
from polymer import Shape, copy

net = Shape("Memory")
x, k = net.open("x"), net.neurons("k")
net.cable(x, k, copy, fixed=1)
net.cable(k, k, copy, next=True, fixed=0.5)

memory = unroll(net)
pulse = [{"x": 8}, {"x": 0}, {"x": 0}]
print(run(memory, pulse, steps=3)[:, memory.where("k")].ravel())
```

```text
[8. 4. 2.]
```

`start` sets the values just before the first step.

If ordinary wires form a loop, there is no order to compute them in, and `run` says so. Mark one of the cables `next=True`.

## Saving

```python
from polymer import Flat

flat.save("network.json")
print(Flat.load("network.json") == flat)
```

```text
True
```

Two flat graphs are equal if they have the same neurons, wires and weights, in whatever order they are stored.

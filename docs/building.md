# Building

A `Shape` starts empty. Add vertices, and run cables between them.

## Vertices

```python
from polymer import Shape

net = Shape("Small")
x = net.open("x", 4)                                    # an open end
h = net.neurons("h", 8, response="relu", push="each")   # 8 neurons, each with a learned push
image = net.neurons("image", 3, 32, 32)                 # neurons along three axes
```

Each method returns a *reference*, and cables run between references.

| Option | Values |
|---|---|
| `response` | `"straight"` (the default), `"relu"`, `"square"`, `"tanh"` |
| `push` | `None`, `"each"` (learned, one per neuron), `"first"` (learned, one per position on the first axis, as in a convolution), or a number that stays fixed |
| `top` | the largest signal the neuron is expected to send. Only `monomers` uses it, to tell switches from mixers |

An open end is a name for whatever gets plugged in later. If nothing does, it becomes a row of plain neurons, and that is how a network gets its inputs.

## Cables and rules

A cable takes one rule per axis:

| Rule | Who hears whom | Different weights |
|---|---|---|
| `full` | everyone hears everyone | one per wire |
| `every` | everyone hears everyone | one |
| `each` | number *i* hears number *i* | one per pair |
| `copy` | number *i* hears number *i* | one |
| `slide(width, stride, pad)` | each hears a window of neighbors | `width` |
| `ring(width)` | the same, on a row whose two ends are joined | `width` |
| `pick(stride, start)` | each hears one, chosen at even steps | one |

With several axes, the rules multiply. Full across channels and sliding along both sides of an image is a convolution:

```python
from polymer import full, slide

net = Shape("Convolution")
image = net.open("image", 3, 8, 8)
maps = net.neurons("maps", 16, 6, 6, response="relu", push="first")
net.cable(image, maps, full, slide(3), slide(3))
print(net)
```

```text
Convolution
  image: 3x8x8 open
  maps: 16x6x6 relu
  image -[full, slide 3, slide 3]-> maps
```

With `ring`, a row has no beginning and no end. One ring is a circle, and a ring along both axes is a sheet whose opposite edges meet:

```python
from polymer import ring

net = Shape("Sheet")
sheet = net.neurons("sheet", 16, 16, response="relu")
net.cable(sheet, sheet, ring(5), next=True)
print(net.cables[0].rules)
```

```text
ring 5, ring 5
```

Three shorthands: no rule means `full`; a single `full` ignores the axes and joins everyone to everyone; any other single rule applies to every axis.

Two options:

- `next=True` makes the cable carry the previous step's values
- `fixed=...` gives it weights that are never learned: one number, or one per different weight

`cable` returns its target, so cables can be chained. `net.low_rank(x, y, rank)` runs two full cables through a few plain neurons.

Sizes are checked as soon as you add the cable:

```python
from polymer import copy

try:
    net.cable(image, maps, copy)
except ValueError as problem:
    print(problem)
```

```text
copy needs equal sizes, but got 3 and 16
```

## Shapes inside shapes

`add` places a saved shape inside another. Name an open end to plug something into it. The answer has every end of the placed shape as an attribute:

```python
from polymer import MLP, count

net = Shape("Two in a row")
x = net.open("x", 4)
first = net.add("first", MLP(4, 8, 6), x=x)
second = net.add("second", MLP(6, 8, 2), x=first.y)
print(second.y.size)
```

```text
(2,)
```

Plugging in means *sharing neurons*: `second.x` and `first.y` are the same six neurons, not two rows with a cable between them.

## Loops and recursion

Nothing has to run from an input to an output. Cables can go both ways, back to where they came from, or in a circle. The only condition is that every loop has at least one cable marked `next=True`, because a loop within a single step has no order to compute it in.

A shape can also be built out of smaller versions of itself. Python's own recursion does the work:

```python
def modules(depth):
    """A hub that talks both ways with the hubs of four smaller versions of itself."""
    shape = Shape(f"Level {depth}")
    hub = shape.neurons("hub", response="tanh")
    if depth > 0:
        part = shape.add("part", modules(depth - 1), copies=4)
        shape.cable(part.hub, hub, next=True)
        shape.cable(hub, part.hub, next=True)
    return shape


print(count(modules(5)))
```

```text
{'neurons': 1365, 'wires': 2728, 'learned': 40}
```

## Copies

`copies=3` places a shape three times, side by side. The copies share their weights. For weights of their own, say `own=True`:

```python
shared, own = Shape("Shared"), Shape("Own")
shared.add("part", MLP(4, 8, 2), copies=3)
own.add("part", MLP(4, 8, 2), copies=3, own=True)
print(count(shared)["learned"], count(own)["learned"])
```

```text
58 174
```

## Weights that come from other neurons

With `weights_from`, the learned weights of a placed shape are the values of other neurons. That is a hypernetwork:

```python
target = MLP(4, 5, 3)
needed = count(target)["learned"]

net = Shape("Hypernetwork")
z, x = net.open("z", 6), net.open("x", 4)
hyper = net.add("hyper", MLP(6, 10, needed), x=z)
main = net.add("main", target, x=x, weights_from=hyper.y)
```

A wire can't be multiplied by a neuron, so each such wire turns into two squaring neurons, which is exact:

$$
u\,w \;=\; \tfrac14\Big(\underbrace{(u+w)^2}_{\text{first neuron}} - \underbrace{(u-w)^2}_{\text{second neuron}}\Big)
$$

Here $u$ is the sender's value and $w$ is the value of the neuron that stands in for the weight.

## Ready-made shapes

`Switch`, `MLP`, `MaxPool`, `ResBlock`, `ResNet` and `AlexNet`. They are built with nothing but the calls above, so their source doubles as a set of examples.

## Looking at a shape as text

`print(net)` lists one level. `describe(net, deep=True)` adds every shape used inside.

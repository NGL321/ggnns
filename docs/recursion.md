# Recursion

A tree is a trunk with smaller trees on it. A shape is *recursive* in the same way: cut out the smaller shape inside it, and what's left is the same at every level.

```python
from polymer import Shape, copy, count, find_recursions, parse, unroll, with_levels

def fractal(level):
    shape = Shape(f"Fractal {level}")
    x = shape.open("x", 4)
    y = shape.neurons("y", 4, response="relu")
    shape.cable(x, y)
    if level:
        first = shape.add("first", fractal(level - 1), x=x)
        second = shape.add("second", fractal(level - 1), x=first.y)
        shape.cable(second.y, y, copy, fixed=1)
    return shape

(recursion,) = find_recursions(fractal(3))
print(recursion)
```

```text
3 levels, each with 2 of the next inside, down to Fractal 0
```

## Finding it in bare wires

`parse` looks for recursion too, and names the levels after each other:

```python
found = parse(unroll(fractal(3)))
print([vertex.shape.name for vertex in found.vertices.values() if hasattr(vertex, "shape")])
print(find_recursions(found)[0])
```

```text
['A level 3']
3 levels, each with 2 of the next inside, down to A level 0
```

Inside `A level 3` are two of `A level 2`, and so on. None of this comes from names, only from the wires.

## Using it at another depth

The point of having the rule is that you can run it again. `with_levels` gives the same network with more levels, or fewer:

```python
deeper = with_levels(found, 5)
print(count(deeper))
print(count(fractal(5)))
```

```text
{'neurons': 256, 'wires': 1132, 'learned': 1008}
{'neurons': 256, 'wires': 1132, 'learned': 1008}
```

So three levels of bare wires are enough to build the network with five. New learned weights start fresh when you unroll. New fixed weights are copies of those at the largest level.

If the recursion is only a part of a larger shape, `recursion.at(5)` gives you just that part.

## What counts

Think of each level as a shape with a hole in it, a **step**. Two things have to be the same at every level:

1. **What the step adds**: its own neurons and cables, how many holes it has, and how many copies are in each.
2. **How it connects to what's in the hole.** In the fractal above, the input `x` runs into every level at once: to `y`, to `first.y`, to `first.first.y`. That still follows a rule: "to your own `y`, and to the same place in your `first`". Such a rule is called a **port**, and it can go through any number of levels.

It takes two equal steps to see a recursion. One step alone is just a shape inside a shape.

**A chain doesn't count.** A stack of eight equal layers is two stacks of four, and each of those is two stacks of two. That is true, but it says nothing, since any other cut is as good. So if no part has more than two neighbors, it's a chain and not a recursion.

**One hole is a ladder.** With a single smaller shape inside, every level is joined only to the next. A U-shaped network with equal sizes is like that: down, something smaller, and up again. You can draw it as nested boxes or as a row of equal pairs, and it's the same graph. If you build it nested, `find_recursions` tells you so. `parse` doesn't look for it, and may show equal pairs as repeated blocks.

## How `parse` searches

1. Take groups of one or two neighbors that appear at least four times. They could be the bottom.
2. Put a few parts around two or three of them, in every way that appears more than once. That could be level 1.
3. Put the same step around those levels, and again, for as long as it works.
4. Keep the recursion that covers the most. If several cover the same, keep the one with the most levels.

As with [other blocks](parsing.md), a cut has to be better than its neighbors: if two equal groups overlap, only the one with the smaller boundary stays.

## Limits

- **Equal sizes only.** A step has to have the same sizes at every level. A U-Net that halves its image on the way down, or an FFT whose rows double, isn't found.
- **Small steps.** At most four things per level, counting the holes, and at most two rows at the bottom. Copies side by side have no such limit, since they are found first.
- **Tangles.** After 50,000 candidates in one block, the search stops with the best it has so far.
- **Look-alikes merge.** If two branches are wired so evenly that nothing tells their neurons apart, they end up in one row, and the recursion is hidden inside a listed cable. That is common in made-up random networks.
- **Something can be left out.** If the wiring fits more than one way of cutting, the search may find fewer levels than you put in, or none. The network itself is always kept exactly.

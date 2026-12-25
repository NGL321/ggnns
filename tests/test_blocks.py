"""Finding blocks that repeat."""

import re
from dataclasses import replace

import numpy as np
import pytest
from convolution import convolution
from gated_memories import gated_memories
from nested_modules import nested_modules
from ring_attractor import ring_attractor
from small_resnet import small_resnet
from two_way_hierarchy import two_way_hierarchy

from polymer import MLP, Flat, MaxPool, ResNet, Shape, copy, each, every, full, parse, unroll
from polymer.building import PlacedShape


def blocks(shape):
    """{name: shape, with the number of copies in front} for every block directly inside a shape."""
    return {
        name: f"{vertex.copies} x {vertex.shape.name}" if vertex.copies else vertex.shape.name
        for name, vertex in shape.vertices.items()
        if isinstance(vertex, PlacedShape)
    }


def without_names(flat):
    """The same graph, with neurons that are only called n0, n1, n2, ..."""
    flat.names = [f"n{number}" for number in range(len(flat.names))]
    return flat


def test_copies_side_by_side():
    parsed = parse(unroll(gated_memories(cells=5)))
    assert blocks(parsed) == {"cell": "5 x A"}
    assert list(parsed.vertices["cell"].shape.vertices) == ["a", "c", "gate.b", "k"]


@pytest.mark.parametrize("own", [False, True])
def test_whether_copies_share_their_weights(own):
    shape = Shape("copies")
    shape.add("m", MLP(2, 3, 1), copies=4, own=own)
    (block,) = parse(unroll(shape)).vertices.values()
    assert (block.copies, block.own) == (4, own)


def test_modules_inside_modules():
    parsed = parse(unroll(nested_modules(depth=3, branches=4)))
    found = []
    while blocks(parsed):
        found.append(blocks(parsed))
        parsed = parsed.vertices["part"].shape
    assert found == [{"part": f"4 x A level {level}"} for level in (2, 1, 0)]
    assert {name: vertex.size for name, vertex in parsed.vertices.items()} == {"hub": (), "cells": (8,)}


def test_the_same_block_in_different_sizes():
    assert blocks(parse(unroll(two_way_hierarchy(sizes=(24, 12, 6, 3))))) == {
        "area1": "A 24-12",
        "area2": "A 12-6",
        "area3": "A 6-3",
    }


def test_residual_blocks():
    parsed = parse(unroll(ResNet((1, 6), (2,), (3,), 2, stem=(3, 1, 1), pool=None)))
    assert blocks(parsed) == {"stem+stem_norm": "A", "stage1_0": "B", "stage1_1": "B", "stage1_2": "B"}
    assert blocks(parsed.vertices["stage1_0"].shape) == {"conv1+h": "A", "conv2+y": "A"}


def test_max_pooling_is_one_unit_used_twice():
    found = blocks(parse(unroll(small_resnet())))
    assert (found["pool"], found["pool#2"]) == ("B 64", "B 32")


def test_channels_are_pooled_separately():
    (channels,) = parse(unroll(MaxPool(5, 7, 3, 2))).vertices.values()
    assert channels.copies == 5


@pytest.mark.parametrize("network", [MLP(8, 8, 8, 8, 8, 8), convolution(), ring_attractor()], ids=lambda n: n.name)
def test_no_blocks_where_no_cut_is_better_than_another(network):
    assert blocks(parse(unroll(network))) == {}


def test_a_pair_that_appears_once_is_no_block():
    shape = Shape("once")
    x = shape.open("x", 4)
    shape.cable(shape.cable(x, shape.neurons("h", 4, response="relu")), shape.neurons("y", 2))
    shape.cable(x, x, copy, next=True)
    assert blocks(parse(unroll(shape))) == {}


@pytest.mark.parametrize(
    "network", [gated_memories(), nested_modules(), two_way_hierarchy(), small_resnet()], ids=lambda n: n.name
)
def test_the_structure_comes_from_the_wires_and_not_from_the_names(network):
    def outline(shape):
        """The text of a parsed shape without the names of its parts."""
        text = re.sub(r"\s+\S+: ", " ", str(shape))
        return sorted(re.sub(r"\S+ (-\[.*\]->) \S+", r"\1", line) for line in text.splitlines())

    flat = unroll(network)
    named = outline(parse(flat))
    assert outline(parse(without_names(flat))) == named


def shuffled(flat, seed):
    """The same graph, with its neurons stored in a random order."""
    order = np.random.default_rng(seed).permutation(len(flat.names))
    place = np.argsort(order)
    return replace(
        flat,
        names=[flat.names[neuron] for neuron in order],
        responses=[flat.responses[neuron] for neuron in order],
        pushes=flat.pushes[order],
        tops=flat.tops[order],
        senders=place[flat.senders],
        listeners=place[flat.listeners],
    )


@pytest.mark.parametrize("seed", range(2))
@pytest.mark.parametrize("network", [gated_memories(), small_resnet(), two_way_hierarchy()], ids=lambda n: n.name)
def test_nothing_gets_lost_when_the_order_is_random(network, seed):
    flat = shuffled(unroll(network), seed)
    assert unroll(parse(flat)) == flat


@pytest.mark.parametrize("seed", range(40))
def test_nothing_gets_lost_in_random_graphs(seed):
    random = np.random.default_rng(seed)
    neurons, wires, weights = random.integers(2, 30), random.integers(1, 120), random.integers(1, 20)
    flat = Flat(
        names=[f"n{number}" for number in range(neurons)],
        responses=random.choice(["straight", "relu", "tanh"], neurons).tolist(),
        pushes=random.integers(-1, weights, neurons),
        tops=random.choice([1.0, 5.0], neurons),
        senders=random.integers(0, neurons, wires),
        listeners=random.integers(0, neurons, wires),
        weight_ids=random.integers(0, weights, wires),
        next=random.random(wires) < 0.5,
        weights=random.choice([-1.0, 0.5, 1.0, 2.0], weights),
        fixed=random.random(weights) < 0.5,
    )
    assert unroll(parse(flat)) == flat


def random_shape(random, depth):
    """A shape with a few rows, a few smaller random shapes inside, and cables between whatever is there."""
    shape = Shape(f"Random {random.integers(10**9)}")
    ends = [
        shape.neurons(f"v{number}", int(random.integers(1, 5)), push=[None, "each", 0.5][random.integers(3)])
        for number in range(random.integers(1, 4))
    ]
    for number in range(random.integers(1, 3) if depth else 0):
        inner = random_shape(random, depth - 1)
        ends += vars(shape.add(f"p{number}", inner, copies=int(random.integers(4)), own=random.random() < 0.5)).values()
    for _ in range(random.integers(1, 7)):
        source, target = (ends[random.integers(len(ends))] for _ in range(2))
        rule = (full, every, copy, each)[random.integers(4)]
        if source.size != target.size:
            rule = full
        shape.cable(source, target, rule, next=True, fixed=[None, 1, -0.5][random.integers(3)])
    return shape


@pytest.mark.parametrize("seed", range(60))
def test_nothing_gets_lost_in_random_shapes(seed):
    random = np.random.default_rng(seed)
    flat = unroll(random_shape(random, depth=int(random.integers(3))))
    assert unroll(parse(flat)) == flat


def test_a_block_and_a_row_never_share_an_address():
    shape = Shape("clash")
    part = shape.add("pool", MLP(4, 4), copies=2)
    shape.cable(part.y, shape.neurons("pool0.x"))
    flat = unroll(shape)
    parsed = parse(flat)
    assert len(parsed.originals.neurons) == 5 and unroll(parsed) == flat


def ladder(steps):
    """Down a few rows and up again, with a shortcut at every step. The names go deeper and deeper."""
    shape = Shape(f"Ladder {steps}")
    x = shape.open("x", 4)
    down = shape.cable(x, shape.neurons("down", 4, response="relu"))
    up = shape.cable(down, shape.neurons("up", 4, response="relu"), copy, fixed=1)
    if steps:
        inner = shape.add("inner", ladder(steps - 1), x=down)
        shape.cable(inner.up, up)
    return shape


@pytest.mark.parametrize("steps", range(1, 6))
def test_blocks_with_nested_names_can_be_kept_apart(steps):
    """This used to go on forever: no number at the end of inner.inner helps next to a block called inner."""
    flat = unroll(ladder(steps))
    assert unroll(parse(flat)) == flat

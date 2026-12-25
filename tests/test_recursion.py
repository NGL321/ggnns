"""Shapes that contain themselves: finding the rule, and using it at other depths."""

from collections import Counter

import numpy as np
import pytest
from fractal_network import Fractal, fractal_network
from gated_memories import gated_memories
from nested_modules import nested_modules
from ring_attractor import ring_attractor
from small_resnet import small_resnet
from test_blocks import ladder, without_names
from two_way_hierarchy import two_way_hierarchy

from polymer import MLP, Shape, count, find_recursions, parse, unroll, with_levels


def tree(levels, branches=2, own=True):
    """Every hub adds up what the hubs below it send."""
    shape = Shape(f"Tree {levels}")
    hub = shape.neurons("hub", 3, response="relu")
    if levels:
        parts = shape.add("branch", tree(levels - 1, branches, own), copies=branches, own=own)
        shape.cable(parts.hub, hub)
    return shape


def fingerprint(flat, rounds=12):
    """The same for graphs that differ only in the names and the order of their neurons.

    Every neuron is described by its response, then by what it hears and who hears it, and so on.
    """
    looks = list(flat.responses)
    for _ in range(rounds):
        around = [[] for _ in looks]
        for sender, listener, later in zip(flat.senders, flat.listeners, flat.next):
            around[listener].append(("hears", looks[sender], bool(later)))
            around[sender].append(("sends", looks[listener], bool(later)))
        looks = [hash((look, tuple(sorted(some)))) for look, some in zip(looks, around)]
    return Counter(looks)


def modules(levels):
    return nested_modules(levels, branches=2)


FAMILIES = [modules, tree, lambda levels: tree(levels, own=False), lambda levels: Fractal(levels, 3), ladder]
NAMES = ["modules", "tree", "tree with shared weights", "fractal", "ladder"]


@pytest.mark.parametrize("build", FAMILIES, ids=NAMES)
def test_the_rule_at_every_depth_is_what_building_it_that_deep_gives(build):
    (recursion,) = find_recursions(build(3))
    assert recursion.levels == 3
    for levels in range(6):
        grown, built = recursion.at(levels), build(levels)
        assert count(grown) == count(built)
        assert Counter(unroll(grown).names) == Counter(unroll(built).names)
        assert fingerprint(unroll(grown)) == fingerprint(unroll(built))


@pytest.mark.parametrize("build", [modules, fractal_network], ids=["modules", "fractal"])
def test_the_rule_is_found_in_bare_wires(build):
    found = parse(without_names(unroll(build(3))))
    assert [recursion.levels for recursion in find_recursions(found)] == [3]
    for levels in range(1, 6):
        grown, built = with_levels(found, levels), build(levels)
        assert count(grown) == count(built)
        assert fingerprint(unroll(grown)) == fingerprint(unroll(built))


def test_parsing_a_recursion_loses_nothing():
    flat = unroll(fractal_network(4))
    assert unroll(parse(flat)) == flat


def test_levels_are_named_after_each_other():
    found = parse(unroll(fractal_network(3)))
    names, inside = [], found.vertices["body"].shape
    while "first" in inside.vertices:
        names.append(inside.name)
        inside = inside.vertices["first"].shape
    assert [*names, inside.name] == ["A level 3", "A level 2", "A level 1", "A level 0"]


@pytest.mark.parametrize(
    "network",
    [MLP(*[4] * 16), ring_attractor(), gated_memories(), small_resnet(), two_way_hierarchy()],
    ids=lambda network: network.name,
)
def test_chains_and_plain_repeats_are_no_recursion(network):
    assert find_recursions(network) == []
    assert find_recursions(parse(unroll(network))) == []


def test_two_levels_that_differ_are_no_recursion():
    inner = tree(1)
    outer = Shape("Other")
    parts = outer.add("branch", inner, copies=2, own=True)
    outer.cable(parts.hub, outer.neurons("hub", 3, response="tanh"))
    assert find_recursions(outer) == []


def test_a_wire_that_breaks_the_pattern_breaks_the_recursion():
    shape = Fractal(3, 3)
    shape.cables = shape.cables[1:]
    (recursion,) = find_recursions(shape)
    assert recursion.levels == 2


def test_parallel_cables_stay_apart():
    """Equal cables between the same two ends once collapsed into one when a recursion was grown."""

    def build(levels):
        shape = Shape(f"Twice {levels}")
        hub = shape.neurons("hub", 2)
        for name in ("one", "other") if levels else ():
            part = shape.add(name, build(levels - 1))
            shape.cable(hub, part.hub, next=True)
            shape.cable(hub, part.hub, next=True)
        return shape

    assert count(with_levels(build(2), 4)) == count(build(4))


def test_many_rows_that_look_alike_are_no_problem():
    """Comparing every order of 14 equal rows once filled the memory."""
    shape = Shape("Alike")
    part = shape.add("part", MLP(2, 2), copies=2)
    for number in range(14):
        shape.cable(part.y, shape.neurons(f"row{number}", 2))
    assert find_recursions(shape) == []


def test_fixed_weights_come_along():
    flat = unroll(with_levels(nested_modules(2, 2), 4))
    assert set(np.round(flat.weights, 3)) == {0.1, 0.2, 0.3, 0.5, 0.125}


def test_what_cannot_be_grown_says_so():
    with pytest.raises(ValueError, match="no recursion"):
        with_levels(MLP(2, 3), 4)
    outer = Shape("Outer")
    outer.add("middle", fractal_network(2, 3))
    with pytest.raises(ValueError, match="deeper inside"):
        with_levels(outer, 4)
    (recursion,) = find_recursions(tree(3))
    with pytest.raises(ValueError, match="below 0"):
        recursion.at(-1)

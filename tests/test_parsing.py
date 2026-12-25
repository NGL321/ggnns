import pytest
from convolution import convolution
from gated_memories import gated_memories, with_weights
from grid_sheet import grid_sheet
from hopfield import PICTURES, hopfield
from hypernetwork import hypernetwork
from nested_modules import nested_modules
from ring_attractor import ring_attractor
from small_resnet import small_resnet
from turner import turner
from two_way_hierarchy import two_way_hierarchy

from polymer import MLP, MaxPool, Shape, copy, count, monomers, parse, unroll


def copies(own):
    shape = Shape("own copies" if own else "shared copies")
    shape.add("m", MLP(2, 3, 1), copies=4, own=own)
    return shape


def cables(shape):
    return [line.strip() for line in str(shape).splitlines() if "->" in line]


@pytest.mark.parametrize(
    "network",
    [
        MLP(4, 5, 3),
        convolution(),
        turner(),
        gated_memories(),
        hypernetwork(),
        small_resnet(),
        MaxPool(2, 7, 3, 2),
        MaxPool(2, 8, 3, 2, pad=1),
        copies(own=False),
        copies(own=True),
        ring_attractor(),
        grid_sheet(),
        hopfield(PICTURES.values()),
        two_way_hierarchy(),
        nested_modules(),
    ],
    ids=lambda network: network.name,
)
@pytest.mark.parametrize("blocks", [True, False])
def test_parsing_loses_nothing(network, blocks):
    flat = unroll(network)
    parsed = parse(flat, blocks=blocks)
    assert unroll(parsed) == flat
    assert count(parsed) == count(network)


def test_rules_are_found_again():
    assert cables(parse(unroll(convolution()))) == ["x -[slide 3]-> y"]
    assert cables(parse(unroll(MLP(4, 5, 3)))) == ["x -[full]-> h1", "h1 -[full]-> y"]


def test_convolutions_are_recognized_in_a_residual_network():
    parsed = parse(unroll(small_resnet()), blocks=False)
    assert len(parsed.vertices) == 21 and len(parsed.cables) == 26
    assert "stage1_0.h -[full, slide 3 pad 1, slide 3 pad 1]-> stage1_0.conv2" in cables(parsed)


def test_cables_on_top_of_each_other_are_separated():
    assert cables(parse(unroll(ring_attractor())))[1:] == [
        "direction -[every]-> direction next fixed",
        "direction -[ring 15]-> direction next fixed",
    ]


def test_edges_that_are_joined_are_recognized():
    assert "sheet -[ring 7, ring 7]-> sheet next fixed" in cables(parse(unroll(grid_sheet())))


def test_padding_leaves_some_wires_listed():
    flat = unroll(MaxPool(2, 8, 3, 2, pad=1))
    assert "listed" in str(parse(flat)) and unroll(parse(flat)) == flat


def test_wiring_makes_the_groups_and_weights_make_the_names():
    flat = with_weights(gated_memories())
    before = parse(flat, blocks=False)
    assert before.vertices["cell*.gate.b"].note == "3 switch"
    assert before.vertices["cell*.k"].note == "3 keeper + relay"

    flat.weights[1] = -0.1
    after = parse(flat, blocks=False)
    assert after.vertices["cell*.gate.b"].note == "3 mixer"
    assert cables(after) == cables(before)


def test_the_result_is_an_ordinary_shape():
    parsed = parse(unroll(gated_memories()))
    assert count(parsed) == count(gated_memories())


def listener(*weights, push=0.0, response="straight", next=False):
    """One neuron that hears a neuron per weight."""
    shape = Shape("listener")
    y = shape.neurons("y", response=response, push=push)
    for number, weight in enumerate(weights):
        shape.cable(shape.open(f"x{number}"), y, copy, fixed=weight)
    return unroll(shape)


@pytest.mark.parametrize(
    "flat, name",
    [
        (listener(), "source"),
        (listener(2), "relay"),
        (listener(2, -3), "mixer"),
        (listener(1, -5, response="relu"), "switch"),
        (listener(1, -0.5, response="relu"), "mixer"),
        (listener(1, 1, push=-1.0, response="relu"), "switch"),
        (listener(1, -5), "mixer"),
    ],
)
def test_monomers(flat, name):
    assert monomers(flat)[0] == (name,)


def test_a_keeper_hears_itself():
    shape = Shape("keeper")
    k = shape.neurons("k")
    shape.cable(k, k, copy, next=True, fixed=0.9)
    assert monomers(unroll(shape)) == [("keeper",)]


@pytest.mark.parametrize("back, name", [(-1, "turner"), (1, "relay")])
def test_a_turner_needs_opposite_signs(back, name):
    shape = Shape("pair")
    x, y = shape.neurons("x"), shape.neurons("y")
    shape.cable(x, y, copy, next=True, fixed=1)
    shape.cable(y, x, copy, next=True, fixed=back)
    assert monomers(unroll(shape)) == [(name,), (name,)]

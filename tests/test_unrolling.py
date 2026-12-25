import numpy as np
import pytest
from full_size import resnet18
from gated_memories import gated_memories
from helpers import outputs, relu, sizes, weights_between
from hypernetwork import hypernetwork
from small_resnet import small_resnet

from polymer import MLP, AlexNet, MaxPool, Shape, copy, count, parse, unroll
from polymer.building import Reference
from polymer.unrolling.bundle import Bundle


def test_neurons_are_named_by_vertex_and_place():
    shape = Shape("names")
    shape.open("one")
    shape.neurons("row", 2)
    shape.neurons("image", 1, 2)
    assert unroll(shape).names == ["one", "row[0]", "row[1]", "image[0,0]", "image[0,1]"]


def test_plugged_ends_share_neurons():
    flat = unroll(gated_memories(cells=1))
    assert flat.names == ["cell0.a", "cell0.c", "cell0.gate.b", "cell0.k"]


@pytest.mark.parametrize("own, learned", [(False, 1), (True, 4)])
def test_copies_share_weights_unless_they_are_their_own(own, learned):
    one = count(MLP(2, 3, 1))["learned"]
    shape = Shape("copies")
    shape.add("m", MLP(2, 3, 1), copies=4, own=own)
    assert count(shape)["learned"] == learned * one
    assert sizes(unroll(shape)) == count(shape)


def test_copies_of_copies_share_too():
    inner = Shape("inner")
    inner.add("m", MLP(2, 1), copies=2)
    outer = Shape("outer")
    outer.add("i", inner, copies=3)
    flat = unroll(outer)
    assert flat.names[0] == "i0.m0.x[0]" and len(flat.names) == 18
    assert sizes(flat)["learned"] == 3


def test_a_push_can_be_shared_along_the_first_axis():
    shape = Shape("pushes")
    shape.neurons("image", 2, 3, push="first")
    shape.neurons("held", 3, push=1.5)
    flat = unroll(shape)
    assert flat.pushes.tolist() == [0, 0, 0, 1, 1, 1, 2, 2, 2]
    assert flat.push_values()[-3:].tolist() == [1.5, 1.5, 1.5]
    assert flat.fixed.tolist() == [False, False, True]


def test_the_seed_decides_the_weights():
    network = MLP(3, 4, 2)
    assert unroll(network, seed=1) == unroll(network, seed=1)
    assert unroll(network, seed=1) != unroll(network, seed=2)


@pytest.mark.parametrize(
    "network",
    [MLP(4, 5, 3), MaxPool(2, 7, 3, 2), gated_memories(), hypernetwork(), small_resnet()],
    ids=lambda network: network.name,
)
def test_count_agrees_with_the_unrolled_graph(network):
    assert count(network) == sizes(unroll(network))


def test_known_sizes():
    assert count(AlexNet())["learned"] == 61_100_840
    assert count(resnet18())["learned"] == 11_689_512


def test_predicted_weights_multiply_exactly():
    flat = unroll(hypernetwork())
    random = np.random.default_rng(3)
    for _ in range(20):
        inputs = {"z": random.normal(size=3), "x": random.normal(size=4)}
        predicted = outputs(flat, "hyper.y", inputs)
        push1, push2, weights1, weights2 = np.split(predicted, [5, 8, 28])
        hidden = relu(weights1.reshape(5, 4) @ inputs["x"] + push1)
        expected = weights2.reshape(3, 5) @ hidden + push2
        assert np.allclose(outputs(flat, "main.y", inputs), expected, atol=1e-12)


def test_low_rank_really_is_low_rank():
    flat = unroll(hypernetwork())
    product = weights_between(flat, "y_to_out", "out") @ weights_between(flat, "main.y", "y_to_out")
    assert product.shape == (6, 3) and np.linalg.matrix_rank(product) == 2


def test_two_predicted_cables_between_the_same_ends():
    target = Shape("target")
    x, y = target.open("x"), target.neurons("y")
    target.cable(x, y)
    target.cable(x, y, next=True)
    network = Shape("network")
    weights = network.open("w", 2)
    network.add("t", target, weights_from=weights)
    flat = unroll(network)
    assert len(set(flat.names)) == len(flat.names)
    assert outputs(flat, "t.y", {"t.x": 3, "w": [2, 10]}).tolist() == [36]


def test_predicted_weights_have_to_fit():
    network = Shape("network")
    network.add("m", MLP(2, 3), weights_from=network.open("w", 5))
    with pytest.raises(ValueError, match="m needs 9 weights, but gets 5"):
        unroll(network)


def test_a_parsed_shape_can_be_placed_like_any_other():
    parsed = parse(unroll(gated_memories()))
    network = Shape("network")
    network.add("p", parsed, copies=2, own=True)
    assert count(network) == {"neurons": 24, "wires": 24, "learned": 8}
    assert unroll(network).names[0] == "p0.cell0.a"


def test_a_cable_can_reach_into_copies_of_copies():
    inner = Shape("inner")
    inner.open("x")
    middle = Shape("middle")
    middle.add("i", inner, copies=2)
    outer = Shape("outer")
    outer.add("m", middle, copies=3)
    y = outer.neurons("y", 6)
    outer.cable(Reference(("m", "i", "x"), (6,)), y, copy, fixed=1)
    flat = unroll(outer)
    assert [flat.names[sender] for sender in flat.senders] == [f"m{m}.i{i}.x" for m in range(3) for i in range(2)]


def test_bundles_cut_across_stretches():
    bundle = Bundle((range(0, 3), range(10, 13)))
    assert bundle.part(2, 5).positions().tolist() == [2, 10, 11]
    assert [half.positions().tolist() for half in bundle.split(2)] == [[0, 1, 2], [10, 11, 12]]


def test_a_shape_can_be_used_again_after_unrolling():
    network = Shape("network")
    x = network.open("x")
    network.cable(x, network.neurons("y"), copy)
    before = str(network)
    unroll(network)
    assert str(network) == before

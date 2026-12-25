import numpy as np
import pytest

from polymer import MLP, Flat, Shape, copy, unroll


@pytest.fixture
def pair():
    """x -> y within a step with weight 2, and y -> x to the next step with weight -3."""
    shape = Shape("pair")
    x, y = shape.neurons("x"), shape.neurons("y")
    shape.cable(x, y, copy, fixed=2)
    shape.cable(y, x, copy, next=True, fixed=-3)
    return unroll(shape)


def test_matrix_rows_listen_and_columns_send(pair):
    assert pair.matrix().tolist() == [[0, 0], [2, 0]]
    assert pair.matrix(next=True).tolist() == [[0, -3], [0, 0]]


def test_where_finds_a_row_or_one_neuron():
    flat = unroll(MLP(2, 10, 1))
    assert flat.where("h1").tolist() == list(range(2, 12))
    assert flat.where("h1[1]").tolist() == [3]
    with pytest.raises(KeyError, match="h2"):
        flat.where("h2")


def test_parallel_wires_add_up():
    shape = Shape("parallel")
    x, y = shape.neurons("x"), shape.neurons("y")
    shape.cable(x, y, fixed=1)
    shape.cable(x, y, fixed=5)
    assert unroll(shape).matrix()[1, 0] == 6


def test_order_of_neurons_does_not_matter(pair):
    swapped = Flat(
        names=pair.names[::-1],
        responses=pair.responses[::-1],
        pushes=pair.pushes[::-1],
        tops=pair.tops[::-1],
        senders=1 - pair.senders,
        listeners=1 - pair.listeners,
        weight_ids=pair.weight_ids,
        next=pair.next,
        weights=pair.weights,
        fixed=pair.fixed,
    )
    assert swapped == pair


def test_a_different_weight_makes_a_different_graph():
    one, other = unroll(MLP(2, 3, 1)), unroll(MLP(2, 3, 1))
    assert one == other
    other.weights[-1] += 1
    assert one != other


def test_save_and_load(tmp_path):
    flat = unroll(MLP(3, 4, 2), seed=1)
    flat.save(tmp_path / "network.json")
    loaded = Flat.load(tmp_path / "network.json")
    assert loaded == flat
    assert loaded.next.dtype == bool and np.array_equal(loaded.weights, flat.weights)

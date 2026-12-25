import pytest

from polymer import MLP, Shape, Switch, copy, count, describe, slide


@pytest.fixture
def shape():
    return Shape("test")


def test_cable_returns_its_target_so_cables_can_be_chained(shape):
    x, y = shape.open("x", 3), shape.neurons("y", 2)
    assert shape.cable(x, y) is y


def test_full_ignores_the_axes(shape):
    image, row = shape.open("image", 2, 4, 4), shape.neurons("row", 5)
    shape.cable(image, row)
    (axis,) = shape.cables[0].axes
    assert (axis.senders, axis.listeners) == (32, 5)


def test_one_rule_applies_to_every_axis(shape):
    small, large = shape.neurons("small", 3, 3), shape.open("large", 5, 5)
    shape.cable(large, small, slide(3))
    assert shape.cables[0].rules == "slide 3, slide 3"


def test_names_can_be_used_once(shape):
    shape.open("x")
    with pytest.raises(ValueError, match="already has a vertex called x"):
        shape.neurons("x")


def test_rules_are_checked_when_the_cable_is_added(shape):
    x, y = shape.open("x", 3), shape.neurons("y", 4)
    with pytest.raises(ValueError, match="copy needs equal sizes"):
        shape.cable(x, y, copy)
    with pytest.raises(ValueError, match="one rule per axis"):
        shape.cable(x, y, copy, copy)
    assert shape.cables == []


def test_plugs_have_to_fit(shape):
    x = shape.open("x", 3)
    with pytest.raises(ValueError, match=r"m.x has size \(2,\)"):
        shape.add("m", MLP(2, 1), x=x)


def test_copies_add_an_axis_to_every_end(shape):
    ends = shape.add("m", MLP(2, 3, 1), copies=4)
    assert (ends.x.size, ends.h1.size, ends.y.size) == ((4, 2), (4, 3), (4, 1))


def test_low_rank_goes_through_a_few_plain_neurons(shape):
    x, y = shape.open("x", 10), shape.neurons("y", 10)
    shape.low_rank(x, y, rank=2)
    assert shape.vertices["x_to_y"].size == (2,)
    assert count(shape)["learned"] == 10 * 2 + 2 * 10


def test_describe():
    cell = Shape("Cell")
    signal, control = cell.open("a", top=5), cell.open("c")
    gate = cell.add("gate", Switch(), a=signal, c=control)
    memory = cell.neurons("k")
    cell.cable(gate.b, memory, copy, next=True)
    network = Shape("Network")
    network.add("cell", cell, copies=3)

    assert str(cell).splitlines() == [
        "Cell",
        "  a: 1 open",
        "  c: 1 open",
        "  gate: Switch  (a = a, c = c)",
        "  k: 1 straight",
        "  gate.b -[copy]-> k next",
    ]
    assert str(network) == "Network\n  cell: 3 x Cell"
    assert [part.splitlines()[0] for part in describe(network, deep=True).split("\n\n")] == [
        "Network",
        "Cell",
        "Switch",
    ]

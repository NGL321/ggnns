import numpy as np
import pytest
from convolution import convolution
from gated_memories import gated_memories, with_weights
from helpers import outputs, weights_between
from turner import turner

from polymer import MLP, Shape, copy, run, unroll


def test_convolution_matches_numpy():
    flat = unroll(convolution())
    x = np.arange(7.0) ** 2
    assert np.allclose(outputs(flat, "y", {"x": x}), np.convolve(x, flat.weights[::-1], "valid"))


def test_a_shortcut_adds_the_input():
    shape = Shape("residual")
    x = shape.open("x", 2)
    h = shape.cable(x, shape.neurons("h", 3))
    y = shape.cable(h, shape.neurons("y", 2))
    shape.cable(x, y, copy, fixed=1)
    flat = unroll(shape)

    into_h = weights_between(flat, "x", "h")
    out_of_h = weights_between(flat, "h", "y")
    signal = np.array([1.0, -2.0])
    assert np.allclose(outputs(flat, "y", {"x": signal}), out_of_h @ into_h @ signal + signal)


def test_running_is_the_matrix_applied_until_it_settles():
    flat = unroll(MLP(3, 4, 4, 2, response="straight"), seed=5)
    x = np.array([1.0, 2.0, 3.0])
    values = np.zeros(len(flat.names))
    for _ in range(4):
        values = flat.matrix() @ values + flat.push_values()
        values[:3] = x
    assert np.allclose(values, run(flat, {"x": x})[0])


def test_a_memory_adds_up_while_its_switch_is_open():
    flat = with_weights(gated_memories())
    inputs = {"cell0.a": 3, "cell1.a": 3, "cell2.a": 3, "cell1.c": 1}
    history = run(flat, inputs, steps=4)
    assert np.allclose(history[:, flat.where("cell0.k")].ravel(), [0, 3, 5.7, 8.13])
    assert not history[:, flat.where("cell1.k")].any()


def test_a_single_pulse_arrives_once():
    flat = with_weights(gated_memories(cells=1))
    inputs = [{"cell0.a": signal, "cell0.c": 0} for signal in (1, 0, 0, 0)]
    history = run(flat, inputs, steps=4)
    assert np.allclose(history[:, flat.where("cell0.gate.b")].ravel(), [0, 1, 0, 0])
    assert np.allclose(history[:, flat.where("cell0.k")].ravel(), [0, 0, 1, 0.9])


def test_a_turner_comes_back_after_four_steps():
    history = run(unroll(turner()), {}, steps=8, start=[2, 1])
    assert history[3].tolist() == history[7].tolist() == [2, 1]
    assert history[0].tolist() == [-1, 2]


@pytest.mark.parametrize("response, expected", [("straight", -3), ("relu", 0), ("square", 9), ("tanh", np.tanh(-3))])
def test_responses(response, expected):
    shape = Shape("one")
    shape.cable(shape.open("x"), shape.neurons("y", response=response), fixed=1)
    assert outputs(unroll(shape), "y", {"x": -3}) == expected


def test_a_loop_within_one_step_is_refused():
    shape = Shape("loop")
    x, y = shape.neurons("x"), shape.neurons("y")
    shape.cable(x, y)
    shape.cable(y, x)
    with pytest.raises(ValueError, match="next=True"):
        run(unroll(shape), {})

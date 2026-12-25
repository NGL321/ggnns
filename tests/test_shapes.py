"""Compare the ready-made shapes with the same networks written in plain NumPy."""

import numpy as np
import pytest
from helpers import cable_weights, channel_pushes, outputs, relu, weights_between
from small_resnet import small_resnet

from polymer import MLP, MaxPool, unroll


def convolve(image, kernels, stride, pad):
    """image: (channels, side, side). kernels: (channels out, channels in, width, width)."""
    width = kernels.shape[-1]
    padded = np.pad(image, ((0, 0), (pad, pad), (pad, pad)))
    side = (padded.shape[1] - width) // stride + 1
    result = np.empty((len(kernels), side, side))
    for row, column in np.ndindex(side, side):
        down, across = row * stride, column * stride
        window = padded[:, down : down + width, across : across + width]
        result[:, row, column] = (kernels * window).sum(axis=(1, 2, 3))
    return result


def max_pool(image, width, stride, pad):
    padded = np.pad(image, ((0, 0), (pad, pad), (pad, pad)))
    side = (padded.shape[1] - width) // stride + 1
    result = np.empty((len(image), side, side))
    for row, column in np.ndindex(side, side):
        down, across = row * stride, column * stride
        result[:, row, column] = padded[:, down : down + width, across : across + width].max(axis=(1, 2))
    return result


def test_mlp():
    flat = unroll(MLP(3, 5, 4, 2), seed=2)
    x = np.array([1.0, -2.0, 0.5])
    h1 = relu(weights_between(flat, "x", "h1") @ x)
    h2 = relu(weights_between(flat, "h1", "h2") @ h1)
    assert np.allclose(outputs(flat, "y", {"x": x}), weights_between(flat, "h2", "y") @ h2)


@pytest.mark.parametrize("side, width, stride, pad", [(8, 2, 2, 0), (7, 3, 2, 0), (8, 3, 2, 1), (5, 3, 1, 1)])
def test_max_pool(side, width, stride, pad):
    image = np.random.default_rng(0).random((2, side, side))
    pooled = outputs(unroll(MaxPool(2, side, width, stride, pad)), "y", {"x": image})
    assert np.allclose(pooled, max_pool(image, width, stride, pad).ravel())


def test_small_resnet():
    flat = unroll(small_resnet())
    image = np.random.default_rng(1).random((3, 8, 8))

    def conv(signal, source, target, channels, width, stride, pad):
        kernels = cable_weights(flat, source, target).reshape(channels, len(signal), width, width)
        return convolve(signal, kernels, stride, pad)

    def normalize(signal, source, target):
        scale = cable_weights(flat, source, target)[:, None, None]
        return scale * signal + channel_pushes(flat, target, len(signal))

    def check(name, expected):
        assert np.allclose(outputs(flat, name, {"x": image}), expected.ravel()), name

    signal = conv(image, "x", "stem", channels=2, width=3, stride=1, pad=1)
    signal = max_pool(relu(normalize(signal, "stem", "stem_norm")), width=2, stride=2, pad=0)
    check("pool.y", signal)

    source = "pool.y"
    for block, channels, stride in ("stage1_0", 2, 1), ("stage2_0", 4, 2):
        names = [f"{block}.{part}" for part in ("conv1", "h", "conv2", "y", "short", "short_norm")]
        conv1, h, conv2, y, short, short_norm = names
        path = conv(signal, source, conv1, channels, width=3, stride=stride, pad=1)
        path = relu(normalize(path, conv1, h))
        path = normalize(conv(path, h, conv2, channels, width=3, stride=1, pad=1), conv2, y)
        if stride > 1:
            skip = conv(signal, source, short, channels, width=1, stride=stride, pad=0)
            signal = normalize(skip, short, short_norm)
        signal = relu(path + signal)
        check(y, signal)
        source = y

    pushes = flat.push_values()[flat.where("y")]
    check("y", weights_between(flat, "mean", "y") @ signal.mean(axis=(1, 2)) + pushes)

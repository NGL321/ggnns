"""Small tools that several tests use."""

import numpy as np

from polymer import run


def relu(values):
    return np.maximum(values, 0)


def outputs(flat, name, inputs):
    """The values of one row of neurons after a single step."""
    return run(flat, inputs)[0, flat.where(name)]


def weights_between(flat, source, target):
    """The matrix of weights from one row to another. Rows listen and columns send."""
    matrix = flat.matrix() + flat.matrix(next=True)
    return matrix[np.ix_(flat.where(target), flat.where(source))]


def cable_weights(flat, source, target):
    """The different weights on the wires from one row to another, in order of ID."""
    joined = np.isin(flat.senders, flat.where(source)) & np.isin(flat.listeners, flat.where(target))
    return flat.weights[np.unique(flat.weight_ids[joined])]


def channel_pushes(flat, name, channels):
    """One push per channel, shaped to be added to an image."""
    pushes = flat.push_values()[flat.where(name)]
    return pushes.reshape(channels, -1)[:, :1, None]


def sizes(flat):
    """What `count` should say about a graph that has been written out."""
    return {
        "neurons": len(flat.names),
        "wires": len(flat.senders),
        "learned": int((~flat.fixed).sum()),
    }

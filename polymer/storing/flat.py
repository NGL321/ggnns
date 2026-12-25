"""The flat graph: every neuron and every wire."""

import json
from dataclasses import dataclass, fields

import numpy as np


@dataclass(eq=False)
class Flat:
    """A network as three tables: neurons, wires and weights.

    Neurons
        names       one name per neuron, such as "h[3]" or "cell0.k"
        responses   the name of each neuron's response, such as "relu"
        pushes      the weight ID of each neuron's constant input, or -1 for none
        tops        the largest signal each neuron is expected to send

    Wires
        senders     position of the neuron each wire leaves
        listeners   position of the neuron each wire reaches
        weight_ids  which weight each wire uses; wires can share one
        next        True if the wire carries the previous step's value

    Weights
        weights     the values
        fixed       True for weights that are never learned
    """

    names: list
    responses: list
    pushes: np.ndarray
    tops: np.ndarray
    senders: np.ndarray
    listeners: np.ndarray
    weight_ids: np.ndarray
    next: np.ndarray
    weights: np.ndarray
    fixed: np.ndarray

    def where(self, name):
        """Positions of the neuron called `name`, or of every neuron in the row `name[...]`."""
        positions = [
            position for position, neuron in enumerate(self.names) if neuron == name or neuron.startswith(name + "[")
        ]
        if not positions:
            raise KeyError(f"no neurons are called {name}")
        return np.array(positions)

    def push_values(self):
        """Each neuron's constant input, or 0 for none."""
        values = np.zeros(len(self.names))
        pushed = self.pushes >= 0
        values[pushed] = self.weights[self.pushes[pushed]]
        return values

    def wire_weights(self):
        """The weight on each wire."""
        return self.weights[self.weight_ids]

    def matrix(self, next=False):
        """The weighted adjacency matrix. Rows listen and columns send."""
        size = len(self.names)
        matrix = np.zeros((size, size))
        chosen = self.next == next
        np.add.at(
            matrix,
            (self.listeners[chosen], self.senders[chosen]),
            self.wire_weights()[chosen],
        )
        return matrix

    def rows(self):
        """The three tables in a standard order, so two graphs can be compared."""
        neurons = sorted(zip(self.names, self.responses, self.pushes.tolist(), self.tops.tolist()))
        wires = sorted(
            zip(
                (self.names[sender] for sender in self.senders),
                (self.names[listener] for listener in self.listeners),
                self.weight_ids.tolist(),
                self.next.tolist(),
            )
        )
        weights = list(zip(self.weights.tolist(), self.fixed.tolist()))
        return neurons, wires, weights

    def __eq__(self, other):
        return isinstance(other, Flat) and self.rows() == other.rows()

    def __repr__(self):
        return f"Flat({len(self.names)} neurons, {len(self.senders)} wires, {len(self.weights)} weights)"

    def save(self, path):
        """Write the three tables to a JSON file."""
        tables = {}
        for field in fields(self):
            column = getattr(self, field.name)
            tables[field.name] = column.tolist() if isinstance(column, np.ndarray) else column
        with open(path, "w") as file:
            json.dump(tables, file)

    @classmethod
    def load(cls, path):
        """Read a graph written by `save`."""
        with open(path) as file:
            tables = json.load(file)
        column_types = {
            "pushes": int,
            "tops": float,
            "senders": int,
            "listeners": int,
            "weight_ids": int,
            "next": bool,
            "weights": float,
            "fixed": bool,
        }
        for name, column_type in column_types.items():
            tables[name] = np.array(tables[name], dtype=column_type)
        return cls(**tables)

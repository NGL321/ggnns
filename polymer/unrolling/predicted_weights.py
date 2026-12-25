"""Weights that are the values of other neurons."""


class PredictedWeights:
    """Gives each cable some neurons to read its weights from, as a `Bundle` instead of IDs."""

    def __init__(self, neurons, source):
        self.neurons = neurons
        self.source = source
        self.used = 0

    def learned(self, count, **details):
        start = self.used
        self.used += count
        return self.neurons.part(start, self.used)

    def fixed(self, count, values):
        return self.source.fixed(count, values)

    def check_all_used(self, name):
        """Raise ValueError unless there was exactly one neuron per weight."""
        if self.used != len(self.neurons):
            raise ValueError(f"{name} needs {self.used} weights, but gets {len(self.neurons)}")

"""Who each neuron hears."""


class Hearing:
    """Looks up the wires of a flat graph by listener.

    senders    for each neuron, a list of (sender, weight), one per wire
    strength   {(sender, listener): total weight between them}
    """

    def __init__(self, flat):
        self.senders = [[] for _ in flat.names]
        self.strength = {}
        for sender, listener, weight in zip(
            flat.senders.tolist(), flat.listeners.tolist(), flat.wire_weights().tolist()
        ):
            self.senders[listener].append((sender, weight))
            self.strength[sender, listener] = self.between(sender, listener) + weight

    def between(self, sender, listener):
        """The total weight from one neuron to another; 0 if no wire joins them."""
        return self.strength.get((sender, listener), 0)

    def others(self, neuron):
        """The (sender, weight) pairs of everyone the neuron hears except itself."""
        return [(sender, weight) for sender, weight in self.senders[neuron] if sender != neuron]

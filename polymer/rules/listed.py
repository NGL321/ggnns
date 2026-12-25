"""Listed: the wires written out one by one, for when no pattern fits."""

from .rule import Rule
from .wires import Wires


class Listed(Rule):
    """Holds its wires instead of working them out."""

    kind = "listed"

    def __init__(self, listener, sender, number):
        self.listed = Wires(listener, sender, number)

    def wires(self, senders, listeners):
        return self.listed

    def number_count(self, senders, listeners):
        return int(self.listed.number.max()) + 1

    def __str__(self):
        return f"{len(self.listed.listener)} wires, listed"

"""What every cable rule can do."""


class Rule:
    """How one axis of a cable is wired.

    A rule is told how many senders and listeners the axis has, and answers with wires.
    """

    kind = "rule"

    def check(self, senders, listeners):
        """Raise ValueError if the rule can't join these sizes."""

    def wires(self, senders, listeners):
        """Every wire along this axis, as `Wires`."""
        raise NotImplementedError

    def wire_count(self, senders, listeners):
        """How many wires there are."""
        return len(self.wires(senders, listeners).listener)

    def number_count(self, senders, listeners):
        """How many different weights those wires use."""
        raise NotImplementedError

    def __str__(self):
        return self.kind

"""One axis of a cable."""

from typing import NamedTuple

from .rule import Rule


class Axis(NamedTuple):
    """How many senders and listeners an axis has, and the rule that joins them."""

    senders: int
    listeners: int
    rule: Rule

    def wires(self):
        return self.rule.wires(self.senders, self.listeners)

    def wire_count(self):
        return self.rule.wire_count(self.senders, self.listeners)

    def number_count(self):
        return self.rule.number_count(self.senders, self.listeners)

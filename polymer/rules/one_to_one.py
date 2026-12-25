"""What `each` and `copy` have in common: listener i hears sender i."""

from .rule import Rule


class OneToOne(Rule):
    """Both ends must have the same size."""

    def check(self, senders, listeners):
        if senders != listeners:
            raise ValueError(f"{self.kind} needs equal sizes, but got {senders} and {listeners}")

    def wire_count(self, senders, listeners):
        return senders

"""A cable rule as plain data."""

from dataclasses import asdict, is_dataclass


def rule_data(rule):
    """The rule's kind, its settings, and how it prints. A listed rule includes its wires."""
    data = {"kind": rule.kind, "text": str(rule)}
    if is_dataclass(rule):
        return data | asdict(rule)
    wires = {name: column.tolist() for name, column in rule.listed._asdict().items()}
    return data | wires

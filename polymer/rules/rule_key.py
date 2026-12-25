"""Compare rules."""

from .listed import Listed


def rule_key(rule, exact):
    """Equal for rules of the same kind, or, with `exact`, for rules that are the same altogether.

    Listed wires have no pattern that could be alike, so they are always compared one by one.
    """
    if isinstance(rule, Listed):
        return " ".join(str(column.tolist()) for column in rule.listed)
    return str(rule) if exact else rule.kind

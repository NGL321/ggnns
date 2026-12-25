"""How well a label tells the family."""

from collections import Counter, defaultdict


def share_guessed(labels, families):
    """Guess each family from the other polymers with the same label. Returns the share that is right.

    A polymer that is alone with its label gets the largest family. Where two families are equally common,
    the guess counts as half right, and so on.
    """
    groups, everyone = defaultdict(Counter), Counter(families)
    for label, family in zip(labels, families):
        groups[label][family] += 1
    return sum(_credit(groups[label], everyone, family) for label, family in zip(labels, families)) / len(families)


def _credit(group, everyone, family):
    others = group - Counter([family]) or everyone - Counter([family])
    most = max(others.values())
    return (others[family] == most) / sum(number == most for number in others.values())

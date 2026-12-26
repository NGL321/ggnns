"""The four settings of the two signals: what a polymer can hear in one step."""

SETTINGS = ((0, 0), (1, 0), (0, 1), (1, 1))
NAMES = ("nothing", "A", "B", "A and B")


def words(longest):
    """Every sequence of up to this many settings, the shortest first. A setting is given by its number."""
    layer = [()]
    result = list(layer)
    for _ in range(longest):
        layer = [(*word, setting) for word in layer for setting in range(4)]
        result += layer
    return result

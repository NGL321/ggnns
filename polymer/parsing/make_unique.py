"""Keep names apart."""

from .row import Row


def make_unique(parts, names):
    """Add #2, #3, ... to names that would clash.

    Names are also addresses: a part x in a block b is found at b.x. So a row can't be called
    b.x if there is a block called b. Rows keep their names if possible, and blocks give way.
    """
    unique = {}
    for part in sorted(parts, key=lambda part: not isinstance(part, Row)):
        wanted = names[parts.index(part)]
        name, number = wanted, 2
        while any(_clash(part, name, other, taken) for other, taken in unique.items()):
            name, number = f"{wanted}#{number}", number + 1
        unique[part] = name
    return [unique[part] for part in parts]


def _clash(part, name, other, other_name):
    if name == other_name:
        return True
    return any(
        (one.endswith(".") and two.startswith(one)) or (two.endswith(".") and one.startswith(two))
        for one in _addresses(part, name)
        for two in _addresses(other, other_name)
    )


def _addresses(part, name):
    """Where the part's neurons are found: under its own name, or under a name for each copy."""
    if isinstance(part, Row):
        return [name]
    return [f"{name}{number}." for number in range(part.copies)] or [f"{name}."]

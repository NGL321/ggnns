"""A polymer in one line."""

from polymers import OUTPUTS, OUTSIDE

ORDER = ("1st", "2nd", "3rd")


def short_name(polymer):
    """Such as "mixer(A, relay(-A))". No two polymers have the same name.

    A return arrow is a monomer further out that has been named already. If there are several of its kind, "↩2nd mixer" is
    the second one from the outside. "the same turner" has been named already, but not further out.
    """
    return _name(polymer, 0, (), [])


def _name(polymer, number, above, named):
    named.append(number)
    path, heard = (*above, number), []
    for source, sign in zip(polymer.sources[number], polymer.signs[number]):
        minus = "-" if sign < 0 else ""
        if source in OUTSIDE:
            heard.append(minus + source)
            continue
        other, port = source
        kind = polymer.kinds[other]
        side = "2nd of " if port else "1st of " if OUTPUTS[kind] > 1 else ""
        if other in path:
            name = f"↩{_which(other, path, polymer.kinds)}"
        elif other in named:
            name = f"the same {_which(other, named, polymer.kinds)}"
        else:
            name = _name(polymer, other, path, named)
        heard.append(minus + side + name)
    return f"{polymer.kinds[number]}({', '.join(heard)})"


def _which(monomer, some, kinds):
    alike = [one for one in some if kinds[one] == kinds[monomer]]
    return kinds[monomer] if len(alike) == 1 else f"{ORDER[alike.index(monomer)]} {kinds[monomer]}"

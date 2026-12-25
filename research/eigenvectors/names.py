"""A polymer in one line."""

from polymers import OUTPUTS, OUTSIDE


def short_name(polymer):
    """Such as "mixer(A, relay(-A))". A return arrow is a monomer that has been named already."""
    return _name(polymer, 0, ())


def _name(polymer, number, above):
    heard = []
    for source, sign in zip(polymer.sources[number], polymer.signs[number]):
        minus = "-" if sign < 0 else ""
        if source in OUTSIDE:
            heard.append(minus + source)
            continue
        other, port = source
        second = "2nd of " if port else "1st of " if OUTPUTS[polymer.kinds[other]] > 1 else ""
        back = other in (*above, number)
        heard.append(minus + second + (f"↩{polymer.kinds[other]}" if back else _name(polymer, other, (*above, number))))
    return f"{polymer.kinds[number]}({', '.join(heard)})"

"""The polymers that do something no earlier one does."""

from polymers import census, family


def distinct(largest):
    """[(polymer, family)] of up to this many monomers."""
    return [
        (polymer, family(behaviors))
        for rows in census(largest).values()
        for polymer, behaviors, is_new in rows
        if is_new
    ]

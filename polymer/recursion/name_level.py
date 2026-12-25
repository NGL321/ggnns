"""Names for the levels of a recursion."""

import re


def name_level(name, level):
    """ "Level 2" at level 5 is "Level 5", and "Tree" at level 5 is "Tree level 5"."""
    without_number = re.sub(r"\s*\d+$", "", name)
    return f"{without_number} {level}" if without_number != name else f"{name} level {level}"

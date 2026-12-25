"""Letters as numbers."""

from string import ascii_uppercase


def letters(number):
    """A, B, ..., Z, AA, AB, ..."""
    text = ""
    number += 1
    while number:
        number, place = divmod(number - 1, 26)
        text = ascii_uppercase[place] + text
    return text

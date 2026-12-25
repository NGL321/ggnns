"""List the cables of one block."""

from .find_home import find_home


def cables_in(block, cables):
    """The cables that belong to a block itself and not to a block inside it, in a fixed order.

    They are sorted by where they start, then by where they end, and then by their rules.
    """
    rows = block.rows()
    places = {row: place for place, row in enumerate(rows)}

    def order(cable):
        rules = [str(axis.rule) for axis in cable.axes]
        return places[cable.source], places[cable.target], cable.next, cable.fixed is None, rules

    return sorted((cable for cable in cables if find_home(cable) is block), key=order)

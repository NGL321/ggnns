"""Where a cable belongs."""

from .strip_copies import strip_copies


def find_home(cable):
    """The innermost block that the whole cable is inside.

    A cable that runs from one copy to another isn't inside the copies, but around them.
    """
    around = []
    block = cable.source.parent
    while block:
        around.append(block)
        block = block.parent
    block = cable.target.parent
    while block not in around or strip_copies(cable.axes, block.copies_around()) is None:
        block = block.parent
    return block

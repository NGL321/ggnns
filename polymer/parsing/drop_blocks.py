"""Keep only the blocks that make the network simpler to describe."""

from collections import Counter

from .find_home import find_home


def drop_blocks(root, cables, kinds):
    """Unfold blocks that aren't worth their own name.

    root    the whole network
    kinds   {block: kind}, the same for blocks that are alike

    A block has to appear in more than one kind of place, or more than once in the same place.
    And naming it can't take more words than writing it out each time.
    """
    while dropped := _find_one_to_drop(root, cables, kinds):
        for block in [block for block in root.blocks() if kinds.get(block) == dropped]:
            block.parent.unfold(block)


def _find_one_to_drop(root, cables, kinds):
    uses = Counter(kinds[block] for block in root.blocks() if block in kinds)
    inside = Counter(find_home(cable) for cable in cables)
    for block in root.blocks():
        kind = kinds.get(block)
        if kind is None:
            continue
        size = len(block.parts) + inside[block]
        saves = (uses[kind] - 1) * size >= uses[kind] + 1
        if not saves or _always_in_the_same_place(root, kind, uses, kinds):
            return kind
    return None


def _always_in_the_same_place(root, kind, uses, kinds):
    """Whether every block of this kind is the only one of its kind in the same kind of larger block."""
    parents = [block.parent for block in root.blocks() if kinds.get(block) == kind]
    around = {kinds.get(parent) for parent in parents}
    (parent_kind,) = around if len(around) == 1 else (None,)
    return parent_kind is not None and uses[parent_kind] == uses[kind]

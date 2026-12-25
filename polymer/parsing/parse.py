"""Flat graph to shape."""

from .build_shape import build_shape
from .drop_blocks import drop_blocks
from .find_originals import find_originals
from .find_rows import find_rows
from .fold_copies import fold_copies
from .fold_repeats import fold_repeats
from .monomers import monomers
from .name_blocks import name_blocks
from .parsed_shape import ParsedShape


def parse(flat, name="parsed", blocks=True):
    """Find the structure in a flat graph.

    First, neurons that are wired alike are grouped into rows, with the simplest rule for each
    cable. Then rows are grouped into blocks: copies that stand side by side, and blocks that
    appear more than once. With `blocks=False`, it stops at the rows.

    Nothing gets lost: unroll(parse(flat)) == flat.
    """
    root, cables = find_rows(flat)
    if blocks:
        fold_copies(root, cables)
        kinds = {}
        for block in [*root.blocks(), root]:
            kinds |= fold_repeats(block, cables)
        drop_blocks(root, cables, kinds)
    name_blocks(root, cables, flat)

    shape = ParsedShape(name, flat, find_originals(root, cables))
    build_shape(root, cables, shape, [" + ".join(names) for names in monomers(flat)])
    return shape

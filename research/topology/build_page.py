"""Write the page: `python -m research.topology.build_page`. It makes page/index.html and page/data.js."""

from pathlib import Path

from research.given import all_polymers, short_name
from research.look.page import build_page, drawn
from research.topology.check import has_switch, linked_pairs, sort_into_types
from research.topology.holes import count_holes, only_concerns_the_push, only_hole

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["ring.js", "holes.js", "pairs.js", "surface.js", "start.js"]


def single_holes(types):
    """[{...}] for every kind of single hole, with its simplest polymers."""
    found = {}
    for form, polymers in types.items():
        if has_switch(form) or count_holes(form) != 1 or only_concerns_the_push(form):
            continue
        one = found.setdefault(only_hole(form), {"types": 0, "polymers": []})
        one["types"] += 1
        one["polymers"] += polymers
    return [
        {
            "what": what,
            "delay": delay,
            "sign": sign,
            "types": one["types"],
            "count": len(one["polymers"]),
            "examples": [drawn(polymer, short_name(polymer)) for polymer in sorted(one["polymers"], key=_simple)[:3]],
        }
        for (what, delay, sign), one in sorted(found.items(), key=str)
    ]


def _simple(polymer):
    name = short_name(polymer)
    return len(polymer.kinds), "on" in name.replace("1st of", ""), name.count("-"), len(name), name


def build():
    types = sort_into_types(all_polymers())
    pairs = [[*first, *second, count, growth] for (first, second), (count, growth) in linked_pairs(types).items()]
    build_page(PAGE, SCRIPTS, holes=single_holes(types), pairs=pairs)


if __name__ == "__main__":
    build()

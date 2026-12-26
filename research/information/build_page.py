"""Write the page: `python -m research.information.build_page`. It makes page/index.html and page/data.js.

Which polymers it shows is read from tables/polymers.csv, so write that first.
"""

import csv
from pathlib import Path

import numpy as np

from research.given import all_polymers, short_name
from research.information.measures import flip_long_ago, readouts
from research.information.memory import memories
from research.information.past import most_important
from research.information.write_table import TABLE
from research.look.page import build_page, drawn

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["charts.js", "explorer.js", "examples.js", "start.js"]
OF_THREE = 14  # polymers of three monomers for every kind of memory
ALWAYS = (
    "mixer(switch(A, B), switch(B, A))",
    "mixer(switch(A, ↩mixer), switch(↩mixer, A))",
    "mixer(A, switch(↩mixer, mixer(-B, on)))",
    "keeper(switch(A, relay(↩keeper)))",
    "switch(keeper(switch(A, ↩1st switch)), the same 2nd switch)",
)


def chosen():
    """All distinct polymers of up to two monomers, and some of three for every kind of memory."""
    with TABLE.open(encoding="utf-8") as file:
        kind_of = {row["polymer"]: row["memory"] for row in csv.DictReader(file)}
    some = [(polymer, name) for polymer in all_polymers() if (name := short_name(polymer)) in kind_of]
    small = [polymer for polymer, _ in some if len(polymer.kinds) < 3]
    large = sorted((one for one in some if len(one[0].kinds) == 3), key=lambda one: _plain(one[1]))
    picked = [name for _, name in large if name in ALWAYS]
    for kind in dict.fromkeys(kind_of.values()):
        fitting = [name for _, name in large if kind_of[name] == kind and name not in picked]
        picked += [fitting[place] for place in np.linspace(0, len(fitting) // 8, OF_THREE).astype(int)][: len(fitting)]
    return small + [polymer for polymer, name in large if name in picked]


def _plain(name):
    """Short names first, and those without a steady push or a minus."""
    return "on" in name.replace("1st of", ""), name.count("-"), len(name), name


def described(polymers):
    found, flips = readouts(polymers), flip_long_ago(polymers)
    kinds, situations = memories(polymers)
    matters = most_important(flips)
    result = []
    for row, polymer in enumerate(polymers):
        a, b = found.alone[row]
        result.append(
            {
                **drawn(polymer, short_name(polymer)),
                "memory": kinds[row],
                "limit": int(situations.effect[row]),
                "situations": int(situations.number[row].max()),
                "matters": matters[row] or "",
                "bits": _short([bits for bits in situations.bits[row] if bits >= 0]),
                "flips": {"A": _short(flips[row, 0], 2), "B": _short(flips[row, 1], 2)},
                "read": {"A": _short(found.read[row, 0]), "B": _short(found.read[row, 1])},
                "A": _short([a])[0],
                "B": _short([b])[0],
                "both": _short([found.entropy[row] - a - b])[0],
            }
        )
    return result


def _short(values, digits=3):
    return [float(np.round(value, digits)) + 0.0 for value in values]


if __name__ == "__main__":
    build_page(PAGE, SCRIPTS, polymers=described(chosen()))

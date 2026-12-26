"""Write the page: `python -m research.hiding.build_page`. It makes page/index.html and page/data.js.

Its numbers are read from the tables, so write those first.
"""

from pathlib import Path

import numpy as np

from research.given import STRONG, all_polymers, short_name, weights
from research.hiding import summary
from research.hiding.page_text import ON_OFF, OTHERS, STRAIGHT
from research.hiding.parts import on_off
from research.look.page import build_page, drawn

PAGE = Path(__file__).parent / "page"
ENOUGH = 20  # with fewer parts that still work, a share says nothing
SCRIPTS = [
    *("random.js", "matrix.js", "clutter.js", "match.js", "repetition.js", "disguise.js", "sharing.js"),
    *("ways.js", "about.js", "picture.js", "hide.js", "lines.js", "charts.js", "start.js"),
]


def described(polymer, does, on_off, shares):
    """What the page needs to draw, hide and run a polymer."""
    wires, _ = weights(polymer)
    matrix = np.where(wires == -STRONG, -1, wires).astype(int).tolist()
    return drawn(polymer, short_name(polymer)) | {"does": does, "onOff": on_off, "shares": shares, "matrix": matrix}


def parts():
    known = {short_name(polymer): polymer for polymer in all_polymers()}
    offered = [
        *((name, does, False, False) for name, does in STRAIGHT.items()),
        *((name, does, True, True) for name, does in ON_OFF.items()),
        *((name, "", True, True) for name in OTHERS),
    ]
    return [described(known[name], *rest) for name, *rest in offered]


def results():
    """The points of the lines in the charts."""
    clutter, copies, sharing = summary.clutter(), summary.repetition(), summary.sharing()
    sizes = sorted({neurons for _, neurons in clutter})
    layers = sorted({many for _, many in copies if many >= 4})
    return {
        "clutter": {
            "found": [(size, _short(summary.found_in_clutter(size))) for size in sizes],
            **{kind: [(size, _short(clutter[kind, size]["works"])) for size in sizes] for kind in summary.KINDS},
        },
        "copies": {
            "found": [
                (many, _short(np.mean([copies[kind, many]["found"] for kind in summary.KINDS]))) for many in layers
            ],
            "on/off": [(many, _short(copies["on/off", many]["works"])) for many in layers],
            "single": _short(summary.found_in_clutter(30)),
        },
        "sharing": [
            {
                "neurons": size,
                "points": [
                    (teams, _short(one["found if it works"]))
                    for (neurons, teams), one in sharing.items()
                    if neurons == size and one["working"] >= ENOUGH
                ],
            }
            for size in sorted({neurons for neurons, _ in sharing})
        ],
    }


def gaps():
    working, missed = summary.missed_in_clutter(100)
    if missed:
        raise ValueError("The page says that the search never missed a part in clutter.")
    clutter, turned = summary.clutter(), summary.disguise()
    sizes = {neurons for _, neurons in clutter if neurons >= 100}
    times = [clutter["on/off", size]["works"] / clutter["holds amounts", size]["works"] for size in sizes]
    few, many = summary.missed_in_layers(2, 2), summary.missed_in_layers(8, 64)
    return {
        "WORKING": f"{working:,}",
        "CHOICE": f"{min(times):.0f} to {max(times):.0f}",
        "NOUNITS": _percent(summary.without_units()),
        "TWOLAYERS": _percent(few[1] / few[0]),
        "MANYLAYERS": _percent(many[1] / many[0]),
        "UNRELATED": _percent(summary.explained_by_one_layer()[1]),
        "ROUNDED": _percent(turned["by rounding"] / turned["parts"]),
        "VIEW": _percent(turned["views"]["the same wires"] / turned["parts"]),
        "SIMPLER": _percent(turned["views"]["simpler wires"] / turned["parts"]),
        "MISSEDSMALL": _percent(1 - summary.sharing()[300, 4]["found if it works"]),
        "MISSEDLARGE": _percent(1 - summary.sharing()[3000, 8]["found if it works"]),
        "STRAIGHT": f"{turned['parts']:,}",
        "MEANINGS": f"{turned['meanings']:,}",
        "ONOFF": f"{len(on_off()):,}",
    }


def _short(value):
    return float(f"{value:.3g}")


def _percent(share):
    return f"{100 * share:.0f}%"


def main():
    build_page(PAGE, SCRIPTS, parts=parts(), results=results())
    path = PAGE / "index.html"
    page = path.read_text(encoding="utf-8")
    for name, value in gaps().items():
        if "{{" + name + "}}" not in page:
            raise ValueError(f"The template has no gap for {name}.")
        page = page.replace("{{" + name + "}}", value)
    if "{{" in page:
        raise ValueError("A gap is still empty: " + page[page.index("{{") :][:40])
    path.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()

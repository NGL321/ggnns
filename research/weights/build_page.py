"""Write the page: `python -m research.weights.build_page`. It makes page/index.html and page/data.js.

Its numbers are read from the tables, so write those first. The maps are computed here, which takes a minute.
"""

from itertools import groupby
from pathlib import Path

import numpy as np

from research.given import all_polymers, named
from research.look.page import build_page, drawn
from research.weights import summary
from research.weights.dials import count_dials, count_levels, dial_wires
from research.weights.maps import REACH, maps
from research.weights.page_text import DIALS, MAPS
from research.weights.weighted import NEURONS, weighted

PAGE = Path(__file__).parent / "page"
SCRIPTS = ["weighted.js", "canvas.js", "dial.js", "loss.js", "map.js", "exact.js", "start.js"]
SIZE = 180  # squares along each side of a map
SETTINGS = ["nothing", "A", "B", "A and B"]
WIDE = summary.WIDE


def wire_number(polymer, listener, source):
    """Which of the polymer's wires leads from one neuron to the other. A turner has two neurons, any other monomer one."""
    firsts = np.cumsum([0] + [2 if kind == "turner" else 1 for kind in polymer.kinds]).tolist()

    def neuron(sender):
        return NEURONS + ["A", "B", "on"].index(sender) if isinstance(sender, str) else firsts[sender[0]] + sender[1]

    return next(
        number
        for number, (sender, hears, does) in enumerate(polymer.wires)
        if does != "control" and (firsts[hears], neuron(sender)) == (listener, source)
    )


def dials_for_the_page(polymers, bench):
    result = []
    for name, setting, note in DIALS:
        polymer = named(name, polymers)
        ((listener, source),) = dial_wires(bench, polymers.index(polymer))
        wire = wire_number(polymer, listener, source)
        result.append(
            drawn(polymer, name) | {"dial": wire, "start": polymer.wires[wire][2], "setting": setting, "note": note}
        )
    return result


def maps_for_the_page(polymers, bench):
    result = []
    for name, setting, start, note in MAPS:
        polymer = named(name, polymers)
        place = polymers.index(polymer)
        squares = maps(bench, [place], SIZE)[0, SETTINGS.index(setting)]
        rows = [[[int(end), len(list(same))] for end, same in groupby(row)] for row in squares.tolist()]
        wires = [wire_number(polymer, *pair) for pair in dial_wires(bench, place)]
        result.append(
            drawn(polymer, name)
            | {"dials": wires, "setting": setting, "start": start, "reach": REACH, "note": note, "rows": rows}
        )
    return result


def _percent(share):
    return f"{100 * share:.0f}%"


def _tinted(share):
    """A cell of a table. The more is lost, the pinker."""
    return f'<td style="--lost:{100 * (1 - share):.0f}%">{_percent(share)}</td>'


def family_table(found):
    shown = ["1%", "5%", "20%", WIDE]
    lines = [
        f"<tr><th>{name}<small>{count:,}</small></th>" + "".join(_tinted(shares[one]) for one in shown) + "</tr>"
        for name, (count, shares) in summary.families(found).items()
    ]
    every = "".join(_tinted(found.same[one].mean()) for one in shown)
    return "".join(lines) + f"<tr><th>All<small>{len(found.names):,}</small></th>{every}</tr>"


def memory_table(found):
    return "".join(
        f"<tr><th>In {name}<small>{count:,}</small></th>"
        + "".join(_tinted(shares[one]) for one in ("1%", "20%", "5%, keepers and turners too"))
        + "</tr>"
        for name, (count, shares) in summary.memories(found).items()
    )


def border_table(borders):
    return "".join(
        f"<tr><th>{name}</th><td>{_percent(borders[count][0])}</td><td>{_percent(borders[count][1])}</td></tr>"
        for count, name in (("1", "One dial"), ("2", "Two dials"), ("3", "Three dials"))
    )


def filled(bench, found, dial, earlier, borders):
    """What goes into the gaps of the template."""
    walls, families = summary.where_walls_are(dial), summary.families(found)
    gated, straight = dial.has_a_switch, ~dial.has_a_switch
    numbers = count_dials(bench) + count_levels(bench)

    def share(values, these):
        return _percent(values[these].mean())

    learned = {
        f"{kind.upper()}{place}": share(dial.finds_back[kind] == 1, gated & dial.matters[kind])
        if place == "ALL"
        else share(dial.from_nearby[kind], gated & dial.matters[kind])
        for kind in ("strict", "graded")
        for place in ("ALL", "NEAR")
    }
    return {
        "NUMBERCOUNTS": "".join(
            f"<tr><th>{count}</th><td>{int((numbers == count).sum()):,}</td></tr>" for count in range(4)
        ),
        "NUMBERS": f"{numbers.mean():.1f}",
        "WIRES": f"{bench.wires.sum() / len(bench):.1f}",
        "FAMILIES": family_table(found),
        "MEMORIES": memory_table(found),
        "BORDERS": border_table(borders),
        "SPECIAL": f"{borders['any'][0] / borders['any'][1]:.0f}",
        "ALL": f"{len(found.names):,}",
        "STAY5": _percent(found.same["5%"].mean()),
        "HOLDERSOPEN": _percent(families["Holders"][1]["5%, keepers and turners too"]),
        "CHOOSERSHALF": _percent(families["Choosers"][1]["5%"]),
        "CHOOSERSZERO": _percent(families["Choosers"][1]["5%, any control above 0 closes"]),
        "ONEDIAL": f"{len(dial.names):,}",
        "NOWALL": _percent(walls["none"] / len(dial.names)),
        "WALLS": f"{len(dial.names) - walls['none']:,}",
        "WALLSAT1": f"{walls['at 1']:,}",
        "WALLSATHALF": f"{walls['at 1/2']:,}",
        "CHAOS": f"{int((found.chaos > 0).sum())}",
        "STRAIGHTALL": share(dial.finds_back["strict"] == 1, straight & dial.matters["strict"]),
        "STRAIGHTNEAR": share(dial.from_nearby["strict"], straight & dial.matters["strict"]),
        "BLIND": share(dial.sees_nothing["strict"] > 0, gated & dial.matters["strict"]),
        "BLINDGRADED": share(dial.sees_nothing["graded"] > 0, gated & dial.matters["graded"]),
        "ROUNDS5": _percent(earlier["small readouts round to the same"]["5%"]),
        "SHUFFLE20": _percent(earlier["the shuffle of five rounds to the same"]["20%"]),
        "SHUFFLEWIDE": _percent(earlier["the shuffle of five rounds to the same"][WIDE]),
        "REMEMBERS": _percent(earlier["remembers for good, with a switch"]["exact"]),
        "REMEMBERSWIDE": _percent(earlier["remembers for good, with a switch"][WIDE]),
        "DETECTORS": _percent(earlier["change detectors leave more than 1%"]["5%"]),
        "EIGENLOW": _percent(min(earlier["eigenvalues tell what a tap leaves"].values())),
        "EIGENHIGH": f"{100 * max(earlier['eigenvalues tell what a tap leaves'].values()):.1f}%",
        **learned,
    }


def main():
    polymers = all_polymers()
    bench = weighted(polymers)
    build_page(PAGE, SCRIPTS, dials=dials_for_the_page(polymers, bench), maps=maps_for_the_page(polymers, bench))
    path = PAGE / "index.html"
    page = path.read_text(encoding="utf-8")
    for name, value in filled(bench, summary.table(), summary.one_dial(), summary.earlier(), summary.borders()).items():
        if "{{" + name + "}}" not in page:
            raise ValueError(f"The template has no gap for {name}.")
        page = page.replace("{{" + name + "}}", value)
    if "{{" in page:
        raise ValueError("A gap is still empty: " + page[page.index("{{") :][:40])
    path.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()

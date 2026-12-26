"""The numbers of the README, from the tables: `python -m research.hiding.check`."""

import numpy as np

from research.hiding import summary

SIZES, LAYERS, TEAMS = (30, 100, 300, 1000, 3000), (4, 8, 16, 32, 64), (0.5, 1, 2, 3, 4, 6, 8)
NAMES = {
    "on/off": "On/off parts still work up to",
    "passes amounts on": "Parts that pass amounts on, up to",
    "holds amounts": "Parts that hold amounts, up to",
}


def clutter_table():
    levels = summary.clutter()
    found = ["The part is found up to", *(summary.found_in_clutter(size) for size in SIZES)]
    return [
        _line(*found),
        *(_line(name, *(levels[kind, size]["works"] for size in SIZES)) for kind, name in NAMES.items()),
    ]


def copies_table():
    levels, single = summary.repetition(), summary.clutter()
    means = [np.mean([levels[kind, many]["found"] for kind in summary.KINDS]) for many in LAYERS]
    found = _line("The loop is found up to", summary.found_in_clutter(30), *means)
    works = [
        _line(name, single[kind, 30]["works"], *(levels[kind, many]["works"] for many in LAYERS))
        for kind, name in NAMES.items()
    ]
    return [found, *works]


def sharing_table():
    shares = summary.sharing()
    return [
        _line(
            f"{neurons:,} neurons",
            *(shares[neurons, teams]["found if it works"] for teams in TEAMS),
            enough=[shares[neurons, teams]["working"] for teams in TEAMS],
        )
        for neurons in (300, 1000, 3000)
    ]


def numbers():
    """Every other number that the README quotes, with what it stands for."""
    working, missed = summary.missed_in_clutter(100)
    few, four, many = (summary.missed_in_layers(*layers) for layers in ((2, 2), (4, 4), (8, 64)))
    turned, shares = summary.disguise(), summary.sharing()
    return {
        "cluttered networks that work": f"{working:,}",
        "and those in which the part is missed": str(missed),
        "found without undoing the units, at most": _percent(summary.without_units()),
        "missed with two layers": _percent(few[1] / few[0]),
        "missed with four": _percent(four[1] / four[0]),
        "missed from eight on": _percent(many[1] / many[0]),
        "explained by one of unrelated layers, at most": _percent(summary.explained_by_one_layer()[1]),
        "false proofs": _percent(summary.false_proofs()),
        "found by rounding": _percent(turned["by rounding"] / turned["parts"]),
        "found by the simplest view": _percent(turned["views"]["the same wires"] / turned["parts"]),
        "simpler than what was hidden": _percent(turned["views"]["simpler wires"] / turned["parts"]),
        "different things that straight parts do": f"{turned['meanings']:,}",
        "missed among 300 neurons in 4 teams": _percent(1 - shares[300, 4]["found if it works"]),
        "missed among 3,000 neurons in 8 teams": _percent(1 - shares[3000, 8]["found if it works"]),
    }


def _line(name, *shares, enough=None):
    """A line of a table. A share of too few parts is left out."""
    cells = [
        "too few work" if share is None or (enough and enough[place] < 20) else _percent(share)
        for place, share in enumerate(shares)
    ]
    return f"| {name} | {' | '.join(cells)} |"


def _percent(share):
    return f"{round(100 * share, 1 if share < 0.04 else 0):g}%"


def main():
    for table in (clutter_table(), copies_table(), sharing_table()):
        print("\n".join(table), end="\n\n")
    for name, number in numbers().items():
        print(f"{name}: {number}")


if __name__ == "__main__":
    main()

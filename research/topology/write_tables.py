"""Write tables/types.csv, one row for each type: `python -m research.topology.write_tables`."""

import csv
from pathlib import Path

from research.given import all_polymers, short_name
from research.topology.check import has_switch, sort_into_types
from research.topology.growth import growth
from research.topology.holes import count_holes, linked_loops, loops_around

TABLE = Path(__file__).parent / "tables" / "types.csv"
COLUMNS = [
    "example",
    "polymers",
    "switch",
    "holes",
    "loops",
    "pairs of routes",
    "loops as steps and sign",
    "largest growth per step",
]


def rows():
    types = sort_into_types(all_polymers())
    result = []
    for form, polymers in types.items():
        groups = linked_loops(form)
        loops = sum(number for *_, number in groups)
        around = " | ".join(
            " & ".join(_say(*loop) for loop in loops_around(group, wires)) for group, wires, _ in groups
        )
        result.append(
            {
                "example": min(map(short_name, polymers), key=lambda name: (name.count("("), len(name))),
                "polymers": len(polymers),
                "switch": "yes" if has_switch(form) else "no",
                "holes": count_holes(form),
                "loops": loops,
                "pairs of routes": count_holes(form) - loops,
                "loops as steps and sign": around,
                "largest growth per step": "" if has_switch(form) else _most(groups),
            }
        )
    return sorted(result, key=lambda row: (row["switch"], row["holes"], row["loops"], -row["polymers"], row["example"]))


def _say(delay, sign):
    return f"{delay}{'+' if sign > 0 else '-'}"


def _most(groups):
    return round(float(max((growth(group, wires) for group, wires, _ in groups), default=0)), 3)


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, COLUMNS)
        writer.writeheader()
        writer.writerows(rows())

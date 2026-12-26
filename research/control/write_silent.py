"""Which wirings predict a signal away all by themselves: `python -m research.control.write_silent`.

Writes tables/silent.csv with a line for each that ever goes silent. This takes about three minutes.
"""

from pathlib import Path

from research.control.csv_table import write
from research.control.silent import share_silent
from research.control.wirings import wirings
from research.control.worlds import NONE, PUSHES
from research.given import short_name

TABLE = Path(__file__).parent / "tables" / "silent.csv"


def rows(polymers, say=print):
    result = []
    for push in PUSHES:
        if push == NONE:
            continue
        shares, counts = share_silent(polymers, push)
        result += [
            {"polymer": short_name(polymer), "A is": push, "share of random weights": f"{share:.3g}", "draws": count}
            for polymer, share, count in zip(polymers, shares, counts)
            if share > 0
        ]
        say(f"{push}: done")
    return result


if __name__ == "__main__":
    write(TABLE, rows(wirings(), lambda text: print(text, flush=True)))

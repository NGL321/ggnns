"""Write tables/weights.csv and tables/pieces.csv: `python -m research.wavelets.write_tables` (a few minutes)."""

import csv
from pathlib import Path

from research.wavelets.compress import compare
from research.wavelets.pieces import table
from research.wavelets.trained import everything

TABLES = Path(__file__).parent / "tables"


def write(name, rows):
    TABLES.mkdir(exist_ok=True)
    with (TABLES / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    write("pieces.csv", [{"signal": name, **counts} for name, counts in table().items()])
    rows = []
    for name, matrix in everything().items():
        shares = {key: round(value, 4) for key, value in compare(matrix).items()}
        rows.append({"weights": name, "hear": matrix.shape[0], "send": matrix.shape[1], **shares})
        print(name, shares, flush=True)
    write("weights.csv", rows)

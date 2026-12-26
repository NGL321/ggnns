"""Tables as text files, one line for each row."""

import csv
from pathlib import Path

TABLES = Path(__file__).parent / "tables"


def write(name, rows):
    """rows are dictionaries with the same keys"""
    TABLES.mkdir(exist_ok=True)
    with (TABLES / f"{name}.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def read(name):
    with (TABLES / f"{name}.csv").open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))

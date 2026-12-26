"""Write tables/films.csv, with every film that keeps switching: `python -m research.switching.write_table`."""

import csv
from pathlib import Path

from research.given import all_polymers, short_name, with_a_switch
from research.switching.growth import verdict
from research.switching.statistics import promised, watch

TABLE = Path(__file__).parent / "tables" / "films.csv"


def rows(polymers):
    films, _, _ = watch(polymers)
    return [
        {
            "polymer": short_name(polymers[film.polymer]),
            "held": film.held,
            "frames": len(film.shut),
            "repeats from step": film.begins,
            "switches held shut": " ".join(map(str, film.shut)),
            "largest eigenvalue of each frame": " ".join(f"{one:.3g}" for one in film.frames),
            "best frame": promised(film),
            "whole film": verdict(film.growth),
            "growth per step": round(film.growth, 4),
            "nudges are gone after": film.gone or "",
        }
        for film in films
    ]


if __name__ == "__main__":
    TABLE.parent.mkdir(exist_ok=True)
    written = rows(with_a_switch(all_polymers()))
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)

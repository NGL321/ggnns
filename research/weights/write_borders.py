"""How often is a polymer within 2% of a change in behavior, with weights of 1 and -1 and with any others?
`python -m research.weights.write_borders` writes tables/borders.csv. This takes about four minutes on two cores.
"""

import csv
from pathlib import Path

import numpy as np

from research.given import all_polymers
from research.weights.dials import count_dials
from research.weights.walls import near_a_wall
from research.weights.weighted import drawn, weighted

TABLE = Path(__file__).parent / "tables" / "borders.csv"
DRAWS = 3


def rows(polymers):
    exact, random = weighted(polymers), np.random.default_rng(0)
    dials = count_dials(exact)
    at_one = near_a_wall(exact, random)
    anywhere = np.mean([near_a_wall(drawn(exact, 3, random), random) for _ in range(DRAWS)], axis=0)
    groups = {str(count): dials == count for count in range(4)} | {"any": dials >= 0}
    return [
        {
            "dials": name,
            "polymers": int(these.sum()),
            "at 1 and -1": f"{at_one[these].mean():.4f}",
            "anywhere from 1/3 to 3": f"{anywhere[these].mean():.4f}",
        }
        for name, these in groups.items()
    ]


if __name__ == "__main__":
    written = rows(all_polymers())
    with TABLE.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, written[0].keys())
        writer.writeheader()
        writer.writerows(written)

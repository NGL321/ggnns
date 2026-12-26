"""Check what the README says: `python -m research.switching.check` (under a minute)."""

from collections import Counter

import numpy as np

from research.given import all_polymers, with_a_switch
from research.switching.film import STEPS, films
from research.switching.growth import GROWS, verdict
from research.switching.orders import all_frames, ceiling
from research.switching.statistics import promised, watch


def films_and_frames(polymers, as_weight=False):
    found, still, irregular = watch(polymers, as_weight)
    return {
        "runs": 4 * len(polymers),
        "end on one frame": sum(still.values()),
        "keep switching": len(found),
        "no pattern": irregular,
        "best frame, whole film": Counter((promised(film), verdict(film.growth)) for film in found),
        "gone after": Counter(film.gone for film in found if film.gone),
    }


def ceilings(polymers):
    """Counter of (largest eigenvalue of a frame, of any product, whether those were all products), without growing frames."""
    known, result = {}, Counter()
    for polymer in polymers:
        frames = all_frames(polymer)
        key = tuple(one.tobytes() for one in frames)
        if key not in known:
            single = verdict(max(np.abs(np.linalg.eigvals(one.astype(float))).max() for one in frames))
            known[key] = None if single == GROWS else ceiling(frames)
        if known[key]:
            single, any_order, all_of_them = known[key]
            result[verdict(single), verdict(any_order if any_order > 0.5 else 0), all_of_them] += 1
    return result


def depends_on_what_came_first(polymers, wait=20):
    """How many polymers end with another film if B comes after A than if A comes after B."""
    endings = []
    for first in (1, 2):
        settings = np.full(STEPS, 3)
        settings[:wait] = first
        found = films(polymers, settings)
        endings.append([_from_anywhere(shut[:period].tolist()) for shut, period in zip(found.shut, found.period)])
    return sum(bool(one and other and one != other) for one, other in zip(*endings))


def _from_anywhere(shut):
    """The same for two films that only start at different frames."""
    return min((tuple(shut[at:] + shut[:at]) for at in range(len(shut))), default=None)


if __name__ == "__main__":
    everyone = with_a_switch(all_polymers())
    print("on or off:", films_and_frames(everyone))
    print("a control of -20:", films_and_frames(everyone, as_weight=True))
    print("best frame, best order, all products known:", ceilings(everyone))
    print("depends on what came first:", depends_on_what_came_first(everyone))

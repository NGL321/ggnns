"""What can be said about a polymer without saying what it does: properties that one could hope to keep when building.

Each is tested with random signals. A property that fails a test is lost for sure. One that passes all of them could still
be wrong for a signal that wasn't tried.
"""

import numpy as np

from research.categories.meaning import FAST, UNIT, any_numbers
from research.compiled import compiled, pointer
from research.packed import packed

RUNS, STEPS = 144, 44
LONG = 1200
HELD = 1500
CHUNK = 1000
SMALL = 25 * UNIT  # a few monomers can turn 2.5 into this without any memory
TOO_LARGE = 1e14  # beyond this, it has left all bounds
FORGOTTEN = 24  # steps that differ. The other 20 are the same
TIMES = 3
PROPERTIES = {
    "adds up": "For the sum of two signals, it says the sum of what it says for each.",
    "scales": "If everything that comes in is three times as large, so is the answer.",
    "doesn't know the time": "If everything comes a few steps later, so does the answer, and nothing else changes.",
    "never turns around": "If more comes in, it never says less.",
    "stays above 0": "As long as nothing below 0 comes in, nothing below 0 comes out.",
    "forgets": "After a while, it doesn't matter any more what came before.",
    "settles": "If nothing changes any more, it comes to rest.",
    "stays within bounds": "As long as what comes in stays within bounds, so does the answer.",
}


def properties(polymers, seed=0):
    """{property: [True where it holds]}"""
    parts = [_some(polymers[start : start + CHUNK], seed) for start in range(0, len(polymers), CHUNK)]
    return {name: np.concatenate([part[name] for part in parts]) for name in PROPERTIES}


def _some(polymers, seed):
    random = np.random.default_rng(seed)
    one, other = any_numbers(random, RUNS, STEPS), any_numbers(random, RUNS, STEPS)
    more = np.maximum(0, any_numbers(random, RUNS, STEPS)) * (random.random((RUNS, STEPS, 2)) < 0.3)
    later = np.concatenate([np.zeros((RUNS, TIMES, 2), np.int32), one[:, :-TIMES]], axis=1)
    known = _calmed(one)
    past = np.concatenate([_another_past(other[:, :FORGOTTEN]), known[:, FORGOTTEN:]], axis=1)
    sooner = np.concatenate([known[:, 1:], known[:, -1:]], axis=1)
    batches = [one, other, one + other, TIMES * one, later, one + more, np.abs(one), known, past, sooner]
    said = _say(polymers, np.concatenate(batches)).reshape(len(polymers), len(batches), RUNS, STEPS)
    plain, also, both, larger, delayed, raised, above, calm, changed, earlier = said.transpose(1, 0, 2, 3)

    def always(true):
        return true.reshape(len(polymers), -1).all(axis=1)

    end = slice(STEPS - 6, STEPS)
    return {
        "adds up": always(plain + also == both),
        "scales": always(larger == TIMES * plain),
        "doesn't know the time": always(delayed[:, :, TIMES:] == plain[:, :, :-TIMES])
        & always(delayed[:, :, :TIMES] == 0),
        "never turns around": always(raised >= plain),
        "stays above 0": always(above >= 0),
        "forgets": always(changed[:, :, end] == calm[:, :, end])
        & always(earlier[:, :, STEPS - 7 : STEPS - 1] == calm[:, :, end]),
        "settles": always(_rests(_say(polymers, _held(random)))),
        "stays within bounds": always(_calm(_say(polymers, _rounds(random)))),
    }


def _calmed(signals):
    """In three of four runs, the same comes in all the time after the first steps. Every pair of values gets its turn. In some
    of the others, nothing comes in until close to the end."""
    result = signals.copy()
    result[RUNS * 7 // 8 :, FORGOTTEN : STEPS - 5] = 0
    values = 0, UNIT, -UNIT, 2500
    pairs = [(a, b) for a in values for b in values]
    for run in range(RUNS * 3 // 4):
        result[run, FORGOTTEN:] = pairs[run % len(pairs)]
    return result


def _another_past(signals):
    """Something random, or nothing at all, or only numbers below 0."""
    result = signals.copy()
    result[1::3] = 0
    result[2::3] = -np.abs(result[2::3])
    return result


def _held(random):
    """Something random for a while, then the same for a long time."""
    signals = np.zeros((RUNS // 4, HELD, 2), np.int32)
    signals[:, :STEPS] = np.clip(any_numbers(random, RUNS // 4, STEPS), -3 * UNIT, 3 * UNIT)
    signals[:, STEPS:] = random.choice([0, 0, UNIT, UNIT, -UNIT, 370, 2500], (RUNS // 4, 1, 2))
    return signals


def _rounds(random):
    """Rounds of 1 to 12 steps that repeat, with values from -1 to 2.5. Some of them push a loop just at the right moment."""
    signals = np.zeros((4 * 12, LONG, 2), np.int32)
    for run in range(len(signals)):
        for signal in range(2):
            length = run % 12 + 1
            values = random.choice([-UNIT, 0, UNIT, 2500] if run % 2 else [0, UNIT], length)
            signals[run, :, signal] = np.resize(values, LONG)
    return signals


def _rests(said):
    return (np.ptp(said[:, :, -48:], axis=2) == 0) & (np.abs(said).max(axis=2) < TOO_LARGE)


def _calm(said):
    """True where it doesn't get larger from the first half of a long run to the second."""
    first, second = np.abs(said[:, :, LONG // 6 : LONG // 2]).max(axis=2), np.abs(said[:, :, LONG // 2 :]).max(axis=2)
    return (second <= np.maximum(1.2 * first, SMALL)) & (np.abs(said).max(axis=2) < TOO_LARGE)


def _say(polymers, signals):
    """[polymer, run, step]: the readout, in thousandths."""
    runs, steps, _ = signals.shape
    said = np.zeros((len(polymers), runs, steps))
    signals = np.ascontiguousarray(signals, np.int32)
    compiled(FAST).say_all(*packed(polymers), runs, steps, pointer(signals), UNIT, pointer(said))
    return said

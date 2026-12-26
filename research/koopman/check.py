"""Check what the README says: `python -m research.koopman.check` (a few minutes).

Most numbers are counts from tables/polymers.csv. The rest is worked out here.
"""

import numpy as np

from research.given import STRONG, all_polymers, named, short_name, weights, with_a_switch
from research.koopman import summary
from research.koopman.realize import realize
from research.koopman.whole_numbers import Runner

COUNTS = "switch(on, keeper(mixer(A, -B)))"  # open as long as A hasn't come more often than B
SWINGS = "switch(mixer(on, -2nd of turner(↩mixer)), A)"  # its gate follows a swing of almost 44 steps for nine turns
WORDS, STEPS = 60, 48  # numbers stay exact for so many steps


def agrees(polymer, linear, chance, steps=400):
    """Whether the matrices say the same as the polymer at every step of a random word."""
    run = Runner(polymer)
    state, values = run.start, linear.start
    for _ in range(steps):
        setting = chance.randrange(4)
        state = run.step(state, setting)
        values = [
            sum(weight * value for weight, value in zip(row, values) if weight) for row in linear.matrices[setting]
        ]
        if sum(weight * value for weight, value in zip(linear.readout, values)) != state[0]:
            return False
    return True


def new_words(random):
    """Words of a kind that the search didn't use: each has only one, two or three of the four settings in it."""
    words = np.zeros((WORDS, STEPS), int)
    for word in words:
        some = random.choice(4, random.integers(1, 4), replace=False)
        word[:] = np.repeat(random.choice(some, STEPS), random.integers(1, random.choice([2, 4, 12]), STEPS))[:STEPS]
    return words


def right_about(polymer, linear, words):
    """Whether the matrices say the same as the polymer in all these words at once."""
    matrix, switches = weights(polymer)
    controls = switches[:, None] & (matrix == -STRONG)
    wires = np.where(controls, 0, matrix).astype(float)
    state = np.zeros((len(words), len(switches)))
    values = np.tile(np.array(linear.start, float), (len(words), 1))
    slices, readout = np.array(linear.matrices, float), np.array(linear.readout, float)
    for step in range(words.shape[1]):
        setting = words[:, step]
        heard = np.column_stack([state, setting & 1, setting >> 1, np.ones(len(words))])
        total = heard @ wires.T
        shut = switches & ((total < 0) | ((heard > 0) @ controls.T.astype(float) > 0))
        state = np.where(shut, 0, total)
        values = np.einsum("wij,wj->wi", slices[setting], values)
        if np.abs(values @ readout - state[:, 0]).max() > 1e-6 * max(1, np.abs(state[:, 0]).max()):
            return False
    return True


def put_to_the_test(rows, polymers):
    """For every polymer with matrices written out: names of those that are wrong about a new kind of word."""
    words, wrong, count = new_words(np.random.default_rng(3)), [], 0
    for row in rows:
        if any(row.kinds):
            linear = next(
                one
                for longest in (3, 4, 5)
                if len((one := realize(polymers[row.polymer], longest)).measurements) == row.size
            )
            count += 1
            if not right_about(polymers[row.polymer], linear, words):
                wrong.append((row.polymer, row.size))
    return count, wrong


def first_slip(polymer, period=44, steps=2000):
    """The gate seems to open in a pattern of 44 steps. The step at which that's wrong for the first time."""
    run, state, record = Runner(polymer), None, []
    place = polymer.kinds.index("switch")
    for _ in range(steps):
        state = run.step(state or run.start, 0)
        record.append(state[place] > 0)
    return next(step for step in range(period, steps) if record[step] != record[step - period])


def staircase(polymer, steps):
    """What a counting gate says after A some times, then B some times, then nothing twice. Every past needs its own row."""
    run = Runner(polymer)
    counts = range(steps + 1)
    return [[run.readout(run.start, (1,) * up + (2,) * down + (0, 0)) for down in counts] for up in counts]


def report(rows):
    sizes, rule = summary.sizes(rows), summary.rule(rows)
    linear = sum(sizes.values())
    print(f"say something: {len(rows)}, become linear: {linear} ({100 * linear / len(rows):.1f}%)")
    print("numbers needed:", dict(sorted(sizes.items())))
    print("(all gates have a limited memory, becomes linear):", dict(rule))
    print("exceptions:", [(row.polymer, row.size, row.limited) for row in summary.exceptions(rows)])
    print("enough with 0 to 3 steps each way:", [f"{100 * summary.enough(rows, longest):.1f}%" for longest in range(4)])
    print("eigenvalues:", summary.eigenvalue_kinds(rows))


if __name__ == "__main__":
    everything = summary.read()
    report(everything)
    by_name = {short_name(polymer): polymer for polymer in with_a_switch(all_polymers())}
    print("wrong about a new kind of word:", put_to_the_test(everything, by_name))
    print("the swing slips at step", first_slip(by_name[SWINGS]))
    table = staircase(named(COUNTS, by_name.values()), 5)
    print("a gate that counts:", *table, sep="\n")

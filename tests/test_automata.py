"""Automata: machines against plain runs, groups against words, and the text against the table."""

import random
from pathlib import Path

import pytest

from research.automata import summary
from research.automata.check import SHUFFLES_EIGHT, SHUFFLES_FIVE, forgets_all_but_the_time
from research.automata.groups import circles, forgets_after, primes_of, rounds_of
from research.automata.growth import per_step, power, values_met
from research.automata.machine import Machine, machines, pattern, smallest
from research.automata.shuffle import all_orders, rounds, simplest
from research.automata.slow import slow
from research.automata.write_table import TABLE
from research.given import STRONG, all_polymers, short_name, weights

SMALL = all_polymers(2)
FOUND = machines(SMALL)
BY_NAME = {short_name(polymer): polymer for polymer in all_polymers()}
README = (Path(__file__).parents[1] / "research" / "automata" / "README.md").read_text(encoding="utf-8")


def machine_of(name):
    return machines([BY_NAME[name]]).machines[0]


def plain_run(polymer, word):
    """The readout after every step, in plain Python with whole numbers of any size."""
    matrix, switches = weights(polymer)
    values, said = [0] * len(switches), []
    for setting in word:
        heard = [*values, setting & 1, setting >> 1, 1]
        after = []
        for row, is_switch in zip(matrix.tolist(), switches):
            controls = [value for weight, value in zip(row, heard) if is_switch and weight == -STRONG]
            total = sum(
                int(weight) * value for weight, value in zip(row, heard) if not (is_switch and weight == -STRONG)
            )
            after.append(0 if is_switch and (total < 0 or any(value > 0 for value in controls)) else total)
        values = after
        said.append(values[0])
    return said


@pytest.mark.parametrize("place", range(0, len(SMALL), 5))
def test_the_machine_says_the_same_as_the_polymer(place):
    machine = FOUND.machines[place]
    if machine is None:
        return
    chance = random.Random(place)
    for longest in (1, 4, 30):
        word = [setting for _ in range(60) for setting in [chance.randrange(4)] * chance.randint(1, longest)]
        assert machine.run(word) == plain_run(SMALL[place], word)


def test_smallest_merges_what_no_future_tells_apart():
    twice = Machine(((1, 1, 1, 1), (2, 2, 2, 2), (3, 3, 3, 3), (0, 0, 0, 0)), (0, 1, 0, 1))
    assert len(smallest(twice)) == 2


def test_swapping_the_signals_gives_the_same_pattern():
    assert pattern(machine_of("switch(A, mixer(A, -B))")) == pattern(machine_of("switch(A, mixer(A, -B))"))
    swapped = Machine(
        tuple((n, b, a, ab) for n, a, b, ab in machine_of("switch(A, B)").leads), machine_of("switch(A, B)").says
    )
    assert pattern(swapped) == pattern(machine_of("switch(A, B)"))


def test_a_delay_forgets_a_latch_holds_and_a_clock_turns():
    assert forgets_after(machine_of("relay(A)")) == 1
    latch = machine_of("switch(on, keeper(A))")
    assert forgets_after(latch) is None and circles(latch) == []
    clock = machine_of("relay(switch(A, ↩relay))")
    assert circles(clock)[0].rounds >= {4} and circles(clock)[0].is_plain and circles(clock)[0].core == 1


def test_counters_have_no_end():
    assert machine_of("keeper(A)") is None and machine_of("turner(A)") is None
    one, two, three, trace = values_met(
        [BY_NAME[name] for name in ("keeper(A)", "turner(A)", "keeper(keeper(A))", "turner(mixer(A, -1st of ↩turner))")]
    )
    assert [round(power(met)[-1]) for met in (one, two, three)] == [1, 2, 3]
    assert per_step(trace) > 1.3 > per_step(three)


def test_five_states_can_be_put_in_any_order():
    machine, polymer = machine_of(SHUFFLES_FIVE), BY_NAME[SHUFFLES_FIVE]
    group = circles(machine)[0]
    assert (len(group.states), len(group.turns), group.core) == (5, 120, 60)
    orders = all_orders(machine, group.states)
    assert len(orders) == 120
    circle, swap = simplest(orders)
    assert rounds(circle) == (5,) and rounds(swap) == (2, 1, 1, 1)
    # The same with five real copies of the polymer, each brought to its state by a word of its own.
    ways = {0: ()}
    line = [0]
    for state in line:
        for setting, after in enumerate(machine.leads[state]):
            if after not in ways:
                ways[after] = (*ways[state], setting)
                line.append(after)
    futures = [[chance.randrange(4) for _ in range(40)] for chance in map(random.Random, range(30))]

    def hears(way):
        return [plain_run(polymer, [*way, *future])[len(way) :] for future in futures]

    for places in (circle, swap):
        for start, end in enumerate(places):
            assert hears((*ways[group.states[start]], *orders[places])) == hears(ways[group.states[end]])


def test_eight_states_can_be_put_in_any_order():
    group = circles(machine_of(SHUFFLES_EIGHT))[0]
    assert (len(group.states), len(group.turns), group.core) == (8, 40320, 20160)


def test_in_slow_motion_a_switch_is_a_gate_and_a_chooser_knows_what_came_first():
    gate = slow(machine_of("switch(A, B)"))
    assert gate.is_a_gate and [gate.says[state] for state in gate.leads[0]] == [(0,), (1,), (0,), (0,)]
    assert not slow(machine_of("switch(A, switch(B, ↩1st switch))")).is_a_gate


def test_small_things():
    assert primes_of(60) == (2, 3, 5) and rounds_of((1, 2, 0, 4, 3)) == 6
    assert forgets_all_but_the_time(machine_of("mixer(A, 1st of turner(on))")) == 1


@pytest.fixture(scope="module")
def rows():
    if not TABLE.exists():
        pytest.skip("write the table first")
    return summary.read()


def test_the_text_has_the_counts_of_the_table(rows):
    finite, growth = [row for row in rows if row.states], summary.growth(rows)
    high = sum(count for power, count in growth.items() if not isinstance(power, str) and power > 3)
    numbers = [len(rows), len(finite), len({row.machine for row in finite}), sum(row.proved for row in finite), high]
    numbers += [count for pair in summary.kinds(rows).values() for count in pair]
    numbers += [count for count, _ in summary.primes(rows).values()]
    numbers += [growth[power] for power in (1, 2, 3, summary.FACTOR, summary.UNCLEAR)]
    for number in numbers:
        assert f"{number:,}" in README, number


def test_the_table_agrees_with_the_machines(rows):
    some = [row for row in rows if row.monomers < 3]
    assert [row.states for row in some] == [len(machine) if machine else None for machine in FOUND.machines]

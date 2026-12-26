"""Hiding and finding: each way of hiding against what it should be, the searches on easy cases, and the text against the tables."""

import json
import re
from pathlib import Path

import numpy as np
import pytest

from research.given import all_polymers, short_name  # isort: split

from run import Bench

from research.hiding import check, summary
from research.hiding.at_work import at_work
from research.hiding.cable import parts_behind, through_a_cable
from research.hiding.clutter import hide_in_clutter
from research.hiding.crowd import busy_signals, crowd
from research.hiding.cut import by_size, cut, loudest
from research.hiding.line_up import line_up
from research.hiding.meaning import as_key, echo
from research.hiding.page_text import ON_OFF, OTHERS, STRAIGHT
from research.hiding.part import Part
from research.hiding.parts import holds, on_off, straight
from research.hiding.repetition import roll_out
from research.hiding.routes import on_a_route
from research.hiding.running import answers, same
from research.hiding.same_wiring import same_wiring
from research.hiding.search_teams import found_parts, teams_at_work, teams_by_weights
from research.hiding.signals import signals
from research.hiding.sparsest import sparsest
from research.hiding.teams import TEAM, share
from research.hiding.together import groups
from research.hiding.turning import turn
from research.hiding.units import in_units_of_clutter
from research.hiding.write_clutter import _is

FOLDER = Path(__file__).parents[1] / "research" / "hiding"
README = (FOLDER / "README.md").read_text(encoding="utf-8")
PAGE = (FOLDER / "page" / "index.html").read_text(encoding="utf-8")

DETECTOR = Part("mixer(A, relay(-A))", np.array([[0, 1, 1, 0, 0], [0, 0, -1, 0, 0]], float), on_off=False)
CHOOSER = Part("switch(A, switch(B, ↩1st switch))", np.array([[0, -1, 1, 0, 0], [-1, 0, 0, 1, 0]], float), on_off=True)
RING = Part(
    "relay(relay(mixer(A, ↩1st relay)))",
    np.array([[0, 1, 0, 0, 0, 0], [0, 0, 1, 0, 0, 0], [1, 0, 0, 1, 0, 0]], float),
    on_off=False,
)
UNDOES_IT = Part(
    "mixer(keeper(A), -relay(the same keeper))",
    np.array([[0, 1, -1, 0, 0, 0], [0, 1, 0, 1, 0, 0], [0, 1, 0, 0, 0, 0]], float),
    on_off=False,
)


@pytest.fixture
def draw():
    return np.random.default_rng(7)


def test_a_part_does_what_its_polymer_does():
    a, b = np.ones(6), np.array([0, 0, 1, 1, 1, 1.0])
    heard = np.stack([a, b, np.ones(6)], axis=1)[None]
    assert answers(DETECTOR.wires, DETECTOR.respond, heard).tolist() == [[1, 0, 0, 0, 0, 0]]
    assert answers(CHOOSER.wires, CHOOSER.respond, heard).tolist() == [[1] * 6]  # A was first, so B never gets through


def test_on_off_parts_are_the_polymers_with_strict_switches():
    known = {short_name(polymer): polymer for polymer in all_polymers()}
    parts, heard = on_off(), signals(np.random.default_rng(1), 1, 60)
    bench = Bench([known[part.name] for part in parts], strict=True).run(heard[0, :, 0], heard[0, :, 1])
    assert len(parts) == 879
    assert all(np.array_equal(answers(part.wires, part.respond, heard)[0], said) for part, said in zip(parts, bench))


def test_only_wires_on_a_route_are_kept():
    wires = np.zeros((4, 7))
    wires[0, 1] = wires[1, 4] = 1  # A to 1 to the readout
    wires[2, 5] = wires[3, 0] = wires[0, 3] = 1  # B to 2, which nobody hears, and a loop that 3 belongs to
    kept = on_a_route(wires)
    assert not kept[2].any()
    assert kept[0, 1] == kept[1, 4] == kept[3, 0] == kept[0, 3] == 1


def test_the_loudest_of_many_random_weights(draw):
    largest = np.mean([np.abs(draw.standard_normal(10_000)).max() for _ in range(200)])
    assert abs(largest / loudest(10_000) - 1) < 0.1


@pytest.mark.parametrize("part", [DETECTOR, CHOOSER, RING])
def test_a_little_clutter_hides_nothing(part, draw):
    hidden = hide_in_clutter(part, 150, draw)
    seen = hidden.in_its_own_units(hidden.wires(0.03))
    assert _is(part, cut(in_units_of_clutter(seen)))
    assert not _is(part, by_size(seen))  # units hide more than clutter


@pytest.mark.parametrize("part", [DETECTOR, CHOOSER])
def test_units_change_nothing(part, draw):
    hidden, heard = hide_in_clutter(part, 40, draw), signals(draw, 2, 30)
    wires = hidden.wires(0.02)
    seen = hidden.in_its_own_units(wires)

    def respond(values):
        """An on/off neuron that hears twice as loud also has twice the level. A straight one just passes that on."""
        return part.respond(values / hidden.hears) * hidden.speaks[:-3] if part.on_off else values

    said = answers(seen, respond, heard) / hidden.speaks[0]
    assert np.allclose(said, answers(wires, part.respond, heard), atol=1e-3)


@pytest.mark.parametrize("part", [DETECTOR, CHOOSER, RING])
def test_a_rolled_out_loop_folds_again(part, draw):
    deep, heard = roll_out([part] * 12, 10, 0.1, draw), signals(draw, 40, 12)
    exact = roll_out([part] * 12, 10, 0, draw)
    assert np.allclose(exact.answers(heard), answers(part.wires, part.respond, heard)[:, -1])
    folded = line_up(deep.layers, draw)
    readout = int(np.flatnonzero(folded.places[-1] == deep.readout)[0])
    assert same_wiring(part.wires.astype(int), by_size(folded.average, readout).wires.astype(int))


def test_the_average_of_unrelated_layers_explains_little(draw):
    same_layers = line_up(roll_out([RING] * 8, 10, 0.02, draw).layers, draw).shared
    noise = line_up(draw.standard_normal((8, 10, 13)), draw).shared
    assert same_layers > 0.9
    assert noise < 0.5


def test_a_turn_changes_no_echo(draw):
    turned = turn(RING, draw)
    assert as_key(echo(turned.wires, turned.readout)) == as_key(echo(RING.wires, np.eye(3)[0]))
    assert np.abs(turned.wires[:, :3]).min() > 1e-3  # no weight between neurons is zero any more


def test_the_simplest_view_brings_the_wires_back(draw):
    found = np.rint(sparsest(turn(RING, draw), draw)).astype(int)
    assert same_wiring(RING.wires.astype(int), found, flips=True)


def test_the_simplest_view_can_be_simpler_than_what_was_hidden(draw):
    """A change detector behind a keeper undoes what it added up. Two relays do the same."""
    view = sparsest(turn(UNDOES_IT, draw), draw)
    kept = on_a_route(np.where(np.abs(view) > 0.02, view, 0))
    assert np.count_nonzero(kept) == 2 < np.count_nonzero(UNDOES_IT.wires)
    assert as_key(echo(kept, np.eye(3)[0])) == as_key(echo(UNDOES_IT.wires, np.eye(3)[0]))


def test_from_neuron_to_neuron_a_turned_cable_is_no_disguise(draw):
    speaks, hears = draw.standard_normal((5, 4)), draw.standard_normal((3, 5))
    around = np.linalg.qr(draw.standard_normal((5, 5)))[0]
    assert np.allclose((hears @ around.T) @ (around @ speaks), hears @ speaks)


def test_groups_that_overlap_are_told_apart(draw):
    there = draw.random((60, 400)) < 0.02
    for number in range(0, 400, 10):
        there[:8, number] = True
        there[6:14, number + 5] = True  # two members in common
    assert sorted(map(list, groups(there))) == [list(range(8)), list(range(6, 14))]


def test_parts_that_share_neurons(draw):
    many = crowd(60, draw)
    shared = share(many, 600, draw)
    heard = busy_signals(len(many.parts), 60 * len(many.parts), 1, draw)
    on = at_work(shared.between, shared.outside, heard)
    alone = at_work(many.between, many.outside, heard)
    assert (shared.member.sum(axis=0) == TEAM).all()
    assert (shared.says(on) == alone).mean() > 0.999
    assert found_parts(teams_by_weights(shared.between), shared).mean() > 0.8
    assert 0.2 < found_parts(teams_at_work(on), shared).mean() < 1


def test_a_shared_cable_is_like_clutter(draw):
    many = crowd(200, draw)
    between = through_a_cable(many, 300, draw)
    overlaps = between[many.between == 0]
    busy_rows = np.abs(many.between).sum(axis=1)
    expected = np.sqrt((busy_rows / 300 * 200).sum() / overlaps.size)
    assert abs(overlaps.std() / expected - 1) < 0.1
    assert parts_behind(between, many).all()


def test_ten_percent():
    one = np.array([[1.0, 0, 1, 1]])
    assert same(one, one * 1.09) and not same(one, one * 1.11)
    assert not same(one, np.full((1, 4), np.nan))


def test_the_page_offers_polymers_that_exist():
    known = {short_name(polymer) for polymer in all_polymers()}
    assert {*STRAIGHT, *ON_OFF, *OTHERS} <= known
    data = (FOLDER / "page" / "data.js").read_text(encoding="utf-8")
    parts = json.loads(re.search(r"const PARTS = (\[.*?\n\]);", data, re.DOTALL)[1])
    assert len(parts) == len(STRAIGHT) + len(ON_OFF) + len(OTHERS)


def test_the_write_up_has_the_numbers_of_the_tables():
    for table in (check.clutter_table(), check.copies_table(), check.sharing_table()):
        for line in table:
            assert line in README
    for name, number in check.numbers().items():
        assert number in README, name
    assert check.numbers()["and those in which the part is missed"] == "0"
    assert f"the {len(straight()):,} polymers" in README
    assert f"{sum(map(holds, straight())):,} of them hold one for good" in README
    assert f"the {len(on_off())} with switches" in README


def test_the_page_quotes_the_tables():
    numbers = check.numbers()
    for name in (
        "cluttered networks that work",
        "different things that straight parts do",
        "simpler than what was hidden",
    ):
        assert numbers[name] in PAGE
    assert "{{" not in PAGE


def test_what_the_cable_table_says():
    cable = summary.cable()
    assert cable[100][1] == 1  # with 100 wires, all parts are found
    assert cable[600][0] < 0.5 < cable[800][0]  # it takes more than 600 until most of them work

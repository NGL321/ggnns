import json
import shutil
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np
import pytest
from convolution import convolution
from gated_memories import gated_memories, with_weights
from hypernetwork import hypernetwork
from nested_modules import nested_modules
from small_resnet import small_resnet
from turner import turner
from two_way_hierarchy import two_way_hierarchy

from polymer import MLP, AlexNet, MaxPool, Shape, copy, count, each, every, full, parse, pick, ring, slide, unroll, view
from polymer.viewing.network_data import network_data

needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="needs Node.js to run the viewer's code")


def every_rule():
    """One cable for each rule, with sizes and settings that reach past the edges."""
    shape = Shape("Every rule")
    x = shape.open("x", 7)
    for number, (rule, size) in enumerate(
        [
            (full, 3),
            (every, 3),
            (each, 7),
            (copy, 7),
            (slide(3, 2, 1), 4),
            (slide(4, 1, 2), 8),
            (ring(4), 7),
            (pick(2, -1), 5),
        ]
    ):
        shape.cable(x, shape.neurons(f"y{number}", size), rule)
    return shape


def copies_between_copies():
    shape = Shape("Copies")
    first = shape.add("first", MLP(2, 3), copies=3)
    second = shape.add("second", MLP(3, 2), copies=3, own=True)
    shape.cable(first.y, second.x, each, full)
    shape.cable(first.y, shape.neurons("all", 4))
    return shape


NETWORKS = [
    every_rule(),
    copies_between_copies(),
    convolution(),
    turner(),
    MaxPool(2, 8, 3, 2, pad=1),
    small_resnet(),
    hypernetwork(),
    gated_memories(),
    two_way_hierarchy(sizes=(12, 6, 3)),
    nested_modules(depth=2, branches=3),
]


def data_of(network):
    return json.loads(json.dumps(network_data("test", network)))


@needs_node
def test_the_viewer_finds_the_same_wires_as_unroll():
    flats = [unroll(network) for network in NETWORKS]
    parsed = [parse(flat) for flat in flats]
    cases = [*zip(NETWORKS, flats), *((shape, unroll(shape)) for shape in parsed)]
    script = Path(__file__).parent / "find_wires.js"
    sent = json.dumps([data_of(case) for case in cases])
    answers = subprocess.run(["node", str(script)], input=sent, capture_output=True, text=True, check=True)

    for (shape, flat), found in zip(cases, json.loads(answers.stdout)):
        weights = [float(f"{weight:.4g}") for weight in flat.wire_weights()]
        wires = Counter(zip(flat.senders.tolist(), flat.listeners.tolist(), flat.next.tolist(), weights))
        assert found["names"] == flat.names, shape.name
        assert Counter(map(tuple, found["hears"])) == wires, shape.name
        assert Counter(map(tuple, found["heardBy"])) == wires, shape.name
        assert Counter(map(tuple, found["entries"])) == wires, shape.name

        rows = [name.split("[")[0] for name in flat.names]
        between = Counter((rows[sender], rows[listener]) for sender, listener in zip(flat.senders, flat.listeners))
        if shape in NETWORKS:
            pairs = Counter()
            for source, target, number in found["pairs"]:
                pairs[source, target] += number
            assert pairs == between, shape.name


def test_a_large_network_stays_small_on_the_page():
    data = data_of(AlexNet())
    assert len(json.dumps(data)) < 60_000
    assert sum(link["wires"] for link in data["links"]) == count(AlexNet())["wires"]


def test_unknown_weights_stay_unknown():
    network = MLP(2, 3, 1)
    assert data_of(network)["links"][0]["weights"] == {"count": 6, "fixed": False, "values": None}
    flat = unroll(network)
    known = data_of((network, flat))["links"][0]["weights"]["values"]
    assert np.allclose(known, flat.weights[4:10], rtol=1e-3)


def test_parsed_rows_are_drawn_as_the_images_they_are():
    layers = {layer["name"]: layer["size"] for layer in data_of(unroll(small_resnet()))["layers"]}
    assert layers["x"] == [3, 8, 8] and layers["stage1_0.conv1"] == [2, 4, 4]


def test_view_writes_one_page_that_needs_no_other_files(tmp_path):
    network = gated_memories()
    path = view(
        {"Shape": network, "With weights": (network, with_weights(network)), "Flat": unroll(network)},
        tmp_path / "page.html",
        title="Memories <3",
    )
    page = path.read_text()
    assert "<title>Memories &lt;3</title>" in page
    assert "{{" not in page and "<script src" not in page
    start = page.index('id="networks">') + len('id="networks">')
    networks = json.loads(page[start : page.index("</script>", start)])
    assert [network["name"] for network in networks] == ["Shape", "With weights", "Flat"]


def test_one_network_gives_the_page_its_name(tmp_path):
    assert "<title>Convolution</title>" in view(convolution(), tmp_path / "page.html").read_text()

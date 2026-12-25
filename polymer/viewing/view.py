"""Look at a network as a graph."""

from pathlib import Path

from ..storing import Flat
from .build_page import build_page
from .network_data import network_data


def view(network, path="network.html", title=None):
    """Write a page that shows a network folded, unrolled, or anywhere in between.

    network   a shape
              a flat graph, which gets parsed first
              a pair (shape, flat), to show a shape with the weights of its unrolled graph
              a dictionary {name: any of these}, to put several on one page
    path      where to write the page; it needs no other files
    title     the page's title

    Returns the path.
    """
    if not isinstance(network, dict):
        network = {_name(network): network}
    networks = [network_data(name, one) for name, one in network.items()]
    title = title or (networks[0]["name"] if len(networks) == 1 else "Networks")
    path = Path(path)
    path.write_text(build_page(title, networks), encoding="utf-8")
    return path


def _name(network):
    if isinstance(network, Flat):
        return "Parsed network"
    return (network[0] if isinstance(network, tuple) else network).name

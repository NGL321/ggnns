"""Every example on one page, to explore in a browser."""

from convolution import convolution
from fractal_network import fractal_network
from full_size import resnet18
from gated_memories import gated_memories, with_weights
from grid_sheet import grid_sheet
from hopfield import PICTURES, hopfield
from hypernetwork import hypernetwork
from nested_modules import nested_modules
from ring_attractor import ring_attractor
from small_resnet import small_resnet
from turner import turner
from two_way_hierarchy import two_way_hierarchy

from polymer import AlexNet, parse, unroll, view, with_levels


def gallery():
    """Networks as they were built, some of them with the structure that parsing finds in their wires."""
    memories = gated_memories()
    memories = memories, with_weights(memories)
    ring, sheet, hierarchy, modules = ring_attractor(), grid_sheet(), two_way_hierarchy(), nested_modules()
    pictures = hopfield(PICTURES.values())
    return {
        "Ring attractor": (ring, unroll(ring)),
        "Grid sheet": (sheet, unroll(sheet)),
        "Hopfield network": (pictures, unroll(pictures)),
        "Two-way hierarchy": (hierarchy, unroll(hierarchy)),
        "Two-way hierarchy, parsed": unroll(hierarchy),
        "Nested modules": (modules, unroll(modules)),
        "Nested modules, parsed": unroll(modules),
        "Fractal network": fractal_network(),
        "Fractal network, parsed": unroll(fractal_network()),
        "Fractal network, parsed and grown": with_levels(parse(unroll(fractal_network())), 5),
        "Gated memories": memories,
        "Gated memories, parsed": memories[1],
        "Turner": turner(),
        "Small ResNet": small_resnet(),
        "Small ResNet, parsed": unroll(small_resnet()),
        "Hypernetwork": hypernetwork(),
        "Convolution": convolution(),
        "AlexNet": AlexNet(),
        "ResNet-18": resnet18(),
    }


if __name__ == "__main__":
    print(f"open {view(gallery(), 'gallery.html', title='Network viewer')}")

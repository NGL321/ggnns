"""Cut everything that could be clutter. What's left behind the readout is a small network."""

from dataclasses import dataclass

import numpy as np
from scipy.sparse import csr_array

from research.hiding.routes import on_a_route
from research.hiding.units import usual


@dataclass
class Found:
    """neurons  their places in the large network, the readout first
    wires    neurons × (neurons + signals), with 1 and -1 for the wires that are left
    """

    neurons: np.ndarray
    wires: np.ndarray

    def out_of(self, large):
        """The same small network, with the weights of the large one."""
        columns = np.append(self.neurons, np.arange(len(large), large.shape[1]))
        return np.where(self.wires, large[np.ix_(self.neurons, columns)], 0)


def cut(sizes, readout=0):
    """Keep each wire that stands out and lies on a route to the readout.

    sizes  the weights in units of clutter: neurons × (neurons + signals)
    """
    return behind(readout, standing_out(sizes))


def by_size(wires, readout=0):
    """The same, but without undoing the units first: all weights are compared with the usual size of all."""
    return cut(wires / usual(wires), readout)


def loudest(count):
    """About how large the largest of so many random weights of size 1 is."""
    return np.sqrt(2 * np.log(count))


def standing_out(sizes):
    """The sign of each wire that's louder than clutter ever is, as a sparse matrix."""
    listeners, senders = np.nonzero(np.abs(sizes) > loudest(sizes.size))
    return csr_array((np.sign(sizes[listeners, senders]), (listeners, senders)), shape=sizes.shape)


def behind(readout, wires):
    """The readout, everyone it hears, everyone they hear, and so on, as long as a signal reaches them."""
    neurons = [readout]
    for neuron in neurons:
        senders = wires.indices[wires.indptr[neuron] : wires.indptr[neuron + 1]]
        neurons += [sender for sender in np.sort(senders) if sender < wires.shape[0] and sender not in neurons]
    places = np.array([readout, *sorted(neurons[1:])])
    small = wires[places].toarray()[:, np.append(places, np.arange(*wires.shape))]
    return _without_the_rest(Found(places, on_a_route(small)))


def _without_the_rest(found):
    """Drop the neurons that have no wires left."""
    used = (found.wires != 0).any(axis=1)
    used[0] = True
    signals = np.ones(found.wires.shape[1] - len(used), bool)
    return Found(found.neurons[used], found.wires[used][:, np.append(used, signals)])

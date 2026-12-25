// The axes of the adjacency matrix.
//
// Rows hear and columns send, and both list the same things in the same order. So one list of bands
// serves for both axes: a folded node gets one wide band, and an unrolled layer one step per neuron.

const FOLDED_BAND = 72;
const NEURON_BAND = 24;
const GROUP_TITLE = 28; // room before the first band of an open group
const GROUP_END = 8;

/** Returns {total, leaves, groups, of: Map(node -> band)}. A band is {node, start, size}. */
function layOutBands(network) {
  const bands = { total: 0, leaves: [], groups: [], of: new Map() };
  const add = (node) => {
    const band = { node, start: bands.total, size: 0 };
    bands.of.set(node, band);
    if (node.kind === "group" && node.open) {
      const inner = node !== network.root;
      if (inner) bands.groups.push(band);
      bands.total += inner ? GROUP_TITLE : 0;
      node.children.forEach(add);
      bands.total += inner ? GROUP_END : 0;
    } else {
      bands.leaves.push(band);
      bands.total += node.open ? node.count * NEURON_BAND : FOLDED_BAND;
    }
    band.size = bands.total - band.start;
  };
  add(network.root);
  return bands;
}

/** The leaf at a place along the axis, or undefined. */
function leafAt(bands, place) {
  return bands.leaves.find(({ start, size }) => place >= start && place < start + size);
}

// Draws the entries of the adjacency matrix, one screen pixel or one square per entry.
//
// It goes row by row and works out what each neuron hears from the cable rules. Where many rows
// share a pixel, one of them stands for the others. So the time depends on the size of the screen
// and not on the size of the matrix, and AlexNet's 4 trillion entries are no problem.

class MatrixEntries {
  constructor(network) {
    this.network = network;
    this.sums = new Float64Array(network.root.count);
    this.states = new Uint8Array(network.root.count); // 0: no wire, 1: known weight, 2: learned
    this.largest = Math.max(1e-12, ...network.links.map(({ weights }) => largestSize(weights.values)));
  }

  /** Everything one neuron hears, as {senders, sums, states}. Parallel wires add up. Call `clear` afterwards. */
  hear(layer, position, counts) {
    const { network, sums, states } = this;
    const senders = [];
    for (const link of network.links) {
      if (!counts(link) || !link.pairs.some(({ from, to }) => to === layer && from.open)) continue;
      const { values } = link.weights;
      network.eachSender(link, position, (sender, number) => {
        if (!states[sender]) senders.push(sender);
        states[sender] = values && states[sender] !== 2 ? 1 : 2;
        if (values) sums[sender] += values[number];
      });
    }
    return senders;
  }

  clear(senders) {
    for (const sender of senders) this.sums[sender] = this.states[sender] = 0;
  }

  /** Paint onto a canvas. `at` turns a place along the axes into pixels: {scale, x, y}. */
  paint(canvas, bands, at, counts, colors) {
    const { width, height } = canvas;
    const context = canvas.getContext("2d");
    const image = context.createImageData(width, height);
    const pixels = new Uint32Array(image.data.buffer);
    const tints = { positive: packColor(colors.positive), negative: packColor(colors.negative), ink: packColor(colors.ink) };
    const step = NEURON_BAND * at.scale;
    const strongest = new Float64Array(width);

    for (const { node, start } of bands.leaves) {
      if (!node.open) continue;
      const top = at.y + start * at.scale;
      for (const { place, from, to } of visibleRows(top, step, node.count, height)) {
        const senders = this.hear(node, node.first + place, counts);
        if (step < 1) strongest.fill(0);
        this.paintRow(senders, { from, to, step, width, pixels, strongest, tints, at, bands });
        this.clear(senders);
      }
    }
    context.putImageData(image, 0, 0);
  }

  paintRow(senders, { from, to, step, width, pixels, strongest, tints, at, bands }) {
    let layer = null;
    let left = 0;
    for (const sender of senders) {
      if (!layer || sender < layer.first || sender >= layer.first + layer.count) {
        layer = this.network.layerOf(sender);
        left = at.x + (bands.of.get(layer)?.start ?? 0) * at.scale;
      }
      if (!layer.open || !bands.of.has(layer)) continue;
      const x = left + (sender - layer.first) * step;
      if (x + step < 0 || x >= width) continue;

      const learned = this.states[sender] === 2;
      const sum = this.sums[sender];
      if (!learned && sum === 0) continue;
      const strength = learned ? 0.8 : 0.3 + 0.7 * Math.sqrt(Math.min(1, Math.abs(sum) / this.largest));
      const tint = learned ? tints.ink : sum > 0 ? tints.positive : tints.negative;
      const color = (tint | (Math.round(strength * 255) << 24)) >>> 0;
      if (step < 1) {
        const column = Math.floor(x);
        if (column < 0 || strongest[column] >= strength) continue;
        strongest[column] = strength;
        for (let row = from; row < to; row++) pixels[row * width + column] = color;
        continue;
      }
      const gap = step >= 6 ? 1 : 0;
      const [first, last] = [Math.max(0, Math.round(x)), Math.min(width, Math.max(Math.round(x + step) - gap, Math.round(x) + 1))];
      for (let row = from; row < Math.max(from + 1, to - gap); row++) pixels.fill(color, row * width + first, row * width + last);
    }
  }
}

/** The rows of a layer to paint, as {place, from, to}: one per neuron, or one per pixel if neurons are smaller. */
function visibleRows(top, step, count, height) {
  const bottom = top + step * count;
  if (bottom <= 0 || top >= height) return [];
  if (step >= 1) {
    const first = Math.max(0, Math.floor(-top / step));
    const last = Math.min(count, Math.ceil((height - top) / step));
    return everyone(Math.max(0, last - first))
      .map((index) => first + index)
      .map((place) => ({
        place,
        from: Math.max(0, Math.round(top + place * step)),
        to: Math.min(height, Math.round(top + (place + 1) * step)),
      }));
  }
  const first = Math.max(0, Math.floor(top));
  const last = Math.min(height, Math.max(Math.ceil(bottom), first + 1));
  return everyone(last - first).map((index) => {
    const row = first + index;
    const place = Math.min(count - 1, Math.max(0, Math.floor((row + 0.5 - top) / step)));
    return { place, from: row, to: row + 1 };
  });
}

function largestSize(values) {
  return (values ?? []).reduce((largest, value) => Math.max(largest, Math.abs(value)), 0);
}

/** "rgb(1, 2, 3)" as a number whose bytes are in the order that image data has. */
function packColor(color) {
  const [red, green, blue] = color.match(/[\d.]+/g).map(Number);
  return red | (green << 8) | (blue << 16);
}

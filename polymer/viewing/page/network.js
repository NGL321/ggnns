// The network as a tree of groups and layers, plus the links between layers.

class Network {
  constructor(data) {
    Object.assign(this, { name: data.name, counts: data.counts, text: data.text, recursions: data.recursions });
    this.links = data.links;
    this.root = { kind: "group", id: "root", name: data.name, shape: data.name, parent: null, children: [], copies: 0 };

    this.groups = data.groups.map((group, index) => ({ ...group, kind: "group", id: `g${index}`, children: [] }));
    this.layers = data.layers.map((layer, index) => ({
      ...layer,
      kind: "layer",
      id: `l${index}`,
      count: layer.size.reduce((product, length) => product * length, 1),
    }));

    const parentOf = (index) => (index === null ? this.root : this.groups[index]);
    this.groups.forEach((group, index) => (group.parent = parentOf(data.groups[index].parent)));
    this.layers.forEach((layer, index) => (layer.parent = parentOf(data.layers[index].group)));
    for (const node of [...this.groups, ...this.layers]) node.parent.children.push(node);
    this.nodes = [this.root, ...this.groups, ...this.layers];

    this.measure(this.root);
    this.root.open = true;
    this.links.forEach((link) => (link.pairs = this.pairsOf(link)));
    this.layers.forEach((layer) => (layer.round = this.isRound(layer)));
    this.measureDistances();
  }

  /** How many cables each layer is away from the inputs, or from the first layer if there are no inputs. */
  measureDistances() {
    const pairs = this.links.flatMap((link) => link.pairs).filter(({ from, to }) => from !== to);
    let edge = this.layers.filter((layer) => !pairs.some(({ to }) => to === layer));
    if (!edge.length) edge = [this.layers[0]];
    edge.forEach((layer) => (layer.distance = 0));
    for (let distance = 1; edge.length; distance++) {
      const next = pairs.filter(({ from, to }) => from.distance === distance - 1 && to.distance === undefined);
      edge = [...new Set(next.map(({ to }) => to))];
      edge.forEach((layer) => (layer.distance = distance));
    }
  }

  /** The distance of a layer, or of the closest layer in a group. */
  distance(node) {
    if (node.kind === "layer") return node.distance ?? Infinity;
    return Math.min(...node.children.map((child) => this.distance(child)));
  }

  /** Whether a row is best drawn as a circle: if its neurons hear each other, it has no beginning and no end. */
  isRound(layer) {
    const axes = layer.size.filter((length) => length > 1);
    if (axes.length !== 1 || layer.count < 3 || layer.count > 160) return false;
    return this.links.some(
      ({ pairs, wires }) => pairs.some(({ from, to }) => from === layer && to === layer) && wires / pairs.length > layer.count,
    );
  }

  /** Give every group its first neuron and neuron count, and put children in the order they were built. */
  measure(node) {
    if (node.kind === "layer") return;
    node.children.forEach((child) => this.measure(child));
    node.children.sort((one, other) => one.first - other.first);
    node.first = Math.min(...node.children.map((child) => child.first));
    node.count = node.children.reduce((sum, child) => sum + child.count, 0);
  }

  /** The layer that a neuron belongs to. */
  layerOf(position) {
    let low = 0;
    let high = this.layers.length - 1;
    while (low < high) {
      const middle = (low + high + 1) >> 1;
      if (this.layers[middle].first <= position) low = middle;
      else high = middle - 1;
    }
    return this.layers[low];
  }

  /** Every wire into a neuron, as {link, sender, listener, number, weight}. */
  hears(position) {
    return this.links.flatMap((link) => this.wiresAt(link, position, "senders"));
  }

  /** Every wire out of a neuron. */
  heardBy(position) {
    return this.links.flatMap((link) => this.wiresAt(link, position, "listeners"));
  }

  /** The wires of one link that end at a neuron ("senders") or start there ("listeners"). */
  wiresAt(link, position, ask) {
    const [near, far] = ask === "senders" ? [link.target, link.source] : [link.source, link.target];
    return placesIn(near, position).flatMap((place) =>
      combineAxes(link.axes, ask, place).map(([other, number]) => {
        const partner = positionAt(far, other);
        const [sender, listener] = ask === "senders" ? [partner, position] : [position, partner];
        return { link, sender, listener, number, weight: link.weights.values?.[number] ?? null };
      }),
    );
  }

  /** Visit every wire of one link into a neuron, as visit(sender, number). Makes no lists, so it's quick. */
  eachSender(link, position, visit) {
    const single = link.source.length === 1 ? link.source[0][0] : null;
    for (const place of placesIn(link.target, position)) {
      const places = splitPlace(place, link.axes.map((axis) => axis.listeners));
      const along = link.axes.map((axis, index) => RULES[axis.rule.kind].senders(axis, places[index]));
      const go = (index, other, number) => {
        const axis = link.axes[index];
        for (const [step, n] of along[index]) {
          const [next, nextNumber] = [other * axis.senders + step, number * axis.numbers + n];
          if (index < along.length - 1) go(index + 1, next, nextNumber);
          else visit(single === null ? positionAt(link.source, next) : single + next, nextNumber);
        }
      };
      go(0, 0, 0);
    }
  }

  /** Which layers a link joins, and through how many wires. */
  pairsOf(link) {
    if (link.source.length === 1 && link.target.length === 1) {
      return [this.pair(link.source[0], link.target[0], link.wires)];
    }
    // Copies are laid out along the first axis, so its wires say which copies are joined.
    const [first, ...others] = link.axes;
    const wiresEach = others.reduce((product, axis) => product * axis.wires, 1);
    const sourcePlace = others.reduce((product, axis) => product * axis.senders, 1);
    const targetPlace = others.reduce((product, axis) => product * axis.listeners, 1);
    const found = new Map();
    for (let listener = 0; listener < first.listeners; listener++) {
      const target = stretchAt(link.target, listener * targetPlace);
      for (const [sender] of RULES[first.rule.kind].senders(first, listener)) {
        const source = stretchAt(link.source, sender * sourcePlace);
        const key = `${source[0]}>${target[0]}`;
        if (!found.has(key)) found.set(key, this.pair(source, target, 0));
        found.get(key).wires += wiresEach;
      }
    }
    return [...found.values()];
  }

  pair(source, target, wires) {
    return { from: this.layerOf(source[0]), to: this.layerOf(target[0]), wires };
  }

  neuronName(position) {
    const layer = this.layerOf(position);
    const place = position - layer.first;
    if (layer.names) return layer.names[place];
    return layer.size.length === 0 ? layer.name : `${layer.name}[${splitPlace(place, layer.size).join(",")}]`;
  }
}

/** Where a neuron stands within a bundle. A bundle can hold the same neuron twice. */
function placesIn(bundle, position) {
  const places = [];
  let before = 0;
  for (const [start, stop] of bundle) {
    if (position >= start && position < stop) places.push(before + position - start);
    before += stop - start;
  }
  return places;
}

function stretchAt(bundle, place) {
  for (const stretch of bundle) {
    const length = stretch[1] - stretch[0];
    if (place < length) return stretch;
    place -= length;
  }
  throw new RangeError("place is outside the bundle");
}

function positionAt(bundle, place) {
  for (const [start, stop] of bundle) {
    if (place < stop - start) return start + place;
    place -= stop - start;
  }
  throw new RangeError("place is outside the bundle");
}

// The single wires of a cable, when both of its ends are unrolled.

const MOST_WIRES = 5000; // per link; above this, only one listener's wires are drawn, as an example
const CROWDED = 1500; // per edge; above this, all wires are drawn faintly, and one listener's wires stand out
const MOST_PER_EXAMPLE = 500;
const MOST_ARROWS = 60;
const MOST_WEIGHTS = 4;

/** The wires to draw for an edge: {links, standOut, complete, count}.
 *  `links` has a list of wires per link, the largest first, so that small ones stay visible on top. */
function wiresOf(network, edge) {
  const { from, to } = edge;
  const isFrom = ({ sender }) => sender >= from.first && sender < from.first + from.count;
  const into = (link, listener) => network.wiresAt(link, listener, "senders").filter(isFrom);
  const example = to.first + middleNeuron(to);

  const drawn = { links: [], standOut: [], complete: true };
  for (const link of edge.links) {
    const count = link.pairs.find((pair) => pair.from === from && pair.to === to).wires;
    if (count <= MOST_WIRES) {
      drawn.links.push(everyone(to.count).flatMap((place) => into(link, to.first + place)));
    } else {
      drawn.complete = false;
      drawn.standOut.push(...thinOut(into(link, example)));
    }
  }
  drawn.links.sort((one, other) => other.length - one.length);
  drawn.count = drawn.standOut.length + drawn.links.reduce((sum, wires) => sum + wires.length, 0);
  if (drawn.count > CROWDED) drawn.standOut.push(...drawn.links.flat().filter(({ listener }) => listener === example));
  return drawn;
}

function thinOut(wires) {
  if (wires.length <= MOST_PER_EXAMPLE) return wires;
  const step = wires.length / MOST_PER_EXAMPLE;
  return everyone(MOST_PER_EXAMPLE).map((index) => wires[Math.floor(index * step)]);
}

/** A neuron in the middle of a row, or in the middle of an image's first channel. */
function middleNeuron(layer) {
  const axes = layer.size.filter((length) => length > 1);
  if (axes.length < 2) return Math.floor(layer.count / 2);
  const [rows, columns] = axes.slice(-2);
  return Math.floor(rows / 2) * columns + Math.floor(columns / 2);
}

/** Wires as canvas paths, one per color: {positive, negative, unknown, ends}.
 *  `ends` says where the arrows go, if there are few enough wires for arrows. */
function traceWires(wires, edge, layout) {
  const paths = { positive: new Path2D(), negative: new Path2D(), unknown: new Path2D(), ends: [] };
  wires.forEach((wire, index) => {
    const color = !wire.weight ? "unknown" : wire.weight > 0 ? "positive" : "negative";
    const spread = spreadOf(index, wires.length);
    const arrival = traceWire(paths[color], wire, edge, spread, layout);
    if (wires.length <= MOST_ARROWS) paths.ends.push({ ...arrival, color, weight: wire.weight });
  });
  return paths;
}

/** Add one wire to a path. Returns where it touches its listener, at which angle, and where its middle is. */
function traceWire(path, wire, edge, spread, layout) {
  const [first, last] = edge.reversed ? ["entry", "exit"] : ["exit", "entry"];
  const start = neuronPoint(wire.sender, edge.from, first, edge, layout);
  const end = neuronPoint(wire.listener, edge.to, last, edge, layout);
  const lanes = edge.route.filter(({ kind }) => kind === "lane" || kind === "corner");
  const within = edge.from === edge.to && edge.from.open && edge.from.count > 1;

  if (within && wire.sender === wire.listener) return traceLoop(path, end, edge, layout);
  if (within) return traceCurve(path, start, end, chordBend(start, end, edge, layout), edge, layout);
  if (!lanes.length) return traceCurve(path, start, end, sideBend(start, end, edge), edge, layout);

  // In a lane, wires run side by side, as one cable.
  const { flowsDown } = layout;
  const shifted = lanes.map((point) =>
    flowsDown ? { ...point, x: point.x + spread } : { ...point, y: point.y + spread },
  );
  traceRoute(path, [{ ...start, kind: "end" }, ...shifted, { ...end, kind: "end" }], flowsDown);
  return { ...touch(end, edge.angle, edge, layout), middle: edge.middle };
}

/** A curve that is pulled toward a point. */
function traceCurve(path, start, end, pull, edge, layout) {
  path.moveTo(start.x, start.y);
  path.quadraticCurveTo(pull.x, pull.y, end.x, end.y);
  const middle = { x: (start.x + 2 * pull.x + end.x) / 4, y: (start.y + 2 * pull.y + end.y) / 4 };
  return { ...touch(end, Math.atan2(end.y - pull.y, end.x - pull.x), edge, layout), middle };
}

/** A small loop from a neuron to itself: outward on a circle, and upward otherwise. */
function traceLoop(path, point, edge, layout) {
  const { art } = layout.boxes.get(edge.to);
  const middle = sheetMiddle(edge.to, layout);
  const angle = art instanceof RoundSheet ? Math.atan2(point.y - middle.y, point.x - middle.x) : -Math.PI / 2;
  const reach = neuronRadius(art.pitch) * 3.4;
  const side = (turn) => ({ x: point.x + reach * Math.cos(angle + turn), y: point.y + reach * Math.sin(angle + turn) });
  const [one, other] = [side(-0.6), side(0.6)];
  path.moveTo(point.x, point.y);
  path.bezierCurveTo(one.x, one.y, other.x, other.y, point.x, point.y);
  const top = { x: point.x + reach * 0.75 * Math.cos(angle), y: point.y + reach * 0.75 * Math.sin(angle) };
  return { ...touch(point, angle + 0.6 + Math.PI, edge, layout), middle: top };
}

/** Within a circle, wires bend toward the middle. In a grid, they run straight. */
function chordBend(start, end, edge, layout) {
  const half = { x: (start.x + end.x) / 2, y: (start.y + end.y) / 2 };
  if (!edge.from.round) return half;
  const middle = sheetMiddle(edge.from, layout);
  return { x: middle.x + (half.x - middle.x) * 0.35, y: middle.y + (half.y - middle.y) * 0.35 };
}

/** Wires are straight, except in two-way cables, where each direction bends to its own side. */
function sideBend(start, end, edge) {
  const [dx, dy] = [end.x - start.x, end.y - start.y];
  const bend = edge.shift ? 0.14 : 0;
  return { x: (start.x + end.x) / 2 - dy * bend, y: (start.y + end.y) / 2 + dx * bend };
}

function sheetMiddle(layer, layout) {
  const box = layout.boxes.get(layer);
  const [left, top] = artCorner(box, layout);
  return { x: left + box.art.width / 2, y: top + box.art.height / 2 };
}

/** The point on the listener's outline where a wire arrives from an angle. */
function touch(end, angle, edge, layout) {
  const { art } = layout.boxes.get(edge.to);
  const radius = edge.to.kind === "layer" && edge.to.open ? neuronRadius(art.pitch) + 1 : 0;
  return { x: end.x - radius * Math.cos(angle), y: end.y - radius * Math.sin(angle), angle };
}

function spreadOf(index, count) {
  return ((index + 0.5) / count - 0.5) * Math.min(12, count * 1.5);
}

/** The middle of a neuron on the page. In a folded node, the point where its cable ends. */
function neuronPoint(position, node, side, edge, layout) {
  const box = layout.boxes.get(node);
  if (node.kind === "layer" && node.open) {
    const [left, top] = artCorner(box, layout);
    const [x, y] = box.art.position(position - node.first);
    return { x: left + x, y: top + y };
  }
  const { flow, cross } = box[side](edge);
  const [alongFlow, acrossFlow] = [box.flow + flow, box.cross + cross];
  return layout.flowsDown ? { x: acrossFlow, y: alongFlow } : { x: alongFlow, y: acrossFlow };
}

/** Everything one neuron hears and everyone who hears it, as {hears, heardBy, paths}. */
function wiresAround(network, position, edges, layout) {
  const hears = network.hears(position);
  const heardBy = network.heardBy(position);
  const byEdge = new Map();
  for (const wire of [...hears, ...heardBy]) {
    const from = standIn(network.layerOf(wire.sender));
    const to = standIn(network.layerOf(wire.listener));
    const id = `${from.id}>${to.id}${wire.link.next ? " next" : ""}`;
    if (!byEdge.has(id)) byEdge.set(id, []);
    byEdge.get(id).push(wire);
  }
  const paths = [...byEdge].map(([id, wires]) => {
    const edge = edges.find((some) => some.id === id);
    return { edge, count: wires.length, ...traceWires(wires, edge, layout) };
  });
  return { hears, heardBy, paths };
}

// Decides where everything goes.
//
// Signals flow in one direction, across or down. All sums here use two coordinates:
//   flow    along that direction
//   cross   at right angles to it
// so the same code lays out both. `toPage` turns them into x and y.
//
// Inside each open group, things are put in ranks: whoever hears comes after whoever sends.
// A cable that passes a rank gets a lane there, so it doesn't run through anything.
// In a loop, a cable that points backward runs beside the others, with its arrow at the other end.
// Cables that enter or leave an open group pass its edge at a port.

const SPACE = { ranks: 64, nodes: 30, lanes: 16, port: 34, inset: 18, header: 34, loop: 36, sheet: 9 };

/** Returns {boxes: Map(node -> box), locals: Map(group -> its cables), flowsDown, bounds}. */
function layOut(network, edges, flowsDown) {
  orientEdges(network, edges);
  const layout = { boxes: new Map(), locals: new Map(), flowsDown };
  const root = boxFor(network.root, edges, layout);
  settle(root, 0, 0, layout);
  layout.bounds = pageRect(root, layout);
  return layout;
}

/** Decide which end of each edge comes first along the flow: its `tail`, and then its `head`.
 *  That's usually where the signals come from. But in a loop, some edges have to run back,
 *  and those are `reversed`: they are placed like the others, and only drawn the other way. */
function orientEdges(network, edges) {
  const forward = new Map(); // node -> whatever comes after it
  const leadsTo = (start, goal, seen = new Set()) => {
    if (start === goal) return true;
    if (seen.has(start)) return false;
    seen.add(start);
    return (forward.get(start) ?? []).some((next) => leadsTo(next, goal, seen));
  };
  // Edges that lead away from the inputs go first, so they are the ones that keep their direction.
  const leadsAway = ({ from, to }) => network.distance(from) < network.distance(to);
  const order = (edge) => (leadsAway(edge) ? 0 : 2) + (edge.next ? 1 : 0);
  for (const edge of [...edges].sort((one, other) => order(one) - order(other))) {
    Object.assign(edge, { tail: edge.from, head: edge.to, reversed: false });
    if (edge.from === edge.to) continue;
    const group = sharedGroup(edge.from, edge.to);
    const [from, to] = [childHolding(group, edge.from), childHolding(group, edge.to)];
    if (leadsTo(to, from)) Object.assign(edge, { tail: edge.to, head: edge.from, reversed: true });
    else forward.set(from, [...(forward.get(from) ?? []), to]);
  }
}

/** The size of a node, with everything inside it arranged:
 *  {node, length, before, after, entry(edge), exit(edge)}
 *  `before` and `after` are how far it reaches from its middle line. */
function boxFor(node, edges, layout) {
  if (node.kind === "group" && node.open) return openBox(node, edges, layout);
  return node.kind === "group" ? cardBox(node, layout) : layerBox(node, layout);
}

function layerBox(layer, layout) {
  const { flowsDown } = layout;
  const art = layer.open ? sheetFor(layer, flowsDown) : blockFor(layer, flowsDown);
  const lines = layerLabel(layer);
  const labelWidth = Math.max(...lines.map((line, index) => measureText(line, index ? FONTS.detail : FONTS.name)));
  const labelHeight = lines.length * LINE_HEIGHT;
  const [artLength, artBreadth] = flowsDown ? [art.height, art.width] : [art.width, art.height];
  const gap = (flowsDown ? 10 : 6) + (layer.open ? SPACE.sheet : 0);
  const [labelLength, labelBreadth] = flowsDown ? [labelHeight, labelWidth + gap] : [labelWidth, labelHeight + gap];
  const length = Math.max(artLength, labelLength);
  const margin = (length - artLength) / 2;
  return {
    node: layer,
    art,
    lines,
    gap,
    length,
    before: artBreadth / 2,
    after: artBreadth / 2 + labelBreadth,
    entry: (edge) => ({ flow: margin, cross: edge.shift ?? 0 }),
    exit: (edge) => ({ flow: length - margin, cross: edge.shift ?? 0 }),
  };
}

function cardBox(group, layout) {
  const title = groupTitle(group);
  const textWidth = Math.max(measureText(title.name, FONTS.title), measureText(title.shape, FONTS.detail));
  const plates = group.copies ? 10 : 0;
  const [width, height] = [Math.max(120, textWidth + 60) + plates, 76 + plates];
  const [length, breadth] = layout.flowsDown ? [height, width] : [width, height];
  return {
    node: group,
    plates,
    title,
    length,
    before: breadth / 2,
    after: breadth / 2,
    entry: (edge) => ({ flow: 0, cross: edge.shift ?? 0 }),
    exit: (edge) => ({ flow: length, cross: edge.shift ?? 0 }),
  };
}

function openBox(group, edges, layout) {
  const items = new Map(); // what gets a place: children, and ports for whatever is outside
  for (const child of group.children) {
    const box = boxFor(child, edges, layout);
    items.set(child.id, { box, length: box.length, before: box.before, after: box.after });
  }
  const locals = localCables(group, edges, items);
  const ranks = rankItems([...items.values()], locals, group);
  addLanes(ranks, locals);
  orderRanks(ranks, locals);
  placeAcross(ranks, locals);
  const length = placeAlong(ranks, locals, layout.flowsDown);
  layout.locals.set(group, locals);
  return finishBox(group, items, ranks, locals, length, layout);
}

/** The part of each cable that runs inside this group, from one item to another. */
function localCables(group, edges, items) {
  const port = (side, node, edge) => {
    const key = portKey(side, node, edge);
    if (!items.has(key)) items.set(key, { port: side, length: 0, before: 0, after: 0 });
    return items.get(key);
  };
  const locals = new Map();
  for (const edge of edges) {
    const [from, to] = [childHolding(group, edge.tail), childHolding(group, edge.head)];
    if (!from && !to) continue;
    if (from === to && edge.from !== edge.to) continue;
    if (from === to && from !== edge.from) continue;
    locals.set(edge, {
      edge,
      from: from ? items.get(from.id) : port("in", edge.tail, edge),
      to: to ? items.get(to.id) : port("out", edge.head, edge),
      lanes: [],
    });
  }
  for (const local of locals.values()) {
    if (local.from !== local.to) continue;
    local.loop = true;
    local.from.before += SPACE.loop;
    local.from.loops = true;
  }
  return locals;
}

/** Edges from the same place share a port, but the two directions of a two-way cable don't. */
const portKey = (side, node, edge) => `${side} ${node.id} ${edge.shift ?? 0}`;

/** The child of a group that is the node or has it inside, or null. */
function childHolding(group, node) {
  while (node && node.parent !== group) node = node.parent;
  return node;
}

/** Give every item a rank. */
function rankItems(items, locals, group) {
  const forward = [...locals.values()].filter((local) => !local.loop);
  const first = items.some((item) => item.port === "in") ? 1 : 0;
  items.forEach((item) => (item.rank = item.port ? 0 : first));
  for (let changed = true; changed; ) {
    changed = false;
    for (const { from, to } of forward) {
      if (to.rank > from.rank) continue;
      to.rank = from.rank + 1;
      changed = true;
    }
  }
  // Whoever hears nobody moves up to just before its first listener. Ports out go last.
  const inside = items.filter((item) => !item.port);
  if (group.copies > 3 && !forward.some((local) => !local.from.port && !local.to.port)) {
    fillGrid(inside);
  }
  for (const item of inside) {
    if (forward.some((local) => local.to === item)) continue;
    const listeners = forward.filter((local) => local.from === item && !local.to.port).map((local) => local.to.rank);
    if (listeners.length) item.rank = Math.min(...listeners) - 1;
  }
  const last = Math.max(...inside.map((item) => item.rank)) + 1;
  for (const item of items) if (item.port === "out") item.rank = last;

  const ranks = Array.from({ length: Math.max(...items.map((item) => item.rank)) + 1 }, () => []);
  items.forEach((item) => ranks[item.rank].push(item));
  return ranks;
}

/** Copies that don't talk to each other don't need an order, so they can fill a square. */
function fillGrid(items) {
  const rows = Math.ceil(items.length / Math.round(Math.sqrt(items.length)));
  items.forEach((item, index) => (item.rank += Math.floor(index / rows)));
}

/** Give each cable a lane in every rank it passes. */
function addLanes(ranks, locals) {
  for (const local of locals.values()) {
    if (local.loop) continue;
    for (let rank = local.from.rank + 1; rank < local.to.rank; rank++) {
      const lane = { lane: true, rank, length: 0, before: 0, after: 0 };
      ranks[rank].push(lane);
      local.lanes.push(lane);
    }
  }
}

/** Each step of each forward cable, from one rank to the next. */
function stepsOf(locals) {
  return [...locals.values()]
    .filter((local) => !local.loop)
    .flatMap((local) => {
      const stops = [local.from, ...local.lanes, local.to];
      return stops.slice(1).map((to, index) => ({ from: stops[index], to, edge: local.edge }));
    });
}

/** Reorder the ranks until few cables cross: again and again, put each item near its neighbors. */
function orderRanks(ranks, locals) {
  const steps = stepsOf(locals);
  const number = () => ranks.forEach((rank) => rank.forEach((item, index) => (item.order = index)));
  number();
  let best = { crossings: countCrossings(steps), orders: ranks.map((rank) => [...rank]) };
  for (let round = 0; round < 10 && best.crossings > 0; round++) {
    const down = round % 2 === 0;
    for (const rank of down ? ranks : [...ranks].reverse()) {
      for (const item of rank) {
        const near = steps.flatMap(({ from, to }) => (down ? (to === item ? [from.order] : []) : from === item ? [to.order] : []));
        item.wanted = near.length ? near.reduce((sum, order) => sum + order, 0) / near.length : item.order;
      }
      rank.sort((one, other) => one.wanted - other.wanted || one.order - other.order);
      rank.forEach((item, index) => (item.order = index));
    }
    const crossings = countCrossings(steps);
    if (crossings < best.crossings) best = { crossings, orders: ranks.map((rank) => [...rank]) };
  }
  best.orders.forEach((order, index) => ranks[index].splice(0, order.length, ...order));
  number();
}

function countCrossings(steps) {
  let crossings = 0;
  for (const one of steps) {
    for (const other of steps) {
      if (one.from.rank !== other.from.rank) continue;
      if (one.from.order < other.from.order && one.to.order > other.to.order) crossings++;
    }
  }
  return crossings;
}

/** Set every item's cross position, as straight in line with its neighbors as the order allows. */
function placeAcross(ranks, locals) {
  const steps = stepsOf(locals);
  const pulls = new Map(ranks.flat().map((item) => [item, []]));
  for (const { from, to, edge } of steps) {
    const strength = from.lane && to.lane ? 8 : from.lane || to.lane ? 2 : 1;
    const start = from.box ? from.box.exit(edge).cross : 0;
    const end = to.box ? to.box.entry(edge).cross : 0;
    pulls.get(to).push({ other: from, shift: start - end, strength });
    pulls.get(from).push({ other: to, shift: end - start, strength });
  }
  const distances = ranks.map((rank) =>
    rank.slice(1).map((item, index) => rank[index].after + item.before + (item.lane && rank[index].lane ? SPACE.lanes : SPACE.nodes)),
  );
  ranks.forEach((rank, index) => {
    const start = keepApart(rank.map(() => 0), distances[index]);
    rank.forEach((item, place) => (item.cross = start[place]));
  });
  const align = (order, counts) => {
    for (const index of order) {
      const wanted = ranks[index].map((item) => {
        const near = pulls.get(item).filter(({ other }) => counts(other, item));
        if (!near.length) return item.cross;
        const total = near.reduce((sum, { strength }) => sum + strength, 0);
        return near.reduce((sum, { other, shift, strength }) => sum + strength * (other.cross + shift), 0) / total;
      });
      const placed = keepApart(wanted, distances[index]);
      ranks[index].forEach((item, place) => (item.cross = placed[place]));
    }
  };
  // Settle between both sides, starting and ending in line with whoever each item hears.
  const forward = [...ranks.keys()];
  const backward = [...forward].reverse();
  const upstream = (other, item) => other.rank < item.rank;
  align(forward, upstream);
  for (let round = 0; round < 20; round++) align(round % 2 ? forward : backward, () => true);
  align(forward, upstream);
  for (const item of ranks.flat().filter((some) => some.port && ranks[some.rank].length === 1)) {
    const [{ other, shift }] = pulls.get(item);
    item.cross = other.cross + shift;
  }
}

/** The positions closest to the wanted ones that keep their order and at least these distances. */
function keepApart(wanted, distances) {
  const offsets = [0];
  distances.forEach((distance, index) => offsets.push(offsets[index] + distance));
  const blocks = [];
  wanted.forEach((position, index) => {
    let block = { sum: position - offsets[index], count: 1 };
    while (blocks.length && blocks.at(-1).sum / blocks.at(-1).count >= block.sum / block.count) {
      const previous = blocks.pop();
      block = { sum: previous.sum + block.sum, count: previous.count + block.count };
    }
    blocks.push(block);
  });
  return blocks.flatMap(({ sum, count }) => Array(count).fill(sum / count)).map((position, index) => position + offsets[index]);
}

/** Set every item's flow position, leaving room for the labels between ranks. Returns the length. */
function placeAlong(ranks, locals, flowsDown) {
  let flow = 0;
  ranks.forEach((rank, index) => {
    const length = Math.max(...rank.map((item) => item.length));
    for (const item of rank) {
      item.rankStart = flow;
      item.rankEnd = flow + length;
      item.flow = flow + (length - item.length) / 2;
    }
    if (index === ranks.length - 1) return;
    const onlyPorts = [rank, ranks[index + 1]].some((some) => some.every((item) => item.port || item.lane));
    flow += length + (onlyPorts ? SPACE.port : Math.max(SPACE.ranks, labelRoom(index, locals, flowsDown)));
  });
  return ranks.at(-1)[0].rankEnd;
}

function labelRoom(rank, locals, flowsDown) {
  const sizes = [...locals.values()]
    .filter(({ from, to, lanes }) => from.rank === rank && to.rank === rank + 1 && !lanes.length)
    .map(({ edge }) => {
      if (edge.shift !== undefined && edge.shift !== 0) return flowsDown ? 104 : 124;
      return flowsDown
        ? edge.label.length * LINE_HEIGHT + 50
        : Math.max(0, ...edge.label.map((line) => measureText(line, FONTS.detail))) + 26;
    });
  return Math.max(0, ...sizes);
}

/** Wrap up a group: lanes for loops, a header, and an inset all around. */
function finishBox(group, items, ranks, locals, length, layout) {
  const all = ranks.flat();
  const lowest = Math.max(...all.map((item) => item.cross + item.after));
  const highest = Math.min(...all.map((item) => item.cross - item.before));
  for (const local of locals.values()) {
    if (local.loop) local.returnLane = local.from.cross - local.from.box.before - SPACE.loop * 0.65;
  }

  const isRoot = !group.parent;
  const inset = isRoot ? 0 : SPACE.inset;
  const header = isRoot ? 0 : SPACE.header;
  const titleWidth = isRoot ? 0 : measureText(titleText(group), FONTS.title) + 58;
  const { flowsDown } = layout;
  const start = inset + (flowsDown ? header : 0);
  const middle = [...items.values()].find((item) => item.port)?.cross ?? (lowest + highest) / 2;
  let before = middle - highest + inset + (flowsDown ? 0 : header);
  let after = lowest - middle + inset;
  let total = length + start + inset;
  if (flowsDown) {
    const missing = Math.max(0, titleWidth - before - after);
    before += missing / 2;
    after += missing / 2;
  } else {
    total = Math.max(total, titleWidth);
  }
  const ports = new Map([...items].filter(([, item]) => item.port).map(([key, item]) => [key, item.cross - middle]));
  return {
    node: group,
    length: total,
    before,
    after,
    ranks,
    contentFlow: start + (total - length - start - inset) / 2,
    contentCross: -middle,
    entry: (edge) => ({ flow: 0, cross: ports.get(portKey("in", edge.tail, edge)) }),
    exit: (edge) => ({ flow: total, cross: ports.get(portKey("out", edge.head, edge)) }),
  };
}

function titleText(group) {
  const { name, shape } = groupTitle(group);
  return `${name}  ${shape}`;
}

/** Turn positions inside groups into positions on the page. */
function settle(box, flow, cross, layout) {
  Object.assign(box, { flow, cross });
  layout.boxes.set(box.node, box);
  if (!box.ranks) return;
  const [startFlow, startCross] = [flow + box.contentFlow, cross + box.contentCross];
  for (const item of box.ranks.flat()) {
    item.rankStart += startFlow;
    item.rankEnd += startFlow;
    item.cross += startCross;
    if (item.box) settle(item.box, startFlow + item.flow, item.cross, layout);
  }
  for (const local of layout.locals.get(box.node).values()) {
    if (local.returnLane !== undefined) local.returnLane += startCross;
  }
}

/** A box as {x, y, width, height} on the page. */
function pageRect(box, layout) {
  const [flow, cross, length, breadth] = [box.flow, box.cross - box.before, box.length, box.before + box.after];
  return layout.flowsDown
    ? { x: cross, y: flow, width: breadth, height: length }
    : { x: flow, y: cross, width: length, height: breadth };
}

/** Where a layer's drawing goes: its corner on the page. */
function artCorner(box, layout) {
  const middle = box.flow + box.length / 2;
  return layout.flowsDown
    ? [box.cross - box.art.width / 2, middle - box.art.height / 2]
    : [middle - box.art.width / 2, box.cross - box.art.height / 2];
}

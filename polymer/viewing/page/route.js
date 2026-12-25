// The path of each cable, from where it leaves its source to where it enters its target.

/** Points on the page: {x, y, kind}, where kind is "end", "port", "lane" or "corner". */
function routeEdge(edge, layout) {
  const points = [];
  const add = (flow, cross, kind) => points.push({ flow, cross, kind });
  const { boxes, locals } = layout;
  const shared = sharedGroup(edge.tail, edge.head);

  const start = boxes.get(edge.tail);
  const exit = start.exit(edge);
  add(start.flow + exit.flow, start.cross + exit.cross, "end");
  for (let node = edge.tail; node.parent !== shared; node = node.parent) {
    addLanePoints(locals.get(node.parent).get(edge), add);
    const box = boxes.get(node.parent);
    add(box.flow + box.length, box.cross + box.exit(edge).cross, "port");
  }

  const arrival = [];
  for (let node = edge.head; node.parent !== shared; node = node.parent) arrival.unshift(node.parent);
  const outermost = boxes.get(arrival[0] ?? edge.head);
  const entry = outermost.entry(edge);
  const across = locals.get(shared).get(edge);
  if (across.returnLane === undefined) addLanePoints(across, add);
  else addReturn(points.at(-1), outermost.flow + entry.flow, outermost.cross + entry.cross, across.returnLane, add);

  for (const group of arrival) {
    const box = boxes.get(group);
    add(box.flow, box.cross + box.entry(edge).cross, "port");
    addLanePoints(locals.get(group).get(edge), add);
  }
  const end = boxes.get(edge.head);
  const goal = end.entry(edge);
  add(end.flow + goal.flow, end.cross + goal.cross, "end");
  if (edge.reversed) points.reverse();
  return points.map(({ flow, cross, kind }) => (layout.flowsDown ? { x: cross, y: flow, kind } : { x: flow, y: cross, kind }));
}

/** The innermost group with both nodes inside. */
function sharedGroup(one, other) {
  const around = new Set();
  for (let node = one.parent; node; node = node.parent) around.add(node);
  let node = other.parent;
  while (!around.has(node)) node = node.parent;
  return node;
}

function addLanePoints(local, add) {
  for (const lane of local.lanes) {
    add(lane.rankStart, lane.cross, "lane");
    add(lane.rankEnd, lane.cross, "lane");
  }
}

/** Leave forward, turn, run back along the lane, and turn again to arrive from behind. */
function addReturn(from, flow, cross, lane, add) {
  const room = 22;
  add(from.flow + room, from.cross, "corner");
  add(from.flow + room, lane, "corner");
  add(flow - room, lane, "corner");
  add(flow - room, cross, "corner");
}

/** Draw a route onto a canvas path: smooth between lanes, with rounded corners on the way back. */
function traceRoute(path, points, flowsDown) {
  path.moveTo(points[0].x, points[0].y);
  points.slice(1).forEach((point, index) => {
    const before = points[index];
    const after = points[index + 2];
    if (point.kind === "corner") {
      const room = (one, other) => Math.hypot(one.x - other.x, one.y - other.y) / 2;
      path.arcTo(point.x, point.y, after.x, after.y, Math.min(10, room(before, point), room(point, after)));
    } else if (before.kind === "corner" || before.kind === point.kind && point.kind === "lane" && sameCross(before, point, flowsDown)) {
      path.lineTo(point.x, point.y);
    } else {
      const [first, second] = bend(before, point, flowsDown);
      path.bezierCurveTo(...first, ...second, point.x, point.y);
    }
  });
}

/** The same route, ending a little earlier to leave room for the arrow. */
function stopShort(points, room, angle) {
  const end = { ...points.at(-1) };
  end.x -= room * Math.cos(angle);
  end.y -= room * Math.sin(angle);
  return [...points.slice(0, -1), end];
}

/** The direction in which a route arrives. */
function arrivalAngle(edge, flowsDown) {
  const forward = flowsDown ? Math.PI / 2 : 0;
  return edge.reversed ? forward + Math.PI : forward;
}

const sameCross = (one, other, flowsDown) => (flowsDown ? one.x === other.x : one.y === other.y);

/** Control points that make a curve leave and arrive along the flow. */
function bend(from, to, flowsDown) {
  if (flowsDown) {
    const middle = (from.y + to.y) / 2;
    return [[from.x, middle], [to.x, middle]];
  }
  const middle = (from.x + to.x) / 2;
  return [[middle, from.y], [middle, to.y]];
}

/** The same route as short straight pieces, for finding what is under the pointer. */
function flattenRoute(points, flowsDown) {
  const flat = [[points[0].x, points[0].y]];
  points.slice(1).forEach((point, index) => {
    const before = points[index];
    if (point.kind === "corner" || before.kind === "corner") {
      flat.push([point.x, point.y]);
      return;
    }
    const [first, second] = bend(before, point, flowsDown);
    for (let step = 1; step <= 12; step++) {
      const t = step / 12;
      const mix = (axis, start, end) =>
        (1 - t) ** 3 * start + 3 * (1 - t) ** 2 * t * first[axis] + 3 * (1 - t) * t ** 2 * second[axis] + t ** 3 * end;
      flat.push([mix(0, before.x, point.x), mix(1, before.y, point.y)]);
    }
  });
  return flat;
}

/** Where to put a cable's symbol: on its longest stretch outside the ports.
 *  That's in the middle, except for two-way cables, whose symbols would cover each other. */
function routeMiddle(points, edge) {
  const share = edge.shift ? (edge.reversed ? 0.3 : 0.34) : 0.5;
  let best = { length: -1 };
  points.slice(1).forEach((point, index) => {
    const before = points[index];
    const length = Math.hypot(point.x - before.x, point.y - before.y);
    const between = (axis) => before[axis] + (point[axis] - before[axis]) * share;
    if (length > best.length) best = { length, x: between("x"), y: between("y") };
  });
  return best;
}

function distanceToRoute(flat, x, y) {
  let nearest = Infinity;
  for (let index = 1; index < flat.length; index++) {
    const [[x1, y1], [x2, y2]] = [flat[index - 1], flat[index]];
    const [dx, dy] = [x2 - x1, y2 - y1];
    const along = Math.max(0, Math.min(1, ((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy || 1)));
    nearest = Math.min(nearest, Math.hypot(x - x1 - along * dx, y - y1 - along * dy));
  }
  return nearest;
}

// The cables you can see, given what is folded.
//
// Every link joins two layers. If a layer is hidden inside a folded group, the group stands in for it.
// Links that end up between the same two things are drawn as one edge.

function visibleEdges(network) {
  const edges = new Map();
  for (const link of network.links) {
    for (const { from, to, wires } of link.pairs) {
      const [start, end] = [standIn(from), standIn(to)];
      if (start === end && start.kind === "group") continue;
      const key = `${start.id}>${end.id}${link.next ? " next" : ""}`;
      if (!edges.has(key)) edges.set(key, { id: key, from: start, to: end, next: link.next, links: new Set(), wires: 0 });
      const edge = edges.get(key);
      edge.links.add(link);
      edge.wires += wires;
    }
  }
  for (const edge of edges.values()) {
    edge.links = [...edge.links];
    edge.sign = signOf(edge.links);
    edge.setsWeights = edge.links.every((link) => link.setsWeights);
    edge.label = edgeLabel(edge.links);
  }
  const found = [...edges.values()];
  separateTwins(found);
  return found;
}

/** Edges that join the same two things run side by side: each gets a shift away from the middle. */
function separateTwins(edges) {
  const between = new Map();
  for (const edge of edges) {
    if (edge.from === edge.to) continue;
    const key = [edge.from.id, edge.to.id].sort().join(" ");
    if (!between.has(key)) between.set(key, []);
    between.get(key).push(edge);
  }
  for (const twins of between.values()) {
    twins.forEach((edge, index) => (edge.shift = (index - (twins.length - 1) / 2) * 13));
  }
}

/** The outermost folded group around a layer, or the layer itself. */
function standIn(layer) {
  let shown = layer;
  for (let node = layer.parent; node; node = node.parent) if (!node.open) shown = node;
  return shown;
}

/** 1 if every weight is known and positive, -1 if every weight is known and negative, otherwise 0. */
function signOf(links) {
  const values = links.flatMap((link) => link.weights.values ?? [0]);
  if (values.every((value) => value > 0)) return 1;
  if (values.every((value) => value < 0)) return -1;
  return 0;
}

/** The rules of a single link, one per line. Several links get no label. */
function edgeLabel(links) {
  if (links.length !== 1) return [];
  return ruleTexts(links[0]).flatMap((text) => text.replace(/ (?=by|pad|from)/, "\n").split("\n"));
}

/** One text per axis, with repeats counted: "slide 3 pad 1 ×2". */
function ruleTexts(link) {
  const counted = new Map();
  for (const { rule } of link.axes) counted.set(rule.text, (counted.get(rule.text) ?? 0) + 1);
  return [...counted].map(([text, times]) => (times > 1 ? `${text} ×${times}` : text));
}

/** The rule that says most about a link, for its symbol. */
function mainRule(link) {
  const kinds = link.axes.map((axis) => axis.rule.kind);
  return ["listed", "ring", "slide", "pick", "full", "each", "every", "copy"].find((kind) => kinds.includes(kind));
}

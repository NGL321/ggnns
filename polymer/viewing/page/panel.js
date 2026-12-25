// The text beside the drawing: what is selected, and what it stands for.

const number = (value) => value.toLocaleString("en", { maximumFractionDigits: 1 });
const plural = (count, word) => `${number(count)} ${word}${count === 1 ? "" : "s"}`;

/** Make an element. Text goes in as text, never as HTML. */
function make(tag, properties = {}, ...children) {
  const element = Object.assign(document.createElement(tag), properties);
  element.append(...children.filter((child) => child !== null));
  return element;
}

class Panel {
  /** `act` has {toggle(node), select(selection)}. */
  constructor(element, act) {
    this.element = element;
    this.act = act;
  }

  show(scene) {
    const { selection } = scene;
    let content;
    if (!selection) content = this.overview(scene);
    else if (selection.edge) content = this.edge(selection.edge, scene);
    else if (selection.sender !== undefined && scene.view === "matrix") content = this.entry(selection, scene);
    else if (selection.position !== undefined) content = this.neuron(selection.position, scene);
    else content = this.node(selection.node, scene);
    this.element.replaceChildren(...content.filter(Boolean));
    this.element.scrollTop = 0;
  }

  // ---------------------------------------------------------------- the whole network

  overview({ network, layout, edges, view }) {
    const { neurons, wires, learned } = network.counts;
    if (view === "matrix") return this.matrixOverview(network);
    const closed = [...layout.boxes.values()].filter((box) => !box.ranks);
    const sheets = closed.filter((box) => box.node.open);
    const boxes = closed.length - sheets.length;
    const unrolled = sheets.reduce((sum, box) => sum + box.node.count, 0);
    const cables = edges.filter((edge) => !edge.drawn).length;
    const examples = edges.some((edge) => edge.drawn && !edge.drawn.complete);
    const drawn = [
      boxes ? plural(boxes, "box").replace("boxs", "boxes") : null,
      unrolled ? plural(unrolled, "neuron") : null,
      cables ? plural(cables, "cable") : null,
      edges.length > cables ? plural(edges.reduce((sum, edge) => sum + (edge.drawn?.count ?? 0), 0), "wire") : null,
    ].filter(Boolean);
    return [
      make("h2", {}, network.name),
      facts([
        ["Drawn now", drawn.join(", ")],
        ["Standing for", `${plural(neurons, "neuron")}, ${plural(wires, "wire")}`],
        ["Learned weights", number(learned)],
        ...network.recursions.map((text) => ["Contains itself", text]),
      ]),
      make("p", {}, "Tap anything for details. Tap it again to unroll it, and tap its frame or name to fold it back."),
      examples
        ? make("p", {}, "Zoom in for single neurons. Where a cable has too many wires to draw, you see one listener's wires as an example. Tap any neuron to see its own.")
        : null,
      legend(network),
      make("details", {}, make("summary", {}, "The network as text"), make("pre", { tabIndex: 0 }, network.text)),
    ];
  }

  matrixOverview(network) {
    const { neurons, wires } = network.counts;
    const filled = (100 * wires) / neurons ** 2;
    return [
      make("h2", {}, network.name),
      facts([
        ["Matrix", `${number(neurons)} × ${number(neurons)}`],
        ["Wires", `${number(wires)}, ${filled < 0.1 ? "under 0.1" : number(filled)}% of all entries`],
      ]),
      make("p", {}, "A row is what a neuron hears, and a column is who hears it. Stronger colors are larger weights."),
      make("p", {}, "A dashed square on the diagonal is an open block. Its own wires are inside the square, and whatever crosses its boundary is outside."),
      legend(network),
    ];
  }

  /** One entry of the matrix. */
  entry({ position, sender }, { network, around }) {
    const wires = around.hears.filter((wire) => wire.sender === sender);
    const terms = wires.map(({ link, number, weight }) => weight ?? weightName(network, link, number));
    const rows = [["Weight", wires.length ? addTerms(terms) : "0, no wire"]];
    if (wires.length) rows.push(["Arrives", [...new Set(wires.map(({ link }) => (link.next ? "in the next step" : "within the same step")))].join(" and ")]);
    const shared = wires.map(({ link }) => link.wires / link.weights.count).filter((uses) => uses > 1);
    if (shared.length) rows.push(["Shared", `by ${number(shared[0])} wires${onAverage(shared[0])}`]);
    const go = (text, at) =>
      make("li", {}, make("button", { className: "row", onclick: () => this.act.select({ node: network.layerOf(at), position: at }) }, make("span", {}, text), make("span", { className: "quiet" }, network.neuronName(at))));
    return [
      make("h2", {}, `${network.neuronName(sender)} → ${network.neuronName(position)}`),
      facts(rows),
      make("ul", { style: "margin-top: 14px" }, go("Row: listener", position), go("Column: sender", sender)),
      ...wires.map(({ link }) => this.link(link, false)),
    ];
  }

  // ---------------------------------------------------------------- groups and layers

  node(node, scene) {
    const isGroup = node.kind === "group";
    const rows = [["Neurons", number(node.count)]];
    if (isGroup) {
      rows.unshift(["Shape", node.shape]);
      if (node.copies) rows.push(["Copies", node.shared ? `${node.copies}, with one shared set of weights` : `${node.copies}, each with its own weights`]);
    } else {
      if (node.size.length > 1) rows.unshift(["Size", sizeText(node.size)]);
      rows.push(["Response", node.response]);
      if (node.push) rows.push(["Push", pushText(node)]);
      if (node.monomers) rows.push(["Monomers", node.note || tally(node.monomers)]);
    }
    const verb = node.open ? "Fold up" : isGroup ? "Unfold" : "Unroll into neurons";
    const button = make("button", { className: "primary", onclick: () => this.act.toggle(node) }, verb);
    return [
      make("h2", {}, isGroup ? groupTitle(node).name : node.name),
      facts(rows),
      button,
      this.cableList("Hears", scene.edges.filter(({ from, to }) => isInside(to, node) && (to === node || !isInside(from, node))), (edge) => edge.from),
      this.cableList("Heard by", scene.edges.filter(({ from, to }) => isInside(from, node) && (from === node || !isInside(to, node))), (edge) => edge.to),
    ];
  }

  cableList(title, edges, partner) {
    if (!edges.length) return null;
    const items = edges.map((edge) =>
      make(
        "li",
        {},
        make(
          "button",
          { className: "row", onclick: () => this.act.select({ edge }) },
          make("span", {}, nodeName(partner(edge)) + (edge.next ? " (next step)" : "")),
          make("span", { className: "quiet" }, plural(edge.wires, "wire")),
        ),
      ),
    );
    return make("section", {}, make("h3", {}, title), make("ul", {}, ...items));
  }

  // ---------------------------------------------------------------- cables

  edge(edge) {
    const { links } = edge;
    return [
      make("h2", {}, `${nodeName(edge.from)} → ${nodeName(edge.to)}`),
      facts([
        ["Wires", number(edge.wires)],
        ["Arrives", edge.next ? "in the next step" : "within the same step"],
      ]),
      ...links.slice(0, 6).map((link) => this.link(link, links.length > 1)),
      links.length > 6 ? make("p", { className: "quiet" }, `and ${links.length - 6} more cables inside`) : null,
    ];
  }

  link(link, named) {
    const { weights, pairs } = link;
    const listeners = link.axes.reduce((product, axis) => product * axis.listeners, 1);
    const uses = link.wires / weights.count;
    const kind = weights.fixed ? "fixed" : "learned";
    const sharing =
      uses === 1
        ? `${plural(weights.count, `${kind} weight`)}, one per wire`
        : `${plural(weights.count, `${kind} weight`)}, used ${number(uses)} times${weights.count > 1 ? " each" : ""}${onAverage(uses)}`;
    const value = weights.values?.length === 1 ? `, value ${weights.values[0]}` : "";
    const wiresEach = link.wires / listeners;
    return make(
      "section",
      {},
      named ? make("h3", {}, `${pairs[0].from.label} → ${pairs[0].to.label}`) : null,
      make("ul", { className: "rules" }, ...ruleLines(link).map(([text, meaning]) => make("li", {}, make("b", {}, text), meaning))),
      make("p", {}, `${plural(wiresEach, "wire")} per listener${onAverage(wiresEach)}. ${sharing}${value}.`),
      link.setsWeights ? make("p", {}, "These senders don't add to the signal. Their values are the weights of another cable.") : null,
    );
  }

  // ---------------------------------------------------------------- neurons

  neuron(position, { network, around }) {
    const layer = network.layerOf(position);
    const place = position - layer.first;
    const rows = [
      ["Response", layer.response],
      ["Hears", plural(around.hears.length, "wire")],
      ["Heard through", plural(around.heardBy.length, "wire")],
    ];
    if (layer.monomers) rows.unshift(["Monomer", layer.monomers[place]]);
    return [
      make("h2", {}, network.neuronName(position)),
      facts(rows),
      this.wireList("Hears", around.hears, "sender", network),
      this.wireList("Heard by", around.heardBy, "listener", network),
    ];
  }

  wireList(title, wires, end, network) {
    if (!wires.length) return null;
    const most = 12;
    const items = wires.slice(0, most).map((wire) => {
      const weight = wire.weight === null ? "learned" : String(wire.weight);
      const color = !wire.weight ? "quiet" : wire.weight > 0 ? "positive" : "negative";
      const position = wire[end];
      return make(
        "li",
        {},
        make(
          "button",
          { className: "row", onclick: () => this.act.select({ node: network.layerOf(position), position }) },
          make("span", {}, network.neuronName(position) + (wire.link.next ? " (next step)" : "")),
          make("span", { className: color }, weight),
        ),
      );
    });
    const rest = wires.length - most;
    return make(
      "section",
      {},
      make("h3", {}, title),
      make("ul", {}, ...items),
      rest > 0 ? make("p", { className: "quiet" }, `and ${number(rest)} more`) : null,
    );
  }
}

/** Neurons at the edge of a sliding window hear fewer, so some counts are averages. */
const onAverage = (value) => (Number.isInteger(value) ? "" : " on average");

function facts(rows) {
  return make("dl", {}, ...rows.flatMap(([name, value]) => [make("dt", {}, name), make("dd", {}, value)]));
}

function isInside(node, group) {
  while (node && node !== group) node = node.parent;
  return Boolean(node);
}

function nodeName(node) {
  return node.kind === "group" ? groupTitle(node).name : node.name;
}

function pushText({ push, count, size }) {
  if (push.fixed) return push.values ? `fixed at ${push.values[0]}` : "fixed";
  if (push.count === count) return `learned, ${number(count)}`;
  return `learned, ${number(push.count)}: one per ${size.length > 2 ? "channel" : "row"}`;
}

/** ["relay", "mixer", "relay"] becomes "2 relay, 1 mixer". */
function tally(names) {
  const counts = new Map();
  for (const name of names) counts.set(name, (counts.get(name) ?? 0) + 1);
  return [...counts].map(([name, count]) => `${number(count)} ${name}`).join(", ");
}

/** Each axis in words, as [rule, what it means]. Equal axes are taken together. */
function ruleLines(link) {
  const lines = new Map();
  for (const { rule, senders, listeners } of link.axes) {
    const key = `${rule.text} ${senders} ${listeners}`;
    const line = lines.get(key) ?? { rule, senders, listeners, times: 0 };
    line.times++;
    lines.set(key, line);
  }
  return [...lines.values()].map(({ rule, senders, listeners, times }) => [
    rule.text + (times > 1 ? ` ×${times}` : ""),
    ` ${RULE_MEANINGS[rule.kind](rule)} (${number(senders)} → ${number(listeners)})`,
  ]);
}

const RULE_MEANINGS = {
  full: () => "everyone hears everyone, each wire with its own weight",
  every: () => "everyone hears everyone, all with the same weight",
  each: () => "one to one, each pair with its own weight",
  copy: () => "one to one, all with the same weight",
  slide: ({ width, stride }) =>
    width === 1
      ? `hears one place, ${stride} apart`
      : `hears a window of ${width} neighbors that moves ${stride} at a time, always with the same weights`,
  ring: ({ width }) => `hears the ${width} neurons around it, always with the same weights, on a row whose ends are joined`,
  pick: ({ stride }) => `hears one place, ${stride} apart`,
  listed: () => "no pattern, so the wires are listed one by one",
};

function legend(network) {
  const known = network.links.filter((link) => link.weights.values);
  const has = (link, sign) => link.weights.values.some((value) => value * sign > 0);
  const items = [
    known.some((link) => has(link, 1)) ? ["line positive", "excites"] : null,
    known.some((link) => has(link, -1)) ? ["line negative", "inhibits"] : null,
    known.some((link) => has(link, 1) && has(link, -1)) ? ["line", "some of both"] : null,
    known.length < network.links.length ? ["line", "learned"] : null,
    network.links.some((link) => link.next) ? ["line next", "arrives in the next step"] : null,
    network.links.some((link) => link.setsWeights) ? ["line switch", "sets weights"] : null,
    ...["keeper", "switch", "turner"].map((monomer) =>
      network.layers.some((layer) => layer.monomers?.some((name) => monomerColor(name) === monomer)) ? [`dot ${monomer}`, monomer] : null,
    ),
  ];
  return make(
    "ul",
    { className: "legend" },
    ...items.filter(Boolean).map(([className, text]) => make("li", {}, make("i", { className }), text)),
  );
}

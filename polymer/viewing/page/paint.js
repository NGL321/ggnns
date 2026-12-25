// Draws a scene: {network, layout, edges, selection, around}.

class Painter {
  constructor(canvas) {
    this.canvas = canvas;
    this.context = canvas.getContext("2d");
    this.readColors();
  }

  /** Canvas needs actual colors, so look up what the styles come to. */
  readColors() {
    const probe = document.createElement("i");
    this.canvas.parentElement.append(probe);
    this.colors = {};
    for (const name of ["bg", "ink", "pane", "soft", "mute", "positive", "negative", "keeper", "switch", "turner"]) {
      probe.style.color = `var(--${name})`;
      this.colors[name] = getComputedStyle(probe).color;
    }
    probe.remove();
  }

  resize() {
    const { width, height } = this.canvas.getBoundingClientRect();
    this.density = Math.min(2, devicePixelRatio || 1);
    this.canvas.width = Math.round(width * this.density);
    this.canvas.height = Math.round(height * this.density);
    this.screen = { width, height };
  }

  draw(scene, camera) {
    const { context, density, colors } = this;
    context.setTransform(density, 0, 0, density, 0, 0);
    context.fillStyle = colors.bg;
    context.fillRect(0, 0, this.screen.width, this.screen.height);
    context.setTransform(density * camera.scale, 0, 0, density * camera.scale, density * camera.x, density * camera.y);
    Object.assign(this, { scene, scale: camera.scale });
    const [left, top] = camera.toPage(0, 0);
    const [right, bottom] = camera.toPage(this.screen.width, this.screen.height);
    this.view = { left, top, right, bottom };

    const boxes = [...scene.layout.boxes.values()].filter((box) => box.node.parent);
    const open = boxes.filter((box) => box.ranks);
    const closed = boxes.filter((box) => !box.ranks);
    open.forEach((box) => this.drawFrame(box));
    closed.filter((box) => box.node.open).forEach((box) => this.drawSheetBack(box));
    scene.edges.forEach((edge) => this.drawEdge(edge));
    if (scene.around) this.drawWiresAround(scene.around);
    this.labels = [];
    closed.forEach((box) => (box.node.kind === "group" ? this.drawCard(box) : this.drawLayer(box)));
    scene.edges.forEach((edge) => this.drawEdgeLabel(edge));
  }

  // ---------------------------------------------------------------- groups

  /** An open group: a frame with its name on top. */
  drawFrame(box) {
    const { context, colors, scene } = this;
    const { x, y, width, height } = pageRect(box, scene.layout);
    this.roundRect(x, y, width, height, 16);
    context.globalAlpha = 0.55;
    context.fillStyle = colors.soft;
    context.fill();
    context.globalAlpha = 1;
    this.outline(box.node, colors.mute, 1.2, [7, 5]);
    const { name, shape } = groupTitle(box.node);
    const room = (width - 20) / (measureText(titleText(box.node), FONTS.title) + 30);
    const zoom = Math.min(Math.max(1, Math.min(1.5, 0.75 / this.scale)), room);
    context.save();
    context.translate(x + 10, y + 10);
    context.scale(zoom, zoom);
    this.drawSign(9, 10, false);
    this.text(name, 25, 16, FONTS.title, colors.ink);
    this.text(shape, 25 + measureText(name, FONTS.title) + 9, 16, FONTS.detail, colors.mute);
    context.restore();
  }

  /** A folded group: a card, with more cards behind it if it stands for several copies. */
  drawCard(box) {
    const { context, colors, scene } = this;
    const { x, y, width, height } = pageRect(box, scene.layout);
    const { plates, title } = box;
    for (const shift of plates ? [plates, plates / 2, 0] : [0]) {
      this.roundRect(x + shift, y + plates - shift, width - plates, height - plates, 12);
      context.fillStyle = colors.pane;
      context.fill();
      this.outline(box.node, colors.ink, 1.6);
    }
    this.drawSign(x + 22, y + plates + 27, true);
    this.text(title.name, x + 40, y + plates + 33, FONTS.title, colors.ink);
    this.text(title.shape, x + 40, y + plates + 55, FONTS.detail, colors.mute);
  }

  /** A plus on whatever can be unfolded, a minus on whatever can be folded. */
  drawSign(x, y, plus) {
    const { context, colors } = this;
    context.beginPath();
    context.arc(x, y, 8, 0, 2 * Math.PI);
    context.fillStyle = colors.ink;
    context.fill();
    context.beginPath();
    context.moveTo(x - 4, y);
    context.lineTo(x + 4, y);
    if (plus) {
      context.moveTo(x, y - 4);
      context.lineTo(x, y + 4);
    }
    context.strokeStyle = colors.pane;
    context.lineWidth = 1.8;
    context.stroke();
  }

  // ---------------------------------------------------------------- layers

  drawLayer(box) {
    const { context, colors, scene } = this;
    const [x, y] = artCorner(box, scene.layout);
    const { art, node } = box;
    if (node.open) this.drawSheet(box, x, y);
    else {
      context.fillStyle = this.layerColor(node);
      this.drawBlock(art, x, y, node);
    }
    this.labelLayer(box, x, y, scene.layout.flowsDown);
  }

  /** Write beside a layer. Text gets larger as you zoom out, so it stays readable for a while. */
  labelLayer({ lines, art, gap }, x, y, beside) {
    const { context, colors } = this;
    const zoom = Math.min(1.7, Math.max(1, 0.85 / this.scale));
    if (this.scale * zoom < 0.5) return;
    const width = Math.max(...lines.map((line) => measureText(line, FONTS.name))) * zoom;
    const height = lines.length * LINE_HEIGHT * zoom;
    const left = beside ? x + art.width + gap : x + (art.width - width) / 2;
    const top = beside ? y + (art.height - height) / 2 : y + art.height + gap;
    if (!this.claim(left, top, width, height)) return;
    context.save();
    context.translate(beside ? left : left + width / 2, top);
    context.scale(zoom, zoom);
    lines.forEach((line, index) => {
      const [font, color] = index ? [FONTS.detail, colors.mute] : [FONTS.name, colors.ink];
      this.text(line, 0, 14 + index * LINE_HEIGHT, font, color, beside ? "left" : "center");
    });
    context.restore();
  }

  drawBlock(art, x, y, node) {
    const { context, colors } = this;
    if (art.kind === "neuron") {
      context.beginPath();
      context.arc(x + 12, y + 12, 11, 0, 2 * Math.PI);
      context.fill();
      this.outline(node, colors.ink, 1.6);
      return;
    }
    if (art.kind === "ring") {
      const middle = art.width / 2;
      context.beginPath();
      context.arc(x + middle, y + middle, middle, 0, 2 * Math.PI);
      context.arc(x + middle, y + middle, middle - 13, 0, 2 * Math.PI, true);
      context.fill("evenodd");
      for (const radius of [middle, middle - 13]) {
        context.beginPath();
        context.arc(x + middle, y + middle, radius, 0, 2 * Math.PI);
        this.outline(node, colors.ink, 1.6);
      }
      return;
    }
    if (art.kind === "bar") {
      this.roundRect(x, y, art.width, art.height, 7);
      context.fill();
      this.outline(node, colors.ink, 1.6);
      return;
    }
    const { width, height, depth } = art;
    const front = width - depth;
    const face = height - depth;
    const sides = [
      [1, [0, depth], [front, depth], [front, height], [0, height]],
      [0.72, [front, depth], [width, 0], [width, face], [front, height]],
      [0.86, [0, depth], [depth, 0], [width, 0], [front, depth]],
    ];
    for (const [strength, ...corners] of sides) {
      context.beginPath();
      corners.forEach(([dx, dy], index) => context[index ? "lineTo" : "moveTo"](x + dx, y + dy));
      context.closePath();
      context.fill();
      context.save();
      context.globalAlpha = 1 - strength;
      context.fillStyle = colors.ink;
      context.fill();
      context.restore();
      context.lineJoin = "round";
      this.outline(node, colors.ink, 1.4);
    }
  }

  /** The color of the monomer that most of a layer's neurons are, if it has one. */
  layerColor(layer) {
    const counts = {};
    for (const name of layer.monomers ?? []) {
      const color = monomerColor(name);
      if (color) counts[color] = (counts[color] ?? 0) + 1;
    }
    const [color, count] = Object.entries(counts).sort((one, other) => other[1] - one[1])[0] ?? [];
    return count > layer.count / 2 ? this.colors[color] : this.colors.pane;
  }

  /** The backing of a layer that is unrolled into neurons. It goes under the wires. */
  drawSheetBack({ art, node, ...box }) {
    const { context, colors, scene } = this;
    const [x, y] = artCorner({ art, ...box }, scene.layout);
    const pad = SPACE.sheet;
    const corner = node.round ? art.width / 2 + pad : 10;
    this.roundRect(x - pad, y - pad, art.width + 2 * pad, art.height + 2 * pad, corner);
    context.globalAlpha = 0.5;
    context.fillStyle = colors.pane;
    context.fill();
    context.globalAlpha = 1;
    this.outline(node, colors.mute, 1);
  }

  /** The neurons of a layer. If they are too small to see, each tile is drawn as one. */
  drawSheet({ art, node }, x, y) {
    const { context, colors, view, scale } = this;
    const pixels = art.pitch * scale;
    if (node.round) {
      for (const place of everyone(node.count)) {
        const [dx, dy] = art.position(place);
        this.drawNeuron(node, place, x + dx, y + dy, art.pitch, pixels);
      }
      return;
    }
    const range = (low, high, count) => [
      Math.max(0, Math.floor(low / art.pitch)),
      Math.min(count, Math.ceil(high / art.pitch)),
    ];
    for (let tile = 0; tile < art.tiles; tile++) {
      const [left, top] = art.tileCorner(tile).map((corner, axis) => corner + (axis ? y : x));
      if (left > view.right || top > view.bottom || left + art.tileWidth < view.left || top + art.tileHeight < view.top) continue;
      if (pixels < 3) {
        context.fillStyle = colors.mute;
        context.globalAlpha = 0.55;
        context.fillRect(left, top, art.tileWidth, art.tileHeight);
        context.globalAlpha = 1;
        continue;
      }
      const [firstRow, lastRow] = range(view.top - top, view.bottom - top, art.rows);
      const [firstColumn, lastColumn] = range(view.left - left, view.right - left, art.columns);
      for (let row = firstRow; row < lastRow; row++) {
        for (let column = firstColumn; column < lastColumn; column++) {
          const place = tile * art.perTile + row * art.columns + column;
          if (place < art.count) this.drawNeuron(node, place, left + (column + 0.5) * art.pitch, top + (row + 0.5) * art.pitch, art.pitch, pixels);
        }
      }
    }
  }

  drawNeuron(layer, place, x, y, pitch, pixels) {
    const { context, colors } = this;
    const color = monomerColor(layer.monomers?.[place]);
    if (pixels < 8) {
      context.fillStyle = colors[color ?? "mute"];
      context.fillRect(x - pitch * 0.36, y - pitch * 0.36, pitch * 0.72, pitch * 0.72);
      return;
    }
    const radius = neuronRadius(pitch);
    context.beginPath();
    context.arc(x, y, radius, 0, 2 * Math.PI);
    context.fillStyle = colors[color ?? "pane"];
    context.fill();
    const chosen = this.scene.selection?.position === layer.first + place;
    context.strokeStyle = colors.ink;
    context.lineWidth = chosen ? radius * 0.55 : radius * 0.16;
    context.stroke();
  }

  // ---------------------------------------------------------------- cables

  drawEdge(edge) {
    const { context, scene } = this;
    const dimmed = scene.around || (scene.selection?.edge && scene.selection.edge !== edge);
    context.save();
    context.lineCap = "round";
    if (edge.next && !(edge.drawn?.count > MOST_ARROWS)) context.setLineDash([8, 7]);
    if (edge.drawn) {
      for (const { paths, few, opacity } of edge.drawn.links) {
        this.strokeWires(paths, opacity * (dimmed ? 0.2 : 1), few ? 1.8 : 1.1);
      }
      context.setLineDash([]);
      if (!dimmed) this.strokeWires(edge.drawn.standOut, 0.75, 1.2);
      if (!edge.drawn.complete && edge.from !== edge.to) this.strokeRoute(edge, dimmed ? 0.05 : 0.16, 14);
    } else {
      this.strokeRoute(edge, dimmed ? 0.18 : 1, cableWidth(edge.wires));
      context.setLineDash([]);
      this.drawEnd(edge, dimmed ? 0.18 : 1);
    }
    context.restore();
  }

  edgeColor(edge) {
    if (edge.setsWeights) return this.colors.switch;
    if (edge.sign > 0) return this.colors.positive;
    return edge.sign < 0 ? this.colors.negative : this.colors.ink;
  }

  strokeRoute(edge, opacity, width) {
    const { context } = this;
    context.globalAlpha = opacity;
    context.strokeStyle = this.edgeColor(edge);
    context.lineWidth = this.scene.selection?.edge === edge ? width + 3 : width;
    context.stroke(edge.path);
  }

  drawEnd(edge, opacity) {
    const { x, y } = edge.route.at(-1);
    this.context.globalAlpha = opacity;
    this.drawTip(x, y, edge.angle, 5 + cableWidth(edge.wires) * 0.9, this.edgeColor(edge), edge.sign < 0);
  }

  /** Excitation ends in an arrow, inhibition in a bar. */
  drawTip(x, y, angle, size, color, bar) {
    const { context } = this;
    context.save();
    context.translate(x, y);
    context.rotate(angle);
    context.beginPath();
    if (bar) context.rect(-3.5, -size, 3.5, 2 * size);
    else {
      context.moveTo(0, 0);
      context.lineTo(-size * 1.3, -size * 0.75);
      context.lineTo(-size * 1.3, size * 0.75);
    }
    context.fillStyle = color;
    context.fill();
    context.restore();
  }

  strokeWires(paths, opacity, width) {
    const { context, colors } = this;
    context.globalAlpha = opacity;
    context.lineWidth = Math.max(width, 0.7 / this.scale);
    for (const [name, color] of [["unknown", colors.ink], ["positive", colors.positive], ["negative", colors.negative]]) {
      context.strokeStyle = color;
      context.stroke(paths[name]);
    }
    if (this.scale > 0.45) {
      const colorOf = { positive: colors.positive, negative: colors.negative, unknown: colors.ink };
      for (const { x, y, angle, color } of paths.ends) this.drawTip(x, y, angle, 6, colorOf[color], color === "negative");
    }
    context.globalAlpha = 1;
  }

  /** Write the weights on a cable with only a few wires. */
  drawWeights({ links, count }) {
    if (count > MOST_WEIGHTS || this.scale < 0.6) return;
    for (const { weight, middle } of links.flatMap(({ paths }) => paths.ends)) {
      if (weight === null) continue;
      const text = String(weight).replace("-", "−");
      const width = measureText(text, FONTS.name);
      if (!this.claim(middle.x - width / 2, middle.y - 9, width, 18)) continue;
      this.text(text, middle.x, middle.y + 5, FONTS.name, this.colors.ink, "center", true);
    }
  }

  drawWiresAround(around) {
    const { context } = this;
    for (const paths of around.paths) {
      context.save();
      if (paths.edge.next && paths.count <= MOST_ARROWS) context.setLineDash([8, 7]);
      this.strokeWires(paths, paths.count > 200 ? 0.3 : 0.9, paths.count > 200 ? 1 : 2);
      context.restore();
    }
  }

  drawEdgeLabel(edge) {
    if (this.scene.around) return;
    if (edge.drawn) return this.drawWeights(edge.drawn);
    const { x, y } = edge.middle;
    const lines = edge.setsWeights ? ["sets the weights"] : edge.label;
    const symbol = edge.links.length === 1 && !edge.setsWeights;
    const readable = this.scale * 12.5 >= 7.5;
    if (!symbol && !readable) return;
    if (symbol && this.claim(x - 17, y - 11, 34, 22)) this.drawRule(mainRule(edge.links[0]), x, y, this.edgeColor(edge));
    if (!readable) return;
    const texts = lines.length ? lines : edge.links.length > 1 ? [`${edge.links.length} cables`] : [];
    const width = Math.max(0, ...texts.map((line) => measureText(line, FONTS.detail)));
    const down = this.scene.layout.flowsDown;
    const [left, top] = symbol
      ? down
        ? [edge.from === edge.to ? x - 23 - width : x + 23, y - (texts.length * LINE_HEIGHT) / 2]
        : [x - width / 2, labelGoesAbove(edge) ? y - 13 - texts.length * LINE_HEIGHT : y + 14]
      : down
        ? [edge.from === edge.to ? x - 10 - width : x + 10, y - LINE_HEIGHT / 2]
        : [x - width / 2, labelGoesAbove(edge) ? y - 4 - LINE_HEIGHT : y + 6];
    if (!this.claim(left, top, width, texts.length * LINE_HEIGHT)) return;
    texts.forEach((line, index) =>
      this.text(line, down ? left : x, top + 13 + index * LINE_HEIGHT, FONTS.detail, this.colors.ink, down ? "left" : "center", true),
    );
  }

  /** Reserve room for a label. Returns false if something is already there. */
  claim(x, y, width, height) {
    const taken = this.labels.some(
      (other) => x < other.x + other.width && other.x < x + width && y < other.y + other.height && other.y < y + height,
    );
    if (!taken) this.labels.push({ x, y, width, height });
    return !taken;
  }

  /** A small picture of a rule: three senders, three listeners, and who hears whom. */
  drawRule(kind, x, y, color) {
    const { context, colors } = this;
    this.roundRect(x - 17, y - 11, 34, 22, 6);
    context.fillStyle = colors.bg;
    context.fill();
    context.strokeStyle = color;
    context.lineWidth = 1.2;
    context.stroke();
    const down = this.scene.layout.flowsDown;
    context.save();
    context.translate(x, y);
    context.beginPath();
    if (kind === "ring") context.arc(0, 0, 6.5, 0, 2 * Math.PI);
    for (const [from, to] of RULE_PICTURES[kind]) {
      const [start, end] = down ? [[from * 9, -6], [to * 9, 6]] : [[-10, from * 6], [10, to * 6]];
      context.moveTo(...start);
      context.lineTo(...end);
    }
    context.lineWidth = kind === "each" ? 2 : 1.3;
    context.stroke();
    context.restore();
  }

  // ---------------------------------------------------------------- tools

  /** Stroke the current path, stronger if the node is selected. */
  outline(node, color, width, dash = []) {
    const { context, colors, scene } = this;
    const chosen = scene.selection?.node === node;
    context.setLineDash(chosen ? [] : dash);
    context.strokeStyle = chosen ? colors.positive : color;
    context.lineWidth = chosen ? width + 1.8 : width;
    context.stroke();
    context.setLineDash([]);
  }

  roundRect(x, y, width, height, radius) {
    this.context.beginPath();
    this.context.roundRect(x, y, width, height, radius);
  }

  text(text, x, y, font, color, align = "left", halo = false) {
    const { context, colors } = this;
    context.font = font;
    context.textAlign = align;
    if (halo) {
      context.strokeStyle = colors.bg;
      context.lineWidth = 5;
      context.lineJoin = "round";
      context.strokeText(text, x, y);
    }
    context.fillStyle = color;
    context.fillText(text, x, y);
  }
}

const RULE_PICTURES = {
  full: [-1, 0, 1].flatMap((from) => [-1, 0, 1].map((to) => [from, to])),
  every: [-1, 0, 1].map((from) => [from, 0]),
  each: [-1, 0, 1].map((place) => [place, place]),
  copy: [-1, 0, 1].map((place) => [place, place]),
  slide: [[-1, -0.6], [0, -0.6], [0, 0.6], [1, 0.6]],
  ring: [],
  pick: [[-1, -0.6], [1, 0.6]],
  listed: [[-1, 0], [0, 1], [1, -1]],
};

/** Loops leave room above, and so does the upper one of two cables that run side by side. */
function labelGoesAbove(edge) {
  return edge.from === edge.to || edge.shift < 0;
}

/** The name of the color for a monomer such as "keeper + relay", or undefined. */
function monomerColor(name) {
  return ["turner", "switch", "keeper"].find((monomer) => name?.includes(monomer));
}

/** From 1.5 for a single wire to about 7 for a hundred million. */
function cableWidth(wires) {
  return 1.5 + 0.7 * Math.log10(wires);
}

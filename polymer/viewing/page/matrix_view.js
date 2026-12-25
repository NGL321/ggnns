// The network as its weighted adjacency matrix: rows hear, columns send.
//
// It shows the same foldings as the graph. An open group is a square on the diagonal: wires that
// stay inside the group are inside the square, and wires that cross its boundary are outside.

const GUTTER = 88; // for the names along both axes

class MatrixView {
  constructor(painter) {
    this.painter = painter;
    this.camera = new Camera({ smallest: 1e-6, largest: 6 });
    this.steps = "all";
    this.bitmap = document.createElement("canvas");
    this.moving = document.createElement("canvas");
  }

  arrange(scene) {
    if (this.entries?.network !== scene.network) this.entries = new MatrixEntries(scene.network);
    this.bands = layOutBands(scene.network);
    this.painted = null;
  }

  /** The part of the screen that isn't covered by names. */
  get area() {
    const { width, height } = this.painter.screen;
    return { left: GUTTER, top: GUTTER, width: width - GUTTER, height: height - GUTTER };
  }

  home() {
    return this.viewOf(this.all());
  }

  all() {
    return { x: 0, y: 0, width: this.bands.total, height: this.bands.total };
  }

  viewOf(rect) {
    const { left, top, width, height } = this.area;
    const folded = this.bands.leaves.some(({ node }) => !node.open);
    const { scale, x, y } = this.camera.viewOf(rect, { width, height }, { largest: folded ? 1.3 : 2.6 });
    return { scale, x: x + left, y: y + top };
  }

  rectOf(node) {
    const { start, size } = this.bands.of.get(node);
    return { x: start, y: start, width: size, height: size };
  }

  /** Whether a link's wires count, given which step is shown. */
  counts = ({ next }) => this.steps === "all" || (this.steps === "next") === next;

  // ---------------------------------------------------------------- drawing

  draw(scene, redraw) {
    const { painter, camera, bands } = this;
    const { context, density, colors, screen } = painter;
    this.scene = scene;
    Object.assign(painter, { scene, scale: 1, labels: [] });
    context.setTransform(density, 0, 0, density, 0, 0);
    context.fillStyle = colors.bg;
    context.fillRect(0, 0, screen.width, screen.height);
    const end = bands.total * camera.scale;
    const [left, top] = this.gutterEdges();

    context.save();
    context.beginPath();
    context.rect(left, top, screen.width, screen.height);
    context.clip();
    context.fillStyle = colors.pane;
    context.fillRect(camera.x, camera.y, end, end);
    bands.groups.forEach((band) => this.drawSquare(band));
    this.drawGrid();
    this.drawBlocks();
    this.drawEntries(redraw);
    this.drawNumbers();
    this.drawSelection();
    this.titles = bands.groups.map((band) => this.drawTitle(band)).filter(Boolean);
    context.strokeStyle = colors.ink;
    context.lineWidth = 1.5;
    context.strokeRect(camera.x, camera.y, end, end);
    context.restore();
    this.drawNames(left, top);
  }

  /** The names stand beside the matrix, or at the edge of the screen if the matrix reaches past it. */
  gutterEdges() {
    return [Math.max(GUTTER, this.camera.x), Math.max(GUTTER, this.camera.y)];
  }

  /** The rectangle on the screen where one band hears another. */
  cell(row, column) {
    const { scale, x, y } = this.camera;
    return { x: x + column.start * scale, y: y + row.start * scale, width: column.size * scale, height: row.size * scale };
  }

  drawSquare(band) {
    const { context, colors } = this.painter;
    const { x, y, width, height } = this.cell(band, band);
    if (width < 4) return;
    context.globalAlpha = 0.5;
    context.fillStyle = colors.soft;
    context.fillRect(x, y, width, height);
    context.globalAlpha = 1;
    context.strokeStyle = colors.mute;
    context.lineWidth = 1.2;
    context.setLineDash([6, 4]);
    context.strokeRect(x, y, width, height);
    context.setLineDash([]);
  }

  /** Lines between the bands. */
  drawGrid() {
    const { painter, camera, bands } = this;
    const { context, colors } = painter;
    const end = bands.total * camera.scale;
    context.beginPath();
    for (const { start, size } of bands.leaves) {
      if (size * camera.scale < 7) continue;
      for (const place of [start, start + size]) {
        const [x, y] = [camera.x + place * camera.scale, camera.y + place * camera.scale];
        context.moveTo(x, camera.y);
        context.lineTo(x, camera.y + end);
        context.moveTo(camera.x, y);
        context.lineTo(camera.x + end, y);
      }
    }
    context.globalAlpha = 0.28;
    context.strokeStyle = colors.mute;
    context.lineWidth = 1;
    context.stroke();
    context.globalAlpha = 1;
  }

  /** Cells that stand for more than one entry, because their row or column is folded. */
  drawBlocks() {
    const { painter, bands, scene } = this;
    const { context, colors } = painter;
    for (const band of bands.leaves) {
      if (band.node.kind !== "group") continue;
      const { x, y, width } = this.cell(band, band);
      painter.roundRect(x + width * 0.08, y + width * 0.08, width * 0.84, width * 0.84, width * 0.12);
      context.fillStyle = colors.soft;
      context.fill();
      painter.outline(band.node, colors.ink, Math.min(1.5, width / 20));
      if (width >= 26) painter.drawSign(x + width / 2, y + width / 2, true);
    }
    for (const edge of scene.edges) {
      if (!this.counts(edge) || (edge.from.open && edge.to.open)) continue;
      const { x, y, width, height } = this.cell(bands.of.get(edge.to), bands.of.get(edge.from));
      const color = painter.edgeColor(edge);
      context.globalAlpha = Math.min(width, height) < 20 ? 0.75 : 0.28; // small cells need more color to be seen
      context.fillStyle = color;
      context.fillRect(x + 1, y + 1, Math.max(1, width - 2), Math.max(1, height - 2));
      context.globalAlpha = 1;
      if (edge.next && Math.min(width, height) > 14) {
        context.setLineDash([5, 4]);
        context.strokeStyle = color;
        context.lineWidth = 1.5;
        context.strokeRect(x + 3, y + 3, width - 6, height - 6);
        context.setLineDash([]);
      }
      if (width < 44 || height < 30) continue;
      if (edge.links.length === 1) painter.drawRule(mainRule(edge.links[0]), x + width / 2, y + height / 2, color);
      else painter.text(`${edge.links.length} cables`, x + width / 2, y + height / 2 + 5, FONTS.detail, colors.ink, "center");
    }
  }

  /** The entries themselves. If they take long to paint, the last picture is moved along until the camera rests. */
  drawEntries(redraw) {
    const { painter, camera, bitmap, painted } = this;
    if (!this.bands.leaves.some(({ node }) => node.open)) return;
    const { context, density, screen, canvas } = painter;
    const now = { scale: camera.scale, x: camera.x, y: camera.y, steps: this.steps, colors: painter.colors, width: canvas.width, height: canvas.height };
    const same = painted && Object.keys(now).every((key) => now[key] === painted[key]);
    const onlyMoved = painted && ["steps", "colors", "width", "height"].every((key) => now[key] === painted[key]);
    if (!same && onlyMoved && this.cost > 25 && !this.resting) {
      const zoom = camera.scale / painted.scale;
      context.imageSmoothingEnabled = false;
      context.drawImage(bitmap, camera.x - painted.x * zoom, camera.y - painted.y * zoom, screen.width * zoom, screen.height * zoom);
      clearTimeout(this.timer);
      this.timer = setTimeout(() => {
        this.resting = true;
        redraw();
      }, 130);
      return;
    }
    this.resting = false;
    if (!same) {
      const began = performance.now();
      Object.assign(bitmap, { width: canvas.width, height: canvas.height });
      const at = { scale: camera.scale * density, x: camera.x * density, y: camera.y * density };
      this.entries.paint(bitmap, this.bands, at, this.counts, painter.colors);
      this.cost = performance.now() - began;
      this.painted = now;
    }
    context.drawImage(bitmap, 0, 0, screen.width, screen.height);
  }

  /** Write the weights into the entries, once there is room. Learned weights are called a1, a2, ... per cable. */
  drawNumbers() {
    const { painter, camera, bands, scene, area } = this;
    const step = NEURON_BAND * camera.scale;
    if (step < 32) return;
    const { colors } = painter;
    const onScreen = (band, offset, low, high) =>
      everyone(band.node.count)
        .map((place) => ({ place, middle: offset + band.start * camera.scale + (place + 0.5) * step }))
        .filter(({ middle }) => middle > low - step && middle < high + step);
    const open = bands.leaves.filter(({ node }) => node.open);
    const columns = open.flatMap((band) =>
      onScreen(band, camera.x, area.left, painter.screen.width).map(({ place, middle }) => ({ sender: band.node.first + place, middle })),
    );
    for (const band of open) {
      for (const { place, middle } of onScreen(band, camera.y, area.top, painter.screen.height)) {
        const found = this.findEntries(band.node.first + place);
        for (const column of columns) {
          const { text, strong } = found.get(column.sender) ?? { text: "0", strong: false };
          const size = Math.min(FONTS_SIZE, step * 0.4);
          const font = `${text === "0" ? 400 : 600} ${size}px ${FONT}`;
          painter.context.globalAlpha = text === "0" ? 0.45 : 1;
          painter.text(text, column.middle, middle + size * 0.36, font, strong ? colors.pane : colors.ink, "center");
        }
      }
    }
    painter.context.globalAlpha = 1;
  }

  /** {sender: {text, strong}} for one row of the matrix. On a strong color, text has to be light. */
  findEntries(listener) {
    const { network } = this.scene;
    const found = new Map();
    for (const { link, sender, number, weight } of network.hears(listener)) {
      if (!this.counts(link)) continue;
      if (!found.has(sender)) found.set(sender, []);
      found.get(sender).push(weight ?? weightName(network, link, number));
    }
    const isStrong = (terms) =>
      terms.some((term) => typeof term === "string") ||
      Math.abs(terms.reduce((sum, term) => sum + term, 0)) > 0.25 * this.entries.largest;
    return new Map([...found].map(([sender, terms]) => [sender, { text: addTerms(terms), strong: isStrong(terms) }]));
  }

  drawSelection() {
    const { painter, camera, bands, scene } = this;
    const { selection } = scene;
    if (!selection) return;
    const { context, colors } = painter;
    context.strokeStyle = colors.ink;
    context.fillStyle = colors.keeper;
    const whole = { start: 0, size: bands.total };
    const mark = ({ x, y, width, height }, fill) => {
      const [w, h] = [Math.max(2, width), Math.max(2, height)];
      context.globalAlpha = 0.22;
      if (fill) context.fillRect(x, y, w, h);
      context.globalAlpha = 1;
      context.lineWidth = fill ? 1 : 3;
      context.strokeRect(x, y, w, h);
    };
    if (selection.edge) {
      return mark(this.cell(bands.of.get(selection.edge.to), bands.of.get(selection.edge.from)), false);
    }
    const bandOf = (position) => {
      const layer = scene.network.layerOf(position);
      const node = standIn(layer);
      const band = bands.of.get(node);
      return node.open ? { start: band.start + (position - layer.first) * NEURON_BAND, size: NEURON_BAND } : band;
    };
    if (selection.position === undefined) {
      const band = bands.of.get(selection.node);
      mark(this.cell(band, whole), true);
      mark(this.cell(whole, band), true);
      return;
    }
    const row = bandOf(selection.position);
    const column = selection.sender === undefined ? row : bandOf(selection.sender);
    mark(this.cell(row, whole), true);
    mark(this.cell(whole, column), true);
    if (selection.sender !== undefined && NEURON_BAND * camera.scale > 3) mark(this.cell(row, column), false);
  }

  /** The name of an open group, in the corner of its square. Returns where it is. */
  drawTitle(band) {
    const { painter, camera } = this;
    const { x, y, width } = this.cell(band, band);
    const height = GROUP_TITLE * camera.scale;
    if (width < 54) return null;
    const zoom = Math.min(1, Math.max(0.72, height / 24));
    const { name, shape } = groupTitle(band.node);
    if (!painter.claim(x, y, Math.min(width, measureText(name, FONTS.name) * zoom + 30), 22 * zoom)) return null;
    const { context, colors } = painter;
    const room = width / zoom - 30;
    context.save();
    context.translate(x + 4, y + 3);
    context.scale(zoom, zoom);
    painter.drawSign(9, 10, false);
    const title = shorten(name, FONTS.name, room);
    painter.text(title, 22, 15, FONTS.name, colors.ink, "left", true);
    const used = measureText(title, FONTS.name) + 8;
    if (title === name && room - used > measureText(shape, FONTS.detail)) {
      painter.text(shape, 22 + used, 15, FONTS.detail, colors.mute, "left", true);
    }
    context.restore();
    return { node: band.node, x, y, width: Math.min(width, (measureText(title, FONTS.name) + 30) * zoom), height: 24 * zoom };
  }

  /** The names along both axes. */
  drawNames(left, top) {
    const { painter, camera, bands, scene } = this;
    const { context, colors, screen } = painter;
    const step = NEURON_BAND * camera.scale;
    const room = GUTTER - (step >= 15 ? 34 : 12);
    const along = (offset, low, high, write) => {
      for (const { node, start, size } of bands.leaves) {
        const [from, to] = [Math.max(low, offset + start * camera.scale), Math.min(high, offset + (start + size) * camera.scale)];
        if (to - from < 13) continue;
        const name = node.kind === "group" ? groupTitle(node).name : node.label;
        write(shorten(name, FONTS.name, room), (from + to) / 2, scene.selection?.node === node, room + 6);
        if (!node.open || step < 15 || node.count === 1) continue;
        for (let place = Math.max(0, Math.floor((low - offset) / step - start / NEURON_BAND)); place < node.count; place++) {
          const middle = offset + start * camera.scale + (place + 0.5) * step;
          if (middle > high) break;
          if (middle > low) write(String(place), middle, scene.selection?.position === node.first + place, null);
        }
      }
    };
    const color = (chosen) => (chosen ? colors.positive : colors.ink);
    const end = bands.total * camera.scale;
    context.save();
    context.beginPath();
    context.rect(left - GUTTER, top, GUTTER, Math.max(0, Math.min(screen.height, camera.y + end) - top));
    context.clip();
    along(camera.y, top, screen.height, (name, middle, chosen, inset) => {
      const font = inset === null ? FONTS.detail : FONTS.name;
      const x = inset === null ? left - 7 : left - GUTTER + inset;
      painter.text(name, x, middle + 5, font, inset === null && !chosen ? colors.mute : color(chosen), "right");
    });
    context.restore();
    context.save();
    context.beginPath();
    context.rect(left, top - GUTTER, Math.max(0, Math.min(screen.width, camera.x + end) - left), GUTTER);
    context.clip();
    along(camera.x, left, screen.width, (name, middle, chosen, inset) => {
      const isNumber = inset === null;
      if (isNumber && step >= 26) {
        painter.text(name, middle, top - 7, FONTS.detail, chosen ? colors.positive : colors.mute, "center");
        return;
      }
      context.save();
      context.translate(middle + 5, isNumber ? top - 7 : top - GUTTER + inset);
      context.rotate(-Math.PI / 2);
      painter.text(name, 0, 0, isNumber ? FONTS.detail : FONTS.name, isNumber && !chosen ? colors.mute : color(chosen));
      context.restore();
    });
    context.restore();
    painter.text("sends →", left - 8, top - 28, FONTS.detail, colors.mute, "right");
    painter.text("hears ↓", left - 8, top - 10, FONTS.detail, colors.mute, "right");
  }

  // ---------------------------------------------------------------- pointing

  whatIsAt(screenX, screenY) {
    const { camera, bands, scene } = this;
    const [left, top] = this.gutterEdges();
    const [x, y] = camera.toPage(screenX, screenY);
    if (screenX < left && screenY < top) return null;
    if (screenX < left || screenY < top) {
      const band = leafAt(bands, screenX < left ? y : x);
      return band ? { node: band.node, fold: band.node.open } : null;
    }
    const title = this.titles?.findLast((box) => screenX >= box.x && screenX <= box.x + box.width && screenY >= box.y && screenY <= box.y + box.height);
    if (title) return { node: title.node, fold: true };

    const [row, column] = [leafAt(bands, y), leafAt(bands, x)];
    if (!row || !column) return null;
    if (row.node.open && column.node.open && NEURON_BAND * camera.scale >= 3) {
      const place = (band, at) => band.node.first + Math.min(band.node.count - 1, Math.floor((at - band.start) / NEURON_BAND));
      return { node: row.node, position: place(row, y), sender: place(column, x) };
    }
    const edge = scene.edges.find((some) => some.from === column.node && some.to === row.node && this.counts(some));
    if (edge) return { edge };
    return row === column ? { node: row.node } : null;
  }
}

const FONTS_SIZE = 17;

/** A name for a learned weight: a letter for its cable, and its number. Equal names are the same weight. */
function weightName(network, link, number) {
  let place = network.links.indexOf(link);
  let letters = "";
  for (; place >= 0; place = Math.floor(place / 26) - 1) letters = String.fromCharCode(97 + (place % 26)) + letters;
  return letters + (number + 1);
}

/** The sum of some weights, as text: a number if they are all known, and otherwise "a1 + 2". */
function addTerms(terms) {
  if (terms.every((term) => typeof term === "number")) {
    return String(Number(terms.reduce((sum, term) => sum + term, 0).toPrecision(2))).replace("-", "−");
  }
  return terms.join("+");
}

/** Cut a text to fit, with an ellipsis. */
function shorten(text, font, room) {
  if (measureText(text, font) <= room) return text;
  let end = text.length;
  while (end > 1 && measureText(`${text.slice(0, end)}…`, font) > room) end--;
  return `${text.slice(0, end)}…`;
}

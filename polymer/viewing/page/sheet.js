// Where a layer's neurons go when they are drawn one by one.
//
// A short row stands in a line. A long row wraps into a grid. An image becomes one grid per channel.

const LINE_LENGTH = 32;

class Sheet {
  constructor(size, flowsDown) {
    const count = size.reduce((product, length) => product * length, 1);
    const axes = size.filter((length) => length > 1);
    let tiles = 1;
    if (axes.length <= 1) {
      const lines = count <= LINE_LENGTH ? 1 : Math.ceil(count / Math.ceil(Math.sqrt(count)));
      const length = Math.ceil(count / lines);
      [this.rows, this.columns] = flowsDown ? [lines, length] : [length, lines];
    } else {
      [this.rows, this.columns] = axes.slice(-2);
      tiles = count / this.rows / this.columns;
    }
    this.count = count;
    this.perTile = axes.length <= 1 ? count : this.rows * this.columns;
    this.pitch = pitchFor(count);
    this.gap = this.pitch * 1.5;
    this.tileWidth = this.columns * this.pitch;
    this.tileHeight = this.rows * this.pitch;
    this.arrangeTiles(tiles, flowsDown);
  }

  arrangeTiles(tiles, flowsDown) {
    const short = tiles <= 6 ? 1 : Math.round(Math.sqrt(tiles / (flowsDown ? 1.6 : 2.5)));
    const long = Math.ceil(tiles / short);
    this.tiles = tiles;
    [this.tilesAcross, this.tilesDown] = flowsDown ? [long, short] : [short, long];
    this.width = this.tilesAcross * (this.tileWidth + this.gap) - this.gap;
    this.height = this.tilesDown * (this.tileHeight + this.gap) - this.gap;
  }

  /** The corner of a tile, from the corner of the sheet. */
  tileCorner(tile) {
    return [
      (tile % this.tilesAcross) * (this.tileWidth + this.gap),
      Math.floor(tile / this.tilesAcross) * (this.tileHeight + this.gap),
    ];
  }

  /** The middle of a neuron, from the corner of the sheet. */
  position(place) {
    const [left, top] = this.tileCorner(Math.floor(place / this.perTile));
    const within = place % this.perTile;
    return [
      left + ((within % this.columns) + 0.5) * this.pitch,
      top + (Math.floor(within / this.columns) + 0.5) * this.pitch,
    ];
  }

  /** The neuron at a point, or null. */
  placeAt(x, y) {
    const across = Math.floor(x / (this.tileWidth + this.gap));
    const down = Math.floor(y / (this.tileHeight + this.gap));
    const column = Math.floor((x - across * (this.tileWidth + this.gap)) / this.pitch);
    const row = Math.floor((y - down * (this.tileHeight + this.gap)) / this.pitch);
    const inside =
      across >= 0 && across < this.tilesAcross && down >= 0 && column >= 0 && row >= 0 &&
      column < this.columns && row < this.rows;
    if (!inside) return null;
    const place = (down * this.tilesAcross + across) * this.perTile + row * this.columns + column;
    return place < this.count ? place : null;
  }
}

/** A row whose neurons hear each other, drawn as a circle. The first neuron is at the top. */
class RoundSheet {
  constructor(count) {
    this.count = count;
    this.pitch = pitchFor(count);
    this.radius = Math.max(this.pitch, (count * this.pitch) / (2 * Math.PI));
    this.margin = this.pitch * 1.3;
    this.width = this.height = 2 * (this.radius + this.margin);
  }

  position(place) {
    const angle = (2 * Math.PI * place) / this.count;
    const middle = this.width / 2;
    return [middle + this.radius * Math.sin(angle), middle - this.radius * Math.cos(angle)];
  }

  placeAt(x, y) {
    const [dx, dy] = [x - this.width / 2, y - this.height / 2];
    if (Math.abs(Math.hypot(dx, dy) - this.radius) > this.pitch * 0.7) return null;
    const turn = Math.atan2(dx, -dy) / (2 * Math.PI);
    return (Math.round(turn * this.count) + this.count) % this.count;
  }
}

const sheetFor = (layer, flowsDown) => (layer.round ? new RoundSheet(layer.count) : new Sheet(layer.size, flowsDown));

const neuronRadius = (pitch) => Math.min(10, pitch * 0.38);

/** The distance between neighbors: the more neurons, the closer together. */
function pitchFor(count) {
  if (count <= LINE_LENGTH) return 26;
  if (count <= 400) return 15;
  if (count <= 5000) return 10;
  return count <= 50000 ? 7 : 4;
}

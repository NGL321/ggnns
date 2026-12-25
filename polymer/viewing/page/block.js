// The size of everything that is drawn folded.
//
// A layer with an image inside is a box: as tall and deep as the image, as thick as its channels.
// A plain row is a bar, and a row that hears itself is a ring. A folded group is a card.

const FONT = '"Space Grotesk", system-ui, sans-serif';
const FONTS = {
  name: `600 15px ${FONT}`,
  detail: `400 13px ${FONT}`,
  title: `600 18px ${FONT}`,
};
const LINE_HEIGHT = 18;

/** The drawing that stands for a folded layer: {kind, width, height, ...}. */
function blockFor(layer, flowsDown) {
  const axes = layer.size.filter((length) => length > 1);
  if (layer.count === 1) return { kind: "neuron", width: 24, height: 24 };
  if (layer.round) {
    const width = 44 + Math.min(80, 4 * Math.sqrt(layer.count));
    return { kind: "ring", width, height: width };
  }
  if (axes.length === 1) {
    const length = 30 + Math.min(150, 6 * Math.sqrt(layer.count));
    const [width, height] = flowsDown ? [length, 20] : [20, length];
    return { kind: "bar", width, height };
  }
  const [rows, columns] = axes.slice(-2);
  const channels = layer.count / rows / columns;
  const face = 24 + 10 * Math.sqrt(rows);
  const depth = 0.42 * (14 + 9 * Math.sqrt(columns));
  const thickness = 5 + 3 * Math.sqrt(channels);
  return { kind: "box", width: thickness + depth, height: face + depth, depth };
}

/** The lines of text beside a layer: its name, its size, and its response if it bends. */
function layerLabel(layer) {
  const size = sizeText(layer.size);
  if (layer.response === "straight") return [layer.label, size];
  return layer.size.length > 1 ? [layer.label, size, layer.response] : [layer.label, `${size} ${layer.response}`];
}

function sizeText(size) {
  return size.length ? size.map((length) => length.toLocaleString("en")).join("×") : "1";
}

function groupTitle(group) {
  const copies = group.copies ? ` ×${group.copies}` : "";
  return { name: group.name + copies, shape: group.shape };
}

/** Measures text without drawing it. */
const measureText = (() => {
  const context = document.createElement("canvas").getContext("2d");
  return (text, font) => {
    context.font = font;
    return context.measureText(text).width;
  };
})();

/* Hide a part by rolling it out: one layer for each step, each with its neurons in another order and errors of its own. */
const LAYER = 8;
const ERRORS = 0.12;

function rollOut(part, copies, random) {
  const inside = part.wires.length;
  const orders = count(copies + 1).map(() => random.shuffled(LAYER));
  const layers = count(copies).map((layer) => {
    const wires = matrix(LAYER, LAYER + SOURCES, () => ERRORS * random.bell());
    part.wires.forEach((row, place) => row.forEach((value, column) => {
      wires[orders[layer + 1][place]][column < inside ? orders[layer][column] : LAYER + column - inside] += value;
    }));
    return wires;
  });
  return { layers, readout: orders[copies][0] };
}

/* What it says at the end, for each run. A run has one signal for each layer. */
const deepSays = ({ layers, readout }, onOff, runs) => runs.map((signals) => {
  const last = layers.reduce((now, wires, layer) => wires.map((row) => {
    const heard = dot(row, [...now, ...signals[layer]]);
    return onOff ? Number(heard > 0.5) : heard;
  }), Array(LAYER).fill(0));
  return last[readout];
});

/* All layers as one matrix. */
function asOneMatrix(layers) {
  const wide = layers.length * LAYER;
  const all = matrix(wide, wide + SOURCES, () => 0);
  layers.forEach((wires, layer) => wires.forEach((row, neuron) => row.forEach((value, column) => {
    if (column >= LAYER) all[layer * LAYER + neuron][wide + column - LAYER] = value;
    else if (layer) all[layer * LAYER + neuron][(layer - 1) * LAYER + column] = value;
  })));
  return all;
}

/* Fold the layers into one: match each with the average, take the average again, and so on. The best of several tries. */
function lineUp({ layers, readout }) {
  const tries = layers.slice(0, 12).map((_, start) => foldFrom(layers, start));
  const best = tries.reduce((one, other) => (other.explains > one.explains ? other : one));
  return { average: best.average, readout: best.places.at(-1).indexOf(readout) };
}

function foldFrom(layers, start) {
  let average = layers[start].map((row) => row.map((value, column) => (column < LAYER ? 0 : value)));
  let places = layers.map(() => count(LAYER));
  for (let round = 0; round < 30; round++) {
    const before = places.join();
    layers.forEach((_, layer) => (places[layer] = matchLayer(layers, places, average, layer, round > 0)));
    average = averageLayer(layers, places);
    if (round && places.join() === before) break;
  }
  return { average, places, explains: sum(average.flat().map((value) => value ** 2)) };
}

/* How well each neuron of a layer fits each place: by what it hears, and by who listens to it. */
function matchLayer(layers, places, average, layer, all) {
  const outside = count(SOURCES).map((source) => LAYER + source);
  return bestMatch(matrix(LAYER, LAYER, (neuron, place) => {
    let fit = sum(outside.map((column) => layers[layer][neuron][column] * average[place][column]));
    if (all && layer) fit += sum(places[layer - 1].map((from, column) => layers[layer][neuron][from] * average[place][column]));
    if (all && layer + 1 < layers.length) fit += sum(places[layer + 1].map((to, row) => layers[layer + 1][to][neuron] * average[row][place]));
    return fit;
  }));
}

function averageLayer(layers, places) {
  const later = count(layers.length).slice(1);
  return matrix(LAYER, LAYER + SOURCES, (row, column) => (column < LAYER
    ? sum(later.map((layer) => layers[layer][places[layer][row]][places[layer - 1][column]])) / later.length
    : sum(layers.map((wires, layer) => wires[places[layer][row]][column])) / layers.length));
}

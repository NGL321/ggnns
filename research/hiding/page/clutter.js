/* Hide a part among other neurons, with small random weights between all of them. */
const NEURONS = 20;

function hideInClutter(part, amount, random) {
  const inside = part.wires.length;
  const seats = random.shuffled(NEURONS);
  const wires = matrix(NEURONS, NEURONS + SOURCES, () => amount * random.bell());
  part.wires.forEach((row, place) => row.forEach((value, column) => {
    wires[seats[place]][column < inside ? seats[column] : NEURONS + column - inside] += value;
  }));
  return { wires, readout: seats[0] };
}

/* Cut everything that could be clutter: the loudest of so many random weights is about this many times the usual one. */
function standsOut(wires, readout) {
  const usual = middle(wires.flat().map(Math.abs)) / 0.6745;
  const loudest = usual * Math.sqrt(2 * Math.log(wires.length * wires[0].length));
  return smaller(onARoute(wires.map((row) => row.map((value) => (Math.abs(value) > loudest ? value : 0))), readout), readout);
}

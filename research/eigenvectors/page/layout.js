const RADIUS = 22;
const MIDDLE = 106;

/* What every signal and neuron is called. */
function titles({ names, signals, kinds, monomers }) {
  const alike = kinds.length > 1 && kinds[0] === kinds.at(-1) && monomers.at(-1) === 1;
  return names.map((name, place) => {
    if (place < signals) return name;
    const [kind, monomer] = [kinds[place - signals], monomers[place - signals]];
    return kind + (name.endsWith("y") ? " 2" : "") + (alike && monomer === 0 ? " out" : "");
  });
}

/* Where each one sits: signals on the left, the readout on the right. A turner is two neurons, one above the other. */
function places({ names, signals, monomers }) {
  const rows = { 1: [MIDDLE], 2: [54, 158], 3: [36, MIDDLE, 176] }[signals];
  const columns = monomers.at(-1) === 1 ? [272, 156] : [206];
  return names.map((name, place) => {
    if (place < signals) return [40, rows[place]];
    const monomer = monomers[place - signals];
    const second = monomers.filter((one) => one === monomer).length > 1;
    return [columns[monomer], MIDDLE + (second ? (name.endsWith("y") ? 48 : -48) : 0)];
  });
}

/* Where its name goes: below, or above for the upper neuron of a turner. */
function labelSpots(polymer, at) {
  return at.map(([x, y], place) => [x, polymer.names[place + 1]?.endsWith("y") ? y - RADIUS - 8 : y + RADIUS + 15]);
}

const along = (from, middle, to, t) => [0, 1].map((k) => (1 - t) ** 2 * from[k] + 2 * t * (1 - t) * middle[k] + t * t * to[k]);

/* The gentlest curve between two places that runs into the fewest others. */
function curve(polymer, at, from, to, returns) {
  const [start, end] = [at[from], at[to]];
  const length = Math.hypot(end[0] - start[0], end[1] - start[1]);
  const side = [-(end[1] - start[1]) / length, (end[0] - start[0]) / length];
  const bends = returns ? [30, 60, 90, 120] : [0, -30, 30, -60, 60, -90, 90, -120, 120, -150, 150];
  const spots = labelSpots(polymer, at);
  const wide = titles(polymer).map((name) => 3.3 * (name.length + 6));
  const inTheWay = ([x, y]) => y < 4 || y > 210
    || at.some((one, place) => place !== from && place !== to && Math.hypot(one[0] - x, one[1] - y) < RADIUS + 7)
    || at.some((one, place) => polymer.wires[place][place] && Math.hypot(one[0] - x, one[1] - RADIUS - 16 - y) < 17)
    || spots.some(([left, top], place) => Math.abs(left - x) < wide[place] && y > top - 13 && y < top + 5);
  const outside = (point) => [start, end].every((one) => Math.hypot(one[0] - point[0], one[1] - point[1]) > RADIUS);
  const tries = bends.map((bend) => {
    const middle = [0, 1].map((k) => (start[k] + end[k]) / 2 + side[k] * bend);
    const points = [...Array(39)].map((_, i) => along(start, middle, end, (i + 1) / 40)).filter(outside);
    return [points.filter(inTheWay).length, middle];
  });
  return tries.reduce((best, one) => (one[0] < best[0] ? one : best))[1];
}

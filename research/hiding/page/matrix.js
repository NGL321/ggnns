/* Networks as matrices: rows hear and columns send. The last columns are A, B and the steady push. */
const SOURCES = 3;
const count = (size) => [...Array(size).keys()];
const matrix = (rows, columns, entry) => count(rows).map((row) => count(columns).map((column) => entry(row, column)));
const sum = (numbers) => numbers.reduce((total, one) => total + one, 0);
const middle = (numbers) => [...numbers].sort((one, other) => one - other)[Math.floor(numbers.length / 2)];
const dot = (one, other) => one.reduce((total, value, place) => total + value * other[place], 0);
const product = (one, other) => {
  const columns = other[0].map((_, column) => other.map((row) => row[column]));
  return one.map((row) => columns.map((column) => dot(row, column)));
};

/* What every neuron says at every step. `signals` has one [A, B, ...] per step, and the push comes last. */
function runNetwork(wires, onOff, signals) {
  let now = wires.map(() => 0);
  return signals.map((outside) => {
    const heard = [...now, ...outside];
    now = wires.map((row) => (onOff ? Number(dot(row, heard) > 0.5) : dot(row, heard)));
    return now;
  });
}

/* Within 10%? */
function same(one, other) {
  const size = Math.sqrt(sum(one.map((value) => value ** 2)));
  return Math.sqrt(sum(one.map((value, step) => (value - other[step]) ** 2))) <= 0.1 * size + 1e-9;
}

/* Only the wires on a route from a signal to the readout. */
function onARoute(wires, readout) {
  const neurons = wires.length;
  const reached = new Set(count(neurons).filter((row) => wires[row].slice(neurons).some(Boolean)));
  const heard = new Set([readout]);
  for (let round = 0; round < neurons; round++)
    for (const row of count(neurons))
      for (const column of count(neurons)) {
        if (!wires[row][column]) continue;
        if (reached.has(column)) reached.add(row);
        if (heard.has(row)) heard.add(column);
      }
  const useful = (place) => place >= neurons || (reached.has(place) && heard.has(place));
  return wires.map((row, place) => row.map((value, column) => (useful(place) && useful(column) ? value : 0)));
}

/* The neurons that are left, with the readout first. */
function smaller(wires, readout) {
  const neurons = wires.length;
  const used = [readout, ...count(neurons).filter((place) => place !== readout && wires[place].some(Boolean))];
  return used.map((row) => [...used.map((column) => wires[row][column]), ...wires[row].slice(neurons)]);
}

/* All orders of these places. */
const orders = (places) => (places.length < 2 ? [places] : places.flatMap((first) => orders(places.filter((one) => one !== first)).map((rest) => [first, ...rest])));

/* The same wires and signs, in any order? A straight neuron may also say the opposite, if all who listen know. */
function sameWiring(part, found, mayFlip) {
  if (part.length !== found.length) return false;
  const neurons = part.length;
  const flips = mayFlip ? count(2 ** (neurons - 1)).map((code) => [1, ...count(neurons - 1).map((bit) => ((code >> bit) & 1 ? -1 : 1))]) : [Array(neurons).fill(1)];
  return orders(count(neurons).slice(1)).some((rest) => {
    const order = [0, ...rest];
    return flips.some((flip) => part.every((row, place) => row.every((value, column) => {
      const from = column < neurons ? order[column] : column;
      return value === Math.sign(found[order[place]][from]) * flip[place] * (column < neurons ? flip[column] : 1);
    })));
  });
}

/* Runs a polymer: `signals` has one [A, B] per step. Gives every monomer's [first, second] output after each step. */
const CONTROL = 20;

function stepPolymer({ kinds, wires }, now, [a, b]) {
  const outside = { A: a, B: b, on: 1 };
  const heard = kinds.map(() => 0);
  for (const [source, listener, does] of wires) {
    const value = typeof source === "string" ? outside[source] : now[source[0]][source[1]];
    heard[listener] += value * (does === "control" ? -CONTROL : does);
  }
  return kinds.map((kind, place) => {
    const [first, second] = now[place];
    if (kind === "keeper") return [first + heard[place], 0];
    if (kind === "turner") return [heard[place] - second, first];
    return [kind === "switch" ? Math.max(0, heard[place]) : heard[place], 0];
  });
}

function runPolymer(polymer, signals) {
  let now = polymer.kinds.map(() => [0, 0]);
  return signals.map((one) => (now = stepPolymer(polymer, now, one)));
}

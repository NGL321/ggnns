/* The four ways to hide a part. Each one hides it, looks for it again, and runs all three networks.
   Gives picture: the matrix as anyone would see it, found: the small network, or null,
   and what they say: large, alone (the part by itself), and small (the one that was found). */
const STEPS = 28;
const RUNS = 28;

function randomSignals(random, steps) {
  const [a, b] = [random.onAndOff(steps), random.onAndOff(steps)];
  return a.map((on, step) => [on, b[step], 1]);
}

const readout = (wires, onOff, signals, place) => runNetwork(wires, onOff, signals).map((now) => now[place]);

function withClutter(part, percent, random) {
  const hidden = hideInClutter(part, percent / 100, random);
  const signals = randomSignals(random, STEPS);
  const found = standsOut(hidden.wires, hidden.readout);
  return {
    picture: hidden.wires,
    found,
    large: readout(hidden.wires, part.onOff, signals, hidden.readout),
    alone: readout(part.wires, part.onOff, signals, 0),
    small: readout(found, part.onOff, signals, 0),
  };
}

function withRepetition(part, copies, random) {
  const deep = rollOut(part, copies, random);
  const runs = count(RUNS).map(() => randomSignals(random, copies));
  const folded = lineUp(deep);
  const found = standsOut(folded.average, folded.readout);
  const atTheEnd = (wires) => runs.map((signals) => readout(wires, part.onOff, signals, 0).at(-1));
  return {
    picture: asOneMatrix(deep.layers),
    found,
    large: deepSays(deep, part.onOff, runs),
    alone: atTheEnd(part.wires),
    small: atTheEnd(found),
  };
}

function withDisguise(part, percent, random) {
  const turned = turnPart(part, percent / 100, random);
  const signals = randomSignals(random, STEPS);
  const tidy = sparsest(turned, random).map((row) => row.map((value) => (Math.abs(value) > 0.05 ? value : 0)));
  const found = smaller(onARoute(tidy, 0), 0);
  return {
    picture: turned.wires,
    found,
    large: runNetwork(turned.wires, false, signals).map((now) => dot(now, turned.readout)),
    alone: readout(part.wires, false, signals, 0),
    small: readout(found, false, signals, 0),
  };
}

/* The part shares its neurons with others. Only one of them is busy at a time. */
function withSharing(part, many, random, others) {
  const parts = [part, ...others.filter((other) => other !== part)].slice(0, many);
  const shared = shareNeurons(parts, random);
  const signals = oneAfterTheOther(parts.length, random);
  const found = findTeams(shared.wires);
  const again = partsAgain(shared, found, oneForEach(found, shared.wires));
  const everybody = sideBySide(parts);
  const own = signals.slice(0, STEPS).map((now) => [now[0], now[1], 1]);
  return {
    picture: shared.wires,
    found: again[0],
    large: teamSays(shared.teams[0], runNetwork(shared.wires, true, signals)).slice(0, STEPS),
    alone: readout(everybody.wires, true, signals, 0).slice(0, STEPS),
    small: again[0] && readout(again[0], true, own, 0),
    back: again.filter(Boolean).length,
    wires: sum(again.map((one) => (one ? one.flat().filter(Boolean).length : 0))),
  };
}

/* First the first part for a while, then the next one, and so on. */
function oneAfterTheOther(parts, random) {
  const steps = STEPS * parts;
  const signals = matrix(steps, 2 * parts + 1, (_, column) => Number(column === 2 * parts));
  for (const part of count(parts))
    randomSignals(random, STEPS - 4).forEach(([a, b], step) => {
      signals[part * STEPS + step][2 * part] = a;
      signals[part * STEPS + step][2 * part + 1] = b;
    });
  return signals;
}

const WAYS = {
  clutter: { hide: withClutter, kinds: ["straight", "on/off"], from: 0, to: 40, start: 2, each: 1, ask: "How strong the clutter is", unit: (value) => `${value}% of a wire`, size: 1 },
  repetition: { hide: withRepetition, kinds: ["straight", "on/off"], first: 6, from: 2, to: 16, start: 6, each: 1, ask: "How many layers it’s rolled out over", unit: (value) => `${value} layers`, size: 1 },
  disguise: { hide: withDisguise, kinds: ["straight"], first: 3, from: 0, to: 100, start: 60, each: 5, ask: "How far it’s turned", unit: (value) => `${value}%`, size: 1 },
  sharing: { hide: withSharing, kinds: ["on/off"], from: 1, to: 10, start: 4, each: 1, ask: "How many parts share the neurons", unit: (value) => plural(value, "part"), size: 0.3 },
};

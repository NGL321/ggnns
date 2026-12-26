/* Runs a polymer whose wires have any strength. A control closes its switch while it's above one half. */
const HALFWAY = 0.5;
const CEILING = 1e12;
const NEURONS = 6; // after them come A, B and the steady push
const HELD = { nothing: [0, 0], A: [1, 0], B: [0, 1], "A and B": [1, 1] };

/* The polymer neuron by neuron: `links` are [listener, source, wire, fixed strength], and wire is -1 inside a keeper or turner. */
function unfolded(polymer) {
  const firsts = [];
  let count = 0;
  for (const kind of polymer.kinds) {
    firsts.push(count);
    count += kind === "turner" ? 2 : 1;
  }
  const place = (source) => (typeof source === "string" ? NEURONS + ["A", "B", "on"].indexOf(source) : firsts[source[0]] + source[1]);
  const [links, controls, switches] = [[], [], []];
  polymer.wires.forEach(([source, listener, does], wire) => (does === "control" ? controls.push([firsts[listener], place(source)]) : links.push([firsts[listener], place(source), wire, 0])));
  polymer.kinds.forEach((kind, monomer) => {
    const first = firsts[monomer];
    if (kind === "keeper") links.push([first, first, -1, 1]);
    if (kind === "turner") links.push([first, first + 1, -1, -1], [first + 1, first, -1, 1]);
    if (kind === "switch") switches.push(first);
  });
  return { count, links, controls, switches };
}

/* Goes through a run step by step. `now` holds the values, and `slopes` how they change with the strength of the wire `dial`.
   `softness` 0: a switch is on or off. Otherwise it closes smoothly around one half. */
class Run {
  constructor(polymer, strengths, { dial = -1, softness = 0 } = {}) {
    Object.assign(this, unfolded(polymer), { strengths, dial, softness });
    [this.now, this.next, this.slopes, this.nextSlopes, this.open, this.opens] = Array.from({ length: 6 }, () => new Float64Array(NEURONS + 3));
    this.now[NEURONS + 2] = this.next[NEURONS + 2] = 1;
  }

  step([a, b]) {
    const { now, next, slopes, nextSlopes, open, opens, softness } = this;
    now[NEURONS] = next[NEURONS] = a;
    now[NEURONS + 1] = next[NEURONS + 1] = b;
    for (let i = 0; i < this.count; i++) next[i] = nextSlopes[i] = opens[i] = 0;
    open.fill(1);
    for (const [listener, source, wire, fixed] of this.links) {
      const strength = wire < 0 ? fixed : this.strengths[wire];
      next[listener] += strength * now[source];
      nextSlopes[listener] += strength * slopes[source] + (wire >= 0 && wire === this.dial ? now[source] : 0);
    }
    for (const [listener, source] of this.controls) {
      const one = softness ? 1 / (1 + Math.exp((now[source] - HALFWAY) / softness)) : now[source] > HALFWAY ? 0 : 1;
      const steep = softness ? (-one * (1 - one)) / softness : 0;
      opens[listener] = opens[listener] * one + open[listener] * steep * slopes[source];
      open[listener] *= one;
    }
    for (const place of this.switches) {
      const heard = Math.max(0, next[place]);
      nextSlopes[place] = heard ? open[place] * nextSlopes[place] + opens[place] * heard : 0;
      next[place] = open[place] * heard;
    }
    for (let i = 0; i < this.count; i++) next[i] = Math.max(-CEILING, Math.min(CEILING, next[i]));
    [this.now, this.next, this.slopes, this.nextSlopes] = [next, now, nextSlopes, slopes];
    return next[0];
  }

  largest() {
    let most = 0;
    for (let i = 0; i < this.count; i++) most = Math.max(most, Math.abs(this.now[i]));
    return most;
  }
}

/* The strengths that a polymer has by its name: 1 or -1. */
const signs = (polymer) => polymer.wires.map(([, , does]) => (does === "control" ? 0 : does));

/* By how much a tiny difference grows per step, as a logarithm. The slopes follow it, if no dial adds anything to them. */
function growthOfDifferences(run, setting, steps = 4000) {
  let total = 0;
  for (let i = 0; i < run.count; i++) run.slopes[i] = 1 / (i + 2);
  for (let step = 0; step < steps; step++) {
    run.step(HELD[setting]);
    const size = Math.hypot(...run.slopes.subarray(0, run.count));
    if (size < 1e-200) return -Infinity;
    total += Math.log(size);
    for (let i = 0; i < run.count; i++) run.slopes[i] /= size;
  }
  return total / steps;
}

/* What it ends up doing while a setting is held: 1 rests, and 2 or more is the length of a rhythm. 0 is chaos, -1 runs away,
   -2 swings on without an exact rhythm, and -3 grows slowly, like a count. */
function endsUp(polymer, strengths, setting, { settle = 4000, watched = 1200, longest = 400 } = {}) {
  const run = new Run(polymer, strengths);
  const seen = [];
  let [most, before] = [1, 0];
  for (let step = 0; step < settle + watched; step++) {
    run.step(HELD[setting]);
    if (run.largest() > 1e9) return -1;
    if (step === settle / 2) before = run.largest();
    if (step < settle) continue;
    seen.push(run.now.slice(0, run.count));
    most = Math.max(most, run.largest());
  }
  if (most > 4 && most > 1.5 * Math.max(1, before) && most > 1.2 * Math.max(...seen.slice(0, 300).flatMap((values) => [...values].map(Math.abs)))) return -3;
  const start = watched - 2 * longest;
  const repeats = (length) => {
    for (let step = start; step + length < watched; step++)
      for (let i = 0; i < run.count; i++) if (Math.abs(seen[step][i] - seen[step + length][i]) > 1e-7 * most) return false;
    return true;
  };
  for (let length = 1; length <= longest; length++) if (repeats(length)) return length;
  return growthOfDifferences(run, setting) > 0.002 ? 0 : -2;
}

const ENDINGS = { 1: "comes to rest", 0: "never repeats, but stays within bounds", "-1": "runs away", "-2": "swings on without an exact rhythm", "-3": "counts on without end" };
const inWords = (end) => ENDINGS[end] ?? `keeps a rhythm of ${end} steps`;

/* What the readout says over some steps while a setting is held. It ends where the numbers get out of hand. */
function saysWhile(polymer, strengths, setting, steps = 64) {
  const run = new Run(polymer, strengths);
  const said = [];
  for (let step = 0; step < steps; step++) {
    const value = run.step(HELD[setting]);
    if (Math.abs(value) > 1e6) break;
    said.push(Math.round(value * 1000) / 1000);
  }
  return said;
}

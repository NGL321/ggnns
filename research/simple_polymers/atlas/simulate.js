const STEPS = 28;
const STRONG = 20;
const between = (from, to) => (step) => (step >= from && step < to ? 1 : 0);
const never = () => 0;
const always = () => 1;

/* name: [signal A, signal B] */
const SIGNALS = {
  "Tap A": [between(3, 4), never],
  "Hold A": [between(3, 99), never],
  "Tap B": [never, between(3, 4)],
  "Hold B": [never, between(3, 99)],
  "Tap A while B is on": [between(8, 9), always],
  "Hold A while B is on": [between(8, 99), always],
  "A first, then B as well": [between(3, 99), between(12, 99)],
  "B first, then A as well": [between(12, 99), between(3, 99)],
  "No signal": [never, never],
};

/* What the polymer says at every step. A turner is two neurons, and the others are one. */
function simulate(polymer, [a, b]) {
  const { kinds, wires } = polymer;
  let now = kinds.map(() => [0, 0]);
  const said = [];
  for (let step = 0; step < STEPS; step++) {
    const outside = { A: a(step), B: b(step), on: 1 };
    const next = kinds.map((kind, place) => {
      if (kind === "keeper") return [now[place][0], 0];
      if (kind === "turner") return [-now[place][1], now[place][0]];
      return [0, 0];
    });
    for (const [source, listener, does] of wires) {
      const value = typeof source === "string" ? outside[source] : now[source[0]][source[1]];
      next[listener][0] += value * (does === "control" ? -STRONG : does);
    }
    kinds.forEach((kind, place) => {
      if (kind === "switch") next[place][0] = Math.max(0, next[place][0]);
    });
    now = next;
    said.push(now[0][0]);
  }
  return said;
}

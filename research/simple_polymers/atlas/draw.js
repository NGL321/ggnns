const PLACES = { A: [14, 22], B: [14, 50], on: [14, 78] };
const MONOMERS = [[132, 50], [74, 50]]; /* the one that is read out sits on the right */
const RADIUS = 11;

const color = (does) => (does === "control" ? "var(--switch)" : does > 0 ? "var(--pos)" : "var(--neg)");

/* A curved wire from one place to another. `bend` moves its middle sideways. */
function wire(from, to, does, bend, fromRadius) {
  const [dx, dy] = [to[0] - from[0], to[1] - from[1]];
  const length = Math.hypot(dx, dy);
  const side = [-dy / length, dx / length];
  const middle = [(from[0] + to[0]) / 2 + side[0] * bend, (from[1] + to[1]) / 2 + side[1] * bend];
  const toward = (point, radius) => {
    const [x, y] = [middle[0] - point[0], middle[1] - point[1]];
    const away = Math.hypot(x, y);
    return [point[0] + (x / away) * radius, point[1] + (y / away) * radius];
  };
  const start = toward(from, fromRadius);
  const end = toward(to, RADIUS + 3);
  const path = `<path d="M${start}Q${middle} ${end}" fill="none" stroke="${color(does)}" stroke-width="1.8"/>`;
  if (does === "control") return path + `<circle cx="${end[0]}" cy="${end[1]}" r="3.4" fill="var(--switch)"/>`;
  const angle = (Math.atan2(end[1] - middle[1], end[0] - middle[0]) * 180) / Math.PI;
  return path + `<path d="M4 0L-3.5 -3.6V3.6z" fill="${color(does)}" transform="translate(${end}) rotate(${angle})"/>`;
}

function drawWires({ wires }) {
  const inner = wires.filter(([source]) => typeof source !== "string");
  const both = new Set(inner.map(([, listener]) => listener)).size > 1;
  let twice = 0;
  return wires.map(([source, listener, does]) => {
    if (typeof source !== "string") {
      const parallel = inner.length > 1 && !both ? (twice++ ? 14 : -14) : 0;
      return wire(MONOMERS[source[0]], MONOMERS[listener], does, both ? 16 : parallel, RADIUS + 1)
        + (source[1] ? `<text class="port" x="103" y="${both ? (listener ? 78 : 27) : parallel < 0 ? 38 : parallel ? 69 : 63}" text-anchor="middle">2</text>` : "");
    }
    const past = listener === 0 ? { A: -20, B: 34, on: 20 }[source] : 0; /* around the middle monomer */
    return wire(PLACES[source], MONOMERS[listener], does, past, 8);
  }).join("");
}

function drawPolymer(polymer) {
  const outside = [...new Set(polymer.wires.map(([source]) => source).filter((source) => typeof source === "string"))];
  const names = outside.map((name) => `<text x="${PLACES[name][0]}" y="${PLACES[name][1] + 4}" text-anchor="middle">${name}</text>`);
  const circles = polymer.kinds.map((kind, place) => {
    const [x, y] = MONOMERS[place];
    const ring = place ? "" : `<circle cx="${x}" cy="${y}" r="${RADIUS + 4.5}" fill="none" stroke="var(--ink)" stroke-width="1.2"/>`;
    return ring + `<circle cx="${x}" cy="${y}" r="${RADIUS}" fill="var(--${kind})"/>`;
  });
  return `<svg viewBox="0 0 154 98" aria-hidden="true">${circles.join("")}${drawWires(polymer)}${names.join("")}</svg>`;
}

function drawResponse(said) {
  const [low, high] = [Math.min(0, ...said), Math.max(0, ...said)];
  const size = Math.max(high - low, 1);
  const x = (step) => 4 + (step / (STEPS - 1)) * 146;
  const y = (value) => 48 - ((value - low) / size) * 30;
  const line = said.map((value, step) => `${step ? "H" + x(step).toFixed(1) : "M" + x(0)}${step ? "V" : " "}${y(value).toFixed(1)}`).join("");
  const top = Math.abs(high) >= Math.abs(low) ? high : low;
  const largest = Math.abs(top) >= 1000 ? "over 1000" : String(top).replace("-", "−");
  return `<svg viewBox="0 0 154 54" role="img" aria-label="Largest value ${largest}, last value ${said.at(-1)}">
    <path d="M4 ${y(0)}H150" stroke="var(--soft)"/><path d="${line}" fill="none" stroke="var(--ink)" stroke-width="1.6"/>
    <text class="range" x="150" y="10" text-anchor="end">${largest}</text></svg>`;
}

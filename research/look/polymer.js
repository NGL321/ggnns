/* Draws a polymer of up to three monomers. A polymer is {kinds, wires}, where a wire is [source, listener, does]:
   a source is "A", "B", "on" or [monomer, output], and `does` is 1, -1 or "control". The first monomer is read out. */
const DISC = 15;
const wireColor = (does) => (does === "control" ? "var(--switch)" : does > 0 ? "var(--pos)" : "var(--neg)");
const isSignal = (source) => typeof source === "string";

/* How many wires each monomer is away from the readout. */
function distances({ kinds, wires }) {
  const far = kinds.map((_, place) => (place ? Infinity : 0));
  for (let round = 0; round < kinds.length; round++)
    for (const [source, listener] of wires)
      if (!isSignal(source)) far[source[0]] = Math.min(far[source[0]], far[listener] + 1);
  return far;
}

/* Where everything sits: signals on the left, the readout on the right. */
function places(polymer) {
  const far = distances(polymer);
  const columns = Math.max(...far);
  const spots = far.map((column, place) => {
    const beside = far.map((one, other) => [one, other]).filter(([one]) => one === column).map(([, other]) => other);
    const row = beside.length === 1 ? 0 : beside.indexOf(place) ? 1 : -1;
    return [232 - column * (columns === 2 ? 72 : 92), 64 + row * 31];
  });
  const heard = ["A", "B", "on"].filter((name) => polymer.wires.some(([source]) => source === name));
  const rows = { 1: [64], 2: [34, 94], 3: [22, 64, 106] }[heard.length] ?? [];
  const signals = Object.fromEntries(heard.map((name, i) => [name, [24, rows[i]]]));
  return { spots, signals };
}

const onCurve = (from, middle, to, t) => [0, 1].map((k) => (1 - t) ** 2 * from[k] + 2 * t * (1 - t) * middle[k] + t * t * to[k]);

/* The gentlest curve between two places that runs into the fewest others. */
function gentleCurve(start, end, others, bends) {
  const length = Math.hypot(end[0] - start[0], end[1] - start[1]);
  const side = [-(end[1] - start[1]) / length, (end[0] - start[0]) / length];
  const tries = bends.map((bend) => {
    const middle = [0, 1].map((k) => (start[k] + end[k]) / 2 + side[k] * bend);
    const points = [...Array(29)].map((_, i) => onCurve(start, middle, end, (i + 1) / 30));
    const hits = points.filter(([x, y]) => y < 4 || y > 124 || others.some((one) => Math.hypot(one[0] - x, one[1] - y) < DISC + 6)).length;
    return [hits, middle];
  });
  return tries.reduce((best, one) => (one[0] < best[0] ? one : best))[1];
}

function wirePath(start, middle, end, does, startRadius) {
  const toward = (point, far) => {
    const [x, y] = [middle[0] - point[0], middle[1] - point[1]];
    const away = Math.hypot(x, y) || 1;
    return [point[0] + (x / away) * far, point[1] + (y / away) * far];
  };
  const [from, to] = [toward(start, startRadius), toward(end, DISC + 5)];
  const line = `<path d="M${from}Q${middle} ${to}" fill="none" stroke="${wireColor(does)}" stroke-width="2"/>`;
  if (does === "control") return line + `<circle cx="${to[0]}" cy="${to[1]}" r="4" fill="var(--switch)"/>`;
  const turn = (Math.atan2(to[1] - middle[1], to[0] - middle[0]) * 180) / Math.PI;
  return line + `<path d="M5 0L-4 -4.2V4.2z" fill="${wireColor(does)}" transform="translate(${to}) rotate(${turn})"/>`;
}

/* An SVG of the polymer. `labels` writes the name of each monomer under it, `says` writes something in it, and `dials` are
   the numbers of wires that get a round knob. */
function drawPolymer(polymer, { labels = false, says = null, dials = [] } = {}) {
  const { spots, signals } = places(polymer);
  const at = (source) => (isSignal(source) ? signals[source] : spots[source[0]]);
  const all = [...spots, ...Object.values(signals)];
  const used = {};
  const wires = polymer.wires.map(([source, listener, does], wire) => {
    const [start, end] = [at(source), spots[listener]];
    const back = !isSignal(source) && polymer.wires.some(([other, to]) => !isSignal(other) && other[0] === listener && to === source[0]);
    const key = `${source[0]}-${listener}`;
    const twin = !isSignal(source) && polymer.wires.filter(([other, to]) => !isSignal(other) && other[0] === source[0] && to === listener).length > 1;
    const bends = twin ? [(used[key] = (used[key] ?? 0) + 1) > 1 ? 26 : -26] : back ? [20, 32, 48, 64] : [0, -22, 22, -44, 44, -66, 66];
    const middle = gentleCurve(start, end, all.filter((one) => one !== start && one !== end), bends);
    const port = !isSignal(source) && source[1] ? onCurve(start, middle, end, 0.36) : null;
    const knob = dials.includes(wire) ? onCurve(start, middle, end, 0.5) : null;
    return wirePath(start, middle, end, does, isSignal(source) ? 11 : DISC + 1)
      + (knob ? `<circle cx="${knob[0]}" cy="${knob[1]}" r="7" fill="var(--pick)" stroke="var(--pane)" stroke-width="2"/><path d="M${knob}l3.6 -3.6" stroke="var(--pane)" stroke-width="2" stroke-linecap="round"/>` : "")
      + (port ? `<circle cx="${port[0]}" cy="${port[1]}" r="7" fill="var(--pane)"/><text x="${port[0]}" y="${port[1] + 4}" text-anchor="middle" style="font-size:10px">2</text>` : "");
  });
  const discs = polymer.kinds.map((kind, place) => {
    const [x, y] = spots[place];
    return (place ? "" : `<circle cx="${x}" cy="${y}" r="${DISC + 4.5}" fill="none" stroke="var(--ink)" stroke-width="1.4"/>`)
      + `<circle cx="${x}" cy="${y}" r="${DISC}" fill="var(--${kind})"/>`
      + (says ? `<text x="${x}" y="${y + 4}" text-anchor="middle" style="fill:var(--bg)">${says[place]}</text>` : "")
      + (labels ? `<text x="${x}" y="${y + DISC + 16}" text-anchor="middle" style="font-weight:500;paint-order:stroke;stroke:var(--pane);stroke-width:4px">${kind}</text>` : "");
  });
  const names = Object.entries(signals).map(([name, [x, y]]) => `<text x="${x}" y="${y + 4}" text-anchor="middle">${name}</text>`);
  const box = polymer.kinds.length > 1 ? "0 0 260 128" : "0 24 260 84";
  return `<svg viewBox="${box}" role="img" aria-label="${polymer.name ?? polymer.kinds.join(", ")}">${wires.join("")}${discs.join("")}${names.join("")}</svg>`;
}

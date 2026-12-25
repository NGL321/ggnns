const wireColor = (does) => (does > 0 ? "var(--pos)" : does < 0 ? "var(--neg)" : "var(--switch)");
const toward = (point, target, far) => {
  const [x, y] = [target[0] - point[0], target[1] - point[1]];
  const length = Math.hypot(x, y);
  return [point[0] + (x / length) * far, point[1] + (y / length) * far];
};

function drawHead(end, from, does) {
  if (!does) return `<circle cx="${end[0]}" cy="${end[1]}" r="4" fill="var(--switch)"/>`;
  const turn = (Math.atan2(end[1] - from[1], end[0] - from[0]) * 180) / Math.PI;
  return `<path d="M5 0L-4 -4.2V4.2z" fill="${wireColor(does)}" transform="translate(${end}) rotate(${turn})"/>`;
}

function drawWire(polymer, at, listener, source, does, returns) {
  if (listener === source) {
    const [x, y] = at[source];
    const top = y - RADIUS - 2;
    return `<path d="M${x - 9} ${top}C${x - 34} ${top - 34} ${x + 34} ${top - 34} ${x + 10} ${top - 3}" fill="none" stroke="${wireColor(does)}" stroke-width="2"/>`
      + drawHead([x + 9, top - 2], [x + 18, top - 16], does);
  }
  const middle = curve(polymer, at, source, listener, returns);
  const [start, end] = [toward(at[source], middle, RADIUS + 1), toward(at[listener], middle, RADIUS + 6)];
  return `<path d="M${start}Q${middle} ${end}" fill="none" stroke="${wireColor(does)}" stroke-width="2"/>` + drawHead(end, middle, does);
}

function drawWires(polymer, at) {
  const { wires, controls } = polymer;
  const closes = (listener, source) => controls.some(([a, b]) => a === listener && b === source);
  return wires.flatMap((row, listener) => row.map((does, source) => {
    if (!does) return "";
    return drawWire(polymer, at, listener, source, closes(listener, source) ? 0 : does, source !== listener && wires[source][listener] !== 0);
  })).join("");
}

/* The polymer with a pattern on it. Areas show sizes, and hands show angles. */
function drawPattern(polymer, vector, turns) {
  const [at, called] = [places(polymer), titles(polymer)];
  const spots = labelSpots(polymer, at);
  const largest = Math.max(...vector.map(size));
  const readout = at[polymer.signals];
  const neurons = at.map(([x, y], place) => {
    const far = RADIUS * Math.sqrt(size(vector[place]) / largest);
    const hand = turns && far > 1
      ? `<circle cx="${x}" cy="${y}" r="${far}" fill="none" stroke="var(--ink)" stroke-width="1.2"/>
         <g class="hand" data-place="${place}" style="transform-origin:${x}px ${y}px"><path d="M${x} ${y}V${y - far}" stroke="var(--ink)" stroke-width="2.6" stroke-linecap="round"/></g>` : "";
    return `<circle cx="${x}" cy="${y}" r="${RADIUS}" fill="var(--pane)" stroke="var(--soft)" stroke-width="2.5"/>
      <circle class="fill" data-place="${place}" cx="${x}" cy="${y}" r="${RADIUS}"/>${hand}
      <text x="${x}" y="${spots[place][1]}" text-anchor="middle">${called[place]} = <tspan class="value">${say(vector[place])}</tspan></text>`;
  });
  const out = `<path d="M${readout[0] + RADIUS + 4} ${readout[1]}h18" stroke="var(--ink)" stroke-width="2"/><path d="M${readout[0] + RADIUS + 27} ${readout[1]}l-8 -4.4v8.8z" fill="var(--ink)"/>`;
  return `<svg viewBox="0 0 330 216" role="img" aria-label="${called.map((name, place) => `${name} ${say(vector[place])}`).join(", ")}">${drawWires(polymer, at)}${out}${neurons.join("")}</svg>`;
}

/* Show the pattern at one moment: `state` holds a complex number for each place, and `largest` fills a circle. */
function fillPattern(box, state, largest) {
  for (const circle of box.querySelectorAll(".fill")) {
    const now = state[circle.dataset.place][0];
    circle.style.transform = `scale(${Math.min(1, Math.sqrt(Math.abs(now) / largest)).toFixed(3)})`;
    circle.style.fill = now < 0 ? "var(--neg)" : "var(--pos)";
  }
  for (const hand of box.querySelectorAll(".hand")) {
    const degrees = (-angle(state[hand.dataset.place]) * 180) / Math.PI;
    const last = Number(hand.dataset.degrees ?? degrees);
    const next = degrees + 360 * Math.round((last - degrees) / 360);
    hand.dataset.degrees = next;
    hand.style.transform = `rotate(${next.toFixed(1)}deg)`;
  }
}

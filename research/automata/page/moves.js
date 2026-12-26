/* Where one setting sends every state: one arrow leaves each. States sit on a circle and keep their place in all four drawings. */
const SETTING_NAMES = ["Nothing", "A", "B", "A and B"];

function seats(count, { size = 200, edge = 31 } = {}) {
  return [...Array(count).keys()].map((state) => {
    const turn = (2 * Math.PI * state) / count - Math.PI / 2;
    return [size / 2 + (size / 2 - edge) * Math.cos(turn), size / 2 + (size / 2 - edge) * Math.sin(turn)];
  });
}

function arrow(from, to, center, radius) {
  if (from === to) {
    const away = [from[0] - center, from[1] - center];
    const far = Math.hypot(...away) || 1;
    const [x, y] = away.map((one) => one / far);
    const at = (out, side) => [from[0] + x * out - y * side, from[1] + y * out + x * side];
    const [start, end] = [at(radius * 0.8, 6), at(radius + 3, -6)];
    return { path: `M${start}C${at(radius + 18, 14)} ${at(radius + 18, -14)} ${end}`, end, turn: Math.atan2(-y, -x) };
  }
  const middle = [0, 1].map((k) => (from[k] + to[k]) / 2 + (center - (from[k] + to[k]) / 2) * 0.35);
  const toward = (point, distance) => {
    const line = [middle[0] - point[0], middle[1] - point[1]];
    const far = Math.hypot(...line) || 1;
    return [point[0] + (line[0] / far) * distance, point[1] + (line[1] / far) * distance];
  };
  const [start, end] = [toward(from, radius), toward(to, radius + 3)];
  return { path: `M${start}Q${middle} ${end}`, end, turn: Math.atan2(end[1] - middle[1], end[0] - middle[0]) };
}

const toneOf = (value) => (value > 0 ? "var(--pos)" : value < 0 ? "var(--neg)" : "var(--mute)");

/* `now` gets a ring, and the arrow that was just used is bold. */
function drawMoves({ leads, says }, setting, { now = -1, before = -1, size = 200, plain = false } = {}) {
  const count = leads.length;
  const radius = plain ? 5 : count > 16 ? 7 : count > 10 ? 9 : 11;
  const places = seats(count, { size });
  const arrows = leads.map((next, state) => {
    const { path, end, turn } = arrow(places[state], places[next[setting]], size / 2, radius);
    const used = state === before;
    const tone = used ? "var(--pick)" : "var(--ink)";
    return `<g opacity="${used ? 1 : 0.42}"><path d="${path}" fill="none" stroke="${tone}" stroke-width="${used ? 3.4 : 1.6}"/><path d="M3 0L-5 -4V4z" fill="${tone}" transform="translate(${end}) rotate(${(turn * 180) / Math.PI})"/></g>`;
  });
  const nodes = places.map(([x, y], state) => `${state === now ? `<circle cx="${x}" cy="${y}" r="${radius + 4}" fill="none" stroke="var(--pick)" stroke-width="3"/>` : ""}<circle cx="${x}" cy="${y}" r="${radius}" fill="${plain ? "var(--soft)" : toneOf(says[state])}"/>${count > 16 || plain ? "" : `<text x="${x}" y="${y + 4}" text-anchor="middle" style="fill:var(--bg);font-size:${count > 10 ? 10 : 12}px;font-weight:600">${minus(says[state])}</text>`}`);
  const text = leads.map((next, state) => `${state} to ${next[setting]}`).join(", ");
  return `<svg viewBox="0 0 ${size} ${size}" role="img" aria-label="${SETTING_NAMES[setting]}: state ${text}">${arrows.join("")}${nodes.join("")}</svg>`;
}

/* A chart with a few lines. Each line is {name, tone, dashed, points: [[x, y], ...]}, with its name at its last point.
   Both axes can grow by factors instead of steps. */
function drawLines(lines, { x, y, tall = 250 }) {
  const [wide, left, right, top, bottom] = [360, 40, x.room ?? 92, 14, 38];
  const scale = ({ from, to, factors }, low, high) => (value) => {
    const [a, b, v] = factors ? [from, to, value].map(Math.log) : [from, to, value];
    return low + ((v - a) / (b - a)) * (high - low);
  };
  const [across, up] = [scale(x, left, wide - right), scale(y, tall - bottom, top)];
  const grid = y.ticks.map(([value, label]) => `<path d="M${left} ${up(value)}H${wide - right}" stroke="var(--soft)"/><text x="${left - 6}" y="${up(value) + 4}" text-anchor="end">${label}</text>`);
  const below = x.ticks.map(([value, label]) => `<text x="${across(value)}" y="${tall - bottom + 17}" text-anchor="middle">${label}</text>`);
  const paths = lines.map(({ tone, dashed, points }) => `<path d="M${points.map(([one, other]) => `${across(one)} ${up(other)}`).join("L")}" fill="none" stroke="var(${tone})" stroke-width="2.5" stroke-linejoin="round"${dashed ? ' stroke-dasharray="2 5" stroke-linecap="round"' : ""}/>${dashed ? "" : points.map(([one, other]) => `<circle cx="${across(one)}" cy="${up(other)}" r="3" fill="var(${tone})"/>`).join("")}`);
  const names = apart(lines.map((line) => ({ ...line, at: up(line.points.at(-1)[1]) }))).map(({ name, tone, at }) => name.split("|").map((part, row) => `<text x="${wide - right + 9}" y="${at + 4 + row * 13}" style="fill:var(${tone});font-weight:600">${part}</text>`).join(""));
  const label = lines.map(({ name, points }) => `${name.replace("|", " ")}: ${points.map(([one, other]) => `${one}: ${other}`).join(", ")}`).join(". ");
  return `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="${label}">${grid.join("")}${below.join("")}${paths.join("")}${names.join("")}<text x="${(left + wide - right) / 2}" y="${tall - 4}" text-anchor="middle">${x.name}</text></svg>`;
}

/* Moves names down until none covers another. */
function apart(names) {
  let free = -Infinity;
  return [...names].sort((one, other) => one.at - other.at).map((one) => {
    const at = Math.max(one.at, free);
    free = at + 14 * one.name.split("|").length + 2;
    return { ...one, at };
  });
}

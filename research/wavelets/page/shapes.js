/* Heat maps, lines and planes. Pink is positive, blue is negative. */
const tint = (value, top) => (Math.abs(value) < 1e-3 ? "none" : `color-mix(in srgb, var(--${value > 0 ? "pos" : "neg"}) ${Math.round(12 + 88 * Math.min(1, Math.abs(value) / top))}%, var(--pane))`);

function drawHeat(rows, { cell = 24, top = 1, numbers = false, name = "" } = {}) {
  const [tall, wide] = [rows.length, rows[0].length];
  const cells = rows.flatMap((row, i) => row.map((value, j) => `<rect x="${j * cell + 0.7}" y="${i * cell + 0.7}" width="${cell - 1.4}" height="${cell - 1.4}" rx="${cell / 8}" fill="${tint(value, top)}" stroke="var(--soft)"/>`
    + (numbers && Math.abs(value) >= 0.005 ? `<text x="${(j + 0.5) * cell}" y="${(i + 0.5) * cell + 3}" text-anchor="middle">${minus(value.toFixed(2)).replace("0.", ".")}</text>` : "")));
  return `<svg class="heat" viewBox="0 0 ${wide * cell} ${tall * cell}" role="img" aria-label="${name}">${cells.join("")}</svg>`;
}

/* `lines` is [[values, color, width], ...]. `shade` marks the first steps. */
function drawLines(lines, { name, tall = 150, shade = 0 } = {}) {
  const wide = 640;
  const all = lines.flatMap(([values]) => values);
  const [low, high] = [Math.min(...all), Math.max(...all)];
  const steps = Math.max(...lines.map(([values]) => values.length)) - 1;
  const x = (step) => 6 + (step / steps) * (wide - 12);
  const y = (value) => 8 + ((high - value) / (high - low || 1)) * (tall - 16);
  const drawn = lines.map(([values, color, width]) => `<path d="M${values.map((value, step) => `${x(step).toFixed(1)} ${y(value).toFixed(1)}`).join("L")}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linejoin="round"/>`);
  return `<svg viewBox="0 0 ${wide} ${tall}" preserveAspectRatio="none" style="height:${tall}px" role="img" aria-label="${name}">${shade ? `<rect x="6" y="2" width="${x(shade) - 6}" height="${tall - 4}" rx="6" fill="var(--soft)" opacity=".6"/>` : ""}${drawn.join("")}</svg>`;
}

/* Eigenvalues around the circle of size 1. Rings are where the rhythms of the signal are. */
function drawPlane(values, rhythms, name) {
  const reach = 1.25;
  const at = (value) => 100 + (value / reach) * 94;
  const rings = rhythms.flatMap((rhythm) => [1, -1].map((side) => [Math.cos(2 * Math.PI * rhythm), side * Math.sin(2 * Math.PI * rhythm)])).map(([re, im]) => `<circle cx="${at(re)}" cy="${at(im)}" r="8" fill="none" stroke="var(--pick)" stroke-width="3"/>`);
  const dots = values.map(([re, im]) => `<circle cx="${at(re)}" cy="${at(-im)}" r="4" fill="var(--pos)"/>`);
  return `<svg viewBox="0 0 200 200" role="img" aria-label="${name}"><path d="M6 100H194M100 6V194" stroke="var(--soft)" stroke-width="2"/><circle cx="100" cy="100" r="${94 / reach}" fill="none" stroke="var(--mute)" stroke-dasharray="4 4"/>${rings.join("")}${dots.join("")}</svg>`;
}

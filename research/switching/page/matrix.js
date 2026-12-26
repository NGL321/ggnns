/* Matrices and columns of numbers as small grids: pink adds, blue subtracts, empty is 0. */
const tint = (value, top) => (value ? `color-mix(in srgb, var(--${value > 0 ? "pos" : "neg"}) ${Math.round(30 + 70 * Math.min(1, Math.abs(value) / top))}%, var(--bg))` : "none");
const brief = (value) => (Math.abs(value) >= 1e4 ? minus(value.toExponential(0)) : minus(+value.toFixed(Math.abs(value) < 10 && value % 1 ? 1 : 0)));

function drawGrid(rows, { cell = 22, shut = [], numbers = true, name = "" } = {}) {
  const [tall, wide] = [rows.length, rows[0].length];
  const top = Math.max(1, ...rows.flat().map(Math.abs));
  const cells = rows.flatMap((row, i) => row.map((value, j) => `<rect x="${j * cell + 1}" y="${i * cell + 1}" width="${cell - 2}" height="${cell - 2}" rx="3" fill="${tint(value, top)}" stroke="var(--soft)"/>`
    + (value && numbers ? `<text x="${(j + 0.5) * cell}" y="${(i + 0.5) * cell + 4}" text-anchor="middle">${brief(value)}</text>` : "")));
  const bars = shut.map((row) => `<path d="M1 ${(row + 0.5) * cell}H${wide * cell - 1}" stroke="var(--switch)" stroke-width="4" stroke-linecap="round"/>`);
  return `<svg class="grid" width="${wide * cell}" height="${tall * cell}" viewBox="0 0 ${wide * cell} ${tall * cell}" role="img" aria-label="${name}">${cells.join("")}${bars.join("")}</svg>`;
}

const timesVector = (matrix, vector) => matrix.map((row) => row.reduce((sum, weight, j) => sum + weight * vector[j], 0));
const timesMatrix = (one, other) => one.map((row) => other[0].map((_, j) => row.reduce((sum, weight, k) => sum + weight * other[k][j], 0)));
const without = (matrix, shut) => matrix.map((row, i) => (shut >> i) & 1 ? row.map(() => 0) : row);
const rowsShut = (matrix, shut) => matrix.map((_, i) => i).filter((i) => (shut >> i) & 1);

/* Eigenvalues as dots around the circle of size 1. `sets` is [[values, color, radius], ...]. */
function drawPlane(sets, name) {
  const all = sets.flatMap(([values]) => values);
  const reach = Math.max(1.15, ...all.map(([re, im]) => Math.hypot(re, im) * 1.08));
  const at = (value) => 80 + (value / reach) * 74;
  const dots = sets.flatMap(([values, color, size]) => values.map(([re, im]) => `<circle cx="${at(re)}" cy="${at(-im)}" r="${size}" fill="${color}" fill-opacity=".8"/>`));
  return `<svg viewBox="0 0 160 160" role="img" aria-label="${name}: ${all.map(([re, im]) => `${re} ${im < 0 ? "−" : "+"} ${Math.abs(im)}i`).join(", ")}"><path d="M4 80H156M80 4V156" stroke="var(--soft)" stroke-width="2"/><circle cx="80" cy="80" r="${74 / reach}" fill="none" stroke="var(--mute)" stroke-dasharray="4 4"/>${dots.join("")}</svg>`;
}

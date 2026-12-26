/* A chart of lines over time. Each line is {values, color, width, dots}. `marks` are [step, text], `middle` is the value in the
   middle of the chart, and `least` the smallest distance from it to the edge. */
function drawLines(lines, { tall = 130, name = "", marks = [], least = 1, middle = 0 } = {}) {
  const wide = 340;
  const floor = tall - (marks.length ? 18 : 4); // the texts have a line of their own
  const steps = Math.max(...lines.map(({ values }) => values.length));
  const far = lines.flatMap(({ values }) => values.map((value) => Math.abs(value - middle))).filter(Number.isFinite);
  const reach = Math.min(12, Math.max(least, ...far));
  const x = (step) => 6 + (step * (wide - 12)) / (steps - 1);
  const y = (value) => (floor + 4) / 2 - (Math.max(-1.05, Math.min(1.05, (value - middle) / reach)) * (floor - 12)) / 2;
  const drawn = lines.map(({ values, color, width = 2, dots = false }) =>
    dots
      ? values.map((value, step) => `<circle cx="${x(step).toFixed(1)}" cy="${y(value).toFixed(1)}" r="1.6" fill="${color}"/>`).join("")
      : `<path d="M${values.map((value, step) => `${x(step).toFixed(1)} ${y(value).toFixed(1)}`).join("L")}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linejoin="round"/>`);
  const flags = marks.map(([step, text]) => `<path d="M${x(step)} 4V${tall}" stroke="var(--mute)" stroke-width="1" stroke-dasharray="3 3"/><text x="${x(step) + 4}" y="${tall - 3}">${text}</text>`);
  const zero = Math.abs(middle) < reach ? `<path d="M4 ${y(0)}H${wide - 4}" stroke="var(--soft)" stroke-width="2"/>` : "";
  return `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="${name}">${zero}${flags.join("")}${drawn.join("")}</svg>`;
}

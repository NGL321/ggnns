/* A line of numbers over time: a stem for every step, pink above zero and blue below.
   `marks` puts a gold mark under every step with a signal, `faint` numbers are drawn as rings, and `dot` is the size of a dot. */
function drawTrace(said, { marks = [], faint = [], name = "Readout", tall = 98, dot = 4 } = {}) {
  const shown = [...said, ...faint];
  const [low, high] = [Math.min(0, ...shown), Math.max(1, ...shown)];
  const wide = 320;
  const x = (step) => 10 + (step * (wide - 20)) / Math.max(1, said.length - 1);
  const y = (value) => 20 + ((high - value) * (tall - 34)) / (high - low);
  const tone = (value) => (value < 0 ? "var(--neg)" : value ? "var(--pos)" : "var(--mute)");
  const stems = said.map((value, step) => `<path d="M${x(step)} ${y(0)}V${y(value)}" stroke="${tone(value)}" stroke-width="${0.75 * dot}" stroke-linecap="round"/><circle cx="${x(step)}" cy="${y(value)}" r="${value ? dot : dot / 2}" fill="${tone(value)}"/>`);
  const rings = faint.map((value, step) => `<circle cx="${x(step)}" cy="${y(value)}" r="6.5" fill="none" stroke="var(--ink)" stroke-width="1.4"/>`);
  const signals = marks.map((on, step) => (on ? `<rect x="${x(step) - 4}" y="${tall - 7}" width="8" height="5" rx="2" fill="var(--pick)"/>` : ""));
  const top = Math.max(...shown.map(Math.abs));
  return `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="${name}: ${said.slice(0, 40).join(", ")}"><path d="M8 ${y(0)}H${wide - 8}" stroke="var(--soft)" stroke-width="2"/>${stems.join("")}${rings.join("")}${signals.join("")}
    <text x="${wide - 8}" y="10" text-anchor="end">${top > 1 ? `up to ${top.toLocaleString("en-US", { maximumFractionDigits: 2 })}` : ""}</text></svg>`;
}

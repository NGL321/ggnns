/* Small charts for one polymer. */
const signalColor = { A: "var(--pos)", B: "var(--neg)" };

/* Bits to keep after each step. `values` stops where there were too many situations to go on. */
function drawBits(values) {
  const [wide, tall, left, bottom] = [340, 170, 30, 26];
  const most = Math.max(2, Math.ceil(Math.max(...values)));
  const x = (step) => left + (step / 20) * (wide - left - 10);
  const y = (bits) => tall - bottom - (bits / most) * (tall - bottom - 12);
  const lines = [...Array(5)].map((_, i) => Math.round((most * i) / 4 * 10) / 10).filter((bits, i, all) => all.indexOf(bits) === i);
  const grid = lines.map((bits) => `<path d="M${left} ${y(bits)}H${wide - 10}" stroke="var(--soft)"/><text x="${left - 5}" y="${y(bits) + 4}" text-anchor="end">${bits}</text>`);
  const marks = [0, 5, 10, 15, 20].map((step) => `<text x="${x(step)}" y="${tall - 8}" text-anchor="middle">${step}</text>`);
  const dots = values.map((bits, step) => `<circle cx="${x(step)}" cy="${y(bits)}" r="3.5" fill="var(--pick)"/>`);
  return `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="Bits to keep after 0 to ${values.length - 1} steps: ${values.join(", ")}">${grid.join("")}${marks.join("")}<path d="M${values.map((bits, step) => `${x(step)} ${y(bits)}`).join("L")}" fill="none" stroke="var(--pick)" stroke-width="2.5"/>${dots.join("")}</svg>`;
}

/* One pair of bars for each step back, the newest on the right. `most` is the height of a full bar. */
function drawPast({ A, B }, { most = 1, name, unit = "" }) {
  const [wide, tall, bottom] = [340, 130, 26];
  const steps = A.length;
  const slot = (wide - 12) / steps;
  const height = (value) => (value / most) * (tall - bottom - 18);
  const bar = (value, back, place, letter) => {
    const width = Math.max(3, slot * 0.36);
    const left = 6 + (steps - 1 - back) * slot + slot / 2 + (place ? 1 : -1 - width);
    const tallness = value > 0 ? Math.max(1.5, height(value)) : 0;
    return `<rect x="${left}" y="${tall - bottom - tallness}" width="${width}" height="${tallness}" rx="1.5" fill="${signalColor[letter]}"/>`;
  };
  const bars = A.map((_, back) => bar(A[back], back, 0, "A") + bar(B[back], back, 1, "B"));
  const marks = [0, Math.floor(steps / 2) - 1, steps - 1].map((back) => `<text x="${6 + (steps - 1 - back) * slot + slot / 2}" y="${tall - 8}" text-anchor="${back ? (back === steps - 1 ? "start" : "middle") : "end"}">${back ? `${back + 1} steps ago` : "last step"}</text>`);
  const top = Math.max(...A, ...B);
  return `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="${name}. A, newest first: ${A.join(", ")}. B: ${B.join(", ")}"><path d="M6 ${tall - bottom}H${wide - 6}" stroke="var(--soft)" stroke-width="2"/>${bars.join("")}${marks.join("")}<text x="${wide - 6}" y="12" text-anchor="end">${top > 0 ? `at most ${unit === "%" ? `${Math.round(top * 100)}%` : `${top} ${unit}`}` : "never"}</text></svg>`;
}

/* What the readout's bits come from. */
function drawShares({ A, B, both }) {
  const all = A + B + both;
  if (all < 1e-6) return `<p class="note">After 8 steps it always says the same.</p>`;
  const parts = [[A, "var(--pos)", "A alone"], [B, "var(--neg)", "B alone"], [both, "var(--mute)", "only both together"]].filter(([bits]) => bits > 0.0005);
  return `<div class="shares">${parts.map(([bits, color]) => `<i style="flex:${bits / all};background:${color}"></i>`).join("")}</div>`
    + `<ul class="legend">${parts.map(([bits, color, name]) => `<li><i style="background:${color}"></i>${name}: ${bits.toFixed(2)} bits</li>`).join("")}</ul>`;
}

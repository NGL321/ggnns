/* How many states come up within so many steps, on two logarithmic axes: a power of time is a straight line. */
function drawGrowth() {
  const [wide, tall, left, bottom] = [340, 250, 44, 30];
  const [lastStep, most] = [60, 60000];
  const x = (step) => left + (Math.log(step) / Math.log(lastStep)) * (wide - left - 12);
  const y = (count) => tall - bottom - (Math.log(count) / Math.log(most)) * (tall - bottom - 14);
  const tones = ["var(--mute)", "var(--keeper)", "var(--turner)", "var(--neg)", "var(--pos)"];
  const lines = GROWTH.map(({ met }, place) => `<path d="M${met.map((count, step) => (step ? [x(step), y(count)] : null)).filter(Boolean).map((one) => one.map((part) => part.toFixed(1))).join("L")}" fill="none" stroke="${tones[place]}" stroke-width="3" stroke-linejoin="round"/>`);
  const steps = [1, 3, 10, 30, 60].map((step) => `<text x="${x(step)}" y="${tall - 10}" text-anchor="middle">${step}</text>`);
  const counts = [1, 10, 100, 1000, 10000].map((count) => `<text x="${left - 8}" y="${y(count) + 4}" text-anchor="end">${count >= 1000 ? `${count / 1000}k` : count}</text><path d="M${left} ${y(count)}H${wide - 8}" stroke="var(--soft)"/>`);
  byId("growth").innerHTML = `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="${GROWTH.map(({ name, met }) => `${name}: ${met.at(-1)} states after ${met.length - 1} steps`).join("; ")}">${counts.join("")}${steps.join("")}${lines.join("")}</svg>`;
  byId("growthkey").innerHTML = GROWTH.map(({ name, label }, place) => `<li><i style="background:${tones[place]}"></i><span><b>${label}</b> ${name}</span></li>`).join("");
}

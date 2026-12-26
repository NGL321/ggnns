/* What a loop still holds of a 1 after a number of steps, for strengths close to 1. */
function drawExact() {
  const steps = Math.round(10 ** Number(byId("steps").value));
  const [wide, tall] = [340, 190];
  const x = (strength) => ((strength - 0.9) / 0.2) * (wide - 20) + 10;
  const y = (left) => 158 - Math.min(2.3, left) * 62;
  const points = Array.from({ length: 401 }, (_, i) => 0.9 + (0.2 * i) / 400);
  const line = points.map((strength) => [x(strength), y(strength ** steps)]).filter(([, height], i, all) => height > y(2.29) || (all[i - 1] && all[i - 1][1] > y(2.29)));
  const [low, high] = [0.9 ** (1 / steps), 1.1 ** (1 / steps)];
  const slack = (Math.min(high - 1, 1 - low) * 100).toPrecision(1);
  byId("exact").innerHTML = `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="What is left after ${steps} steps">
    <rect x="${x(low)}" y="8" width="${Math.max(0.8, x(high) - x(low))}" height="150" fill="var(--pick)" opacity=".55"/>
    <path d="M10 ${y(0)}H${wide - 10}M10 ${y(1)}H${wide - 10}" stroke="var(--soft)" stroke-width="2"/>
    <path d="M${line.map((point) => point.join(" ")).join("L")}" fill="none" stroke="var(--pos)" stroke-width="3" stroke-linejoin="round"/>
    <text x="10" y="${y(1) - 6}">all of it</text><text x="10" y="${y(0) - 6}">nothing</text>
    ${[0.9, 0.95, 1, 1.05, 1.1].map((value) => `<text x="${x(value)}" y="178" text-anchor="middle">${value}</text>`).join("")}</svg>`;
  byId("exactsays").innerHTML = `To keep an amount within 10% for <strong>${steps.toLocaleString("en-US")} steps</strong>, the loop has to be exact to about <strong>${Number(slack)}%</strong>.`;
}

function startExact() {
  byId("steps").addEventListener("input", drawExact);
  drawExact();
}

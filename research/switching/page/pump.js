/* Four monomers: two mixers that each hear themselves, and feed each other through a switch. A shuts one, B the other. */
const PUMP = [[1, 0, 0, 1], [0, -1, -1, 0], [1, 0, 0, 0], [0, 1, 0, 0]];
const PUMP_STEPS = 24;
const plans = { nothing: [0], A: [4], B: [8], both: [12], turns: [8, 4] }; // which rows are shut, step by step

function runPump(plan) {
  let values = [1, 0, 0, 0];
  const said = [values[0]];
  for (let step = 0; step < PUMP_STEPS; step++) {
    values = timesVector(without(PUMP, plan[step % plan.length]), values).map((value, i) => (i > 1 ? Math.max(0, value) : value));
    said.push(values[0]);
  }
  return said;
}

function showPump(name) {
  const said = runPump(plans[name]);
  const top = Math.max(...said.map(Math.abs));
  byId("pumptrace").innerHTML = drawTrace(said, { name: "First mixer" });
  byId("pumpsays").textContent = name === "turns" ? `Now it runs away. After ${PUMP_STEPS} steps the first mixer is at ${minus(said.at(-1))}.` : `Nothing grows. The first mixer never gets above ${top}.`;
  pressOne(document.querySelectorAll("[data-pump]"), (button) => button.dataset.pump === name);
}

function drawPump() {
  const disc = (x, y, kind, ring) => `${ring ? `<circle cx="${x}" cy="${y}" r="19.5" fill="none" stroke="var(--ink)" stroke-width="1.4"/>` : ""}<circle cx="${x}" cy="${y}" r="15" fill="var(--${kind})"/>`;
  const wire = (path, color, x, y, turn) => `<path d="${path}" fill="none" stroke="var(--${color})" stroke-width="2"/><path d="M5 0L-4 -4.2V4.2z" fill="var(--${color})" transform="translate(${x} ${y}) rotate(${turn})"/>`;
  const control = (x1, y1, x2, y2) => `<path d="M${x1} ${y1}L${x2} ${y2}" stroke="var(--switch)" stroke-width="2"/><circle cx="${x2}" cy="${y2}" r="4" fill="var(--switch)"/>`;
  return `<svg viewBox="0 -24 260 198" role="img" aria-label="A ring of two mixers and two switches">
    ${wire("M186 60Q170 30 150 31", "pos", 151, 31, 183)}${wire("M112 31Q90 32 77 58", "neg", 78, 56, 118)}${wire("M77 92Q90 118 112 119", "pos", 110, 119, 3)}${wire("M150 119Q172 118 187 92", "pos", 186, 94, -62)}
    ${wire("M212 66C250 50 250 100 214 85", "pos", 216, 86, 205)}${wire("M54 66C14 50 14 100 52 84", "neg", 50, 85, -22)}
    ${control(131, -8, 131, 12)}${control(131, 158, 131, 138)}
    ${disc(195, 75, "mixer", true)}${disc(131, 31, "switch")}${disc(68, 75, "mixer")}${disc(131, 119, "switch")}
    <text x="131" y="-12" text-anchor="middle">A</text><text x="131" y="171" text-anchor="middle">B</text></svg>`;
}

function startPump() {
  byId("pumpdrawing").innerHTML = drawPump();
  for (const button of document.querySelectorAll("[data-pump]")) button.addEventListener("click", () => showPump(button.dataset.pump));
  showPump("turns");
}

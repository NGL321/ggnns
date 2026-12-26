/* A loop with a gate in it. A value stays only if the gate is open every time it comes by. */
const strobe = { steps: 4, gate: [1, 1, 0, 1] };

const survives = (value) => {
  for (let time = value, seen = 0; seen < strobe.gate.length; time += strobe.steps, seen++) if (!strobe.gate[time % strobe.gate.length]) return false;
  return true;
};

function showLoop() {
  const { steps, gate } = strobe;
  const values = [...Array(steps).keys()];
  const kept = values.filter(survives).length;
  const at = (turn, far) => [90 + far * Math.sin(turn * 2 * Math.PI), 90 - far * Math.cos(turn * 2 * Math.PI)];
  const dots = values.map((value) => {
    const [x, y] = at(value / steps, 58);
    return `<circle cx="${x}" cy="${y}" r="13" fill="${survives(value) ? "var(--pos)" : "var(--bg)"}" stroke="${survives(value) ? "var(--pos)" : "var(--mute)"}" stroke-width="2"/><text x="${x}" y="${y + 4}" text-anchor="middle" style="fill:${survives(value) ? "var(--bg)" : "var(--mute)"}">${value + 1}</text>`;
  });
  byId("loopring").innerHTML = `<svg viewBox="0 0 180 180" role="img" aria-label="${kept} of ${steps} values stay"><circle cx="90" cy="90" r="58" fill="none" stroke="var(--soft)" stroke-width="5"/><path d="M90 8V44" stroke="var(--switch)" stroke-width="5" stroke-linecap="round"/>${dots.join("")}<text x="90" y="95" text-anchor="middle" style="font-size:15px;fill:var(--ink)">${kept} of ${steps}</text></svg>`;
  byId("gate").innerHTML = gate.map((open, step) => `<button type="button" data-step="${step}" aria-pressed="${Boolean(open)}">${open ? "open" : "shut"}</button>`).join("");
  const alike = kept === 0 ? "The film erases everything." : kept === steps ? "The film keeps everything." : `The film keeps ${kept} of ${steps} values.`;
  byId("loopsays").textContent = `Each frame alone keeps everything or nothing. ${alike}`;
  pressOne(document.querySelectorAll("[data-loop]"), (button) => Number(button.dataset.loop) === steps);
}

function startLoop() {
  for (const button of document.querySelectorAll("[data-loop]")) button.addEventListener("click", () => ((strobe.steps = Number(button.dataset.loop)), showLoop()));
  byId("gate").addEventListener("click", ({ target }) => {
    if (!target.dataset.step) return;
    strobe.gate[target.dataset.step] ^= 1;
    showLoop();
  });
  byId("longer").addEventListener("click", () => (strobe.gate.length < 8 && strobe.gate.push(1), showLoop()));
  byId("shorter").addEventListener("click", () => (strobe.gate.length > 1 && strobe.gate.pop(), showLoop()));
  showLoop();
}

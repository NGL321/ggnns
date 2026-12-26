/* Turn one dial: everything that the readout visits, for every strength. */
const FAR = 3.2;
const COLUMNS = 480;
const chosen = { polymer: DIALS[0], strength: 1, setting: "A", softness: 0 };
const turnedTo = (polymer, strength) => signs(polymer).map((sign, wire) => (wire === polymer.dial ? strength : sign));
const strengthAt = (column) => ((column + 0.5) / COLUMNS) * 2 * FAR - FAR;

/* For each strength: the readouts after it has settled. Empty if it runs away. */
const visited = remembering((polymer, setting, settle = 700, shown = 110) =>
  Array.from({ length: COLUMNS }, (_, column) => {
    const run = new Run(polymer, turnedTo(polymer, strengthAt(column)));
    const said = [];
    for (let step = 0; step < settle + shown; step++) {
      const value = run.step(HELD[setting]);
      if (run.largest() > 1e5) return [];
      if (step >= settle) said.push(value);
    }
    return said;
  }));

function drawVisited() {
  const { polymer, setting, strength } = chosen;
  const columns = visited(`${polymer.name} ${setting}`, polymer, setting);
  const [low, high] = heights(columns);
  const [pen, wide, tall] = prepareCanvas(byId("visited"), 260);
  const floor = tall - 22;
  const x = (value) => ((value + FAR) / (2 * FAR)) * wide;
  const y = (value) => 8 + ((high - value) / (high - low)) * (floor - 14);
  pen.fillStyle = color("--soft");
  for (const [from, to] of stretches(columns.map((said) => !said.length))) pen.fillRect((from / COLUMNS) * wide, 0, ((to - from) / COLUMNS) * wide, floor);
  pen.fillRect(0, y(0) - 0.75, wide, 1.5);
  markOnes(pen, x, floor);
  pen.fillStyle = color("--ink");
  columns.forEach((said, column) => {
    for (const row of new Set(said.map((value) => Math.round(y(value) * 2) / 2)))
      if (row > 0 && row < floor) pen.fillRect((column / COLUMNS) * wide, row - 0.8, Math.max(1.2, wide / COLUMNS), 1.6);
  });
  markChosen(pen, x(strength), floor);
  writeScale(pen, x, tall);
}

/* What the chart has room for. A few strengths lead to huge values, and those are cut off. */
function heights(columns) {
  const kept = columns.filter((said) => said.length);
  const at = (values, share) => values.sort((one, other) => one - other)[Math.round(share * (values.length - 1))] ?? 0;
  return [Math.min(-0.2, at(kept.map((said) => Math.min(...said)), 0.08) * 1.2), Math.max(0.5, at(kept.map((said) => Math.max(...said)), 0.92) * 1.2)];
}

function markOnes(pen, x, floor) {
  pen.fillStyle = color("--pick");
  for (const one of [-1, 1]) pen.fillRect(x(one) - 1.5, 0, 3, floor);
}

function markChosen(pen, place, floor) {
  pen.fillStyle = color("--pos");
  pen.fillRect(place - 1, 0, 2, floor);
}

function writeScale(pen, x, tall) {
  pen.fillStyle = color("--mute");
  pen.textAlign = "center";
  for (const value of [-3, -2, -1, 0, 1, 2, 3]) pen.fillText(minus(value), x(value), tall - 6);
}

function describeDial() {
  const { polymer, strength, setting } = chosen;
  const strengths = turnedTo(polymer, strength);
  byId("dialsays").innerHTML = `At <strong>${minus(strength.toFixed(2))}</strong> it <strong>${inWords(endsUp(polymer, strengths, setting))}</strong> while ${setting === "nothing" ? "nothing is on" : `${setting} ${setting === "A and B" ? "are" : "is"} on`}.`;
  byId("dialtrace").innerHTML = drawTrace(saysWhile(polymer, strengths, setting), { name: "Readout over 64 steps", dot: 2.2 });
}

function showDial(changed = {}) {
  Object.assign(chosen, changed);
  if (changed.polymer) {
    Object.assign(chosen, { setting: changed.polymer.setting, strength: changed.polymer.start });
    byId("strength").value = chosen.strength;
    byId("dialdrawing").innerHTML = drawPolymer(changed.polymer, { labels: true, dials: [changed.polymer.dial] });
    byId("dialnote").textContent = changed.polymer.note;
    for (const list of document.querySelectorAll(".dialpolymer")) list.value = DIALS.indexOf(changed.polymer);
  }
  pressOne(document.querySelectorAll("[data-held]"), (button) => button.dataset.held === chosen.setting);
  pressOne(document.querySelectorAll("[data-soft]"), (button) => Number(button.dataset.soft) === chosen.softness);
  drawVisited();
  drawLoss();
  describeDial();
}

function startDial() {
  for (const list of document.querySelectorAll(".dialpolymer")) {
    list.innerHTML = DIALS.map((one, place) => `<option value="${place}">${one.name}</option>`).join("");
    list.addEventListener("change", () => showDial({ polymer: DIALS[list.value] }));
  }
  for (const button of document.querySelectorAll("[data-dialstep]"))
    button.addEventListener("click", () => showDial({ polymer: DIALS[(DIALS.indexOf(chosen.polymer) + Number(button.dataset.dialstep) + DIALS.length) % DIALS.length] }));
  byId("strength").addEventListener("input", (event) => showDial({ strength: Number(event.target.value) }));
  for (const button of document.querySelectorAll("[data-held]")) button.addEventListener("click", () => showDial({ setting: button.dataset.held }));
  for (const button of document.querySelectorAll("[data-soft]")) button.addEventListener("click", () => showDial({ softness: Number(button.dataset.soft) }));
  for (const id of ["visited", "loss"])
    byId(id).addEventListener("pointerdown", (event) => {
      const box = event.currentTarget.getBoundingClientRect();
      byId("strength").value = ((event.clientX - box.left) / box.width) * 2 * FAR - FAR;
      showDial({ strength: Number(byId("strength").value) });
    });
  showDial({ polymer: DIALS[0] });
}

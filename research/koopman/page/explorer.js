/* A polymer and its linear version, step by step on the same signals. */
const SHOWN = 24;
const run = { polymer: null, state: null, values: null, said: [], linear: [], settings: [], count: 0, wrong: 0, playing: null };

function restart() {
  run.state = run.polymer.kinds.map(() => [0, 0]);
  run.values = [...run.polymer.start];
  Object.assign(run, { said: [], linear: [], settings: [], count: 0, wrong: 0 });
}

function hear(setting) {
  run.state = stepOnOff(run.polymer, run.state, setting);
  run.values = times(run.polymer.matrices[setting], run.values);
  const [said, linear] = [run.state[0][0], times([run.polymer.readout], run.values)[0]];
  run.count++;
  run.wrong += Math.abs(said - linear) > 1e-6 * Math.max(1, Math.abs(said)) ? 1 : 0;
  run.said.push(said);
  run.linear.push(linear);
  run.settings.push(setting);
  for (const list of [run.said, run.linear, run.settings]) if (list.length > SHOWN) list.shift();
}

function showRun() {
  const last = run.settings.at(-1);
  const pad = Array(SHOWN - run.said.length).fill(0);
  byId("trace").innerHTML = drawTrace([...run.said, ...pad], { marks: run.settings.map((setting) => setting > 0), faint: run.linear });
  byId("agree").textContent = !run.count ? "Send a few steps. The rings are what the matrices say." : run.wrong ? `They disagree in ${plural(run.wrong, "step")}.` : `The polymer and the matrices say the same in all ${plural(run.count, "step")}.`;
  byId("slices").innerHTML = run.polymer.matrices.map((matrix, setting) => drawSlice(matrix, setting === last, SETTING_NAMES[setting])).join("");
  byId("values").innerHTML = run.polymer.measurements.map((word, place) => `<tr><td>${nameMeasurement(word)}</td><td><b>${minus(+run.values[place].toFixed(2))}</b></td></tr>`).join("");
}

function pick(number) {
  run.polymer = POLYMERS[(number + POLYMERS.length) % POLYMERS.length];
  byId("polymer").value = String(POLYMERS.indexOf(run.polymer));
  byId("drawing").innerHTML = drawPolymer(run.polymer, { labels: true });
  const size = run.polymer.measurements.length;
  byId("size").textContent = `${plural(size, "number")}, four matrices of ${size} × ${size}. They never change.`;
  byId("eigen").innerHTML = run.polymer.eigenvalues.map((text, setting) => `<tr><td>${SETTING_NAMES[setting]}</td><td>${text}</td></tr>`).join("");
  restart();
  showRun();
}

function play() {
  clearInterval(run.playing);
  run.playing = run.playing ? null : setInterval(() => (hear(Math.floor(Math.random() * 4)), showRun()), 420);
  byId("play").textContent = run.playing ? "Stop" : "Toss coins";
}

function startExplorer() {
  const groups = Map.groupBy ? Map.groupBy(POLYMERS, ({ kinds }) => kinds.length) : POLYMERS.reduce((map, one) => map.set(one.kinds.length, [...(map.get(one.kinds.length) ?? []), one]), new Map());
  for (const [size, some] of groups) {
    const group = document.createElement("optgroup");
    group.label = plural(size, "monomer");
    for (const one of some) group.append(new Option(one.name, POLYMERS.indexOf(one)));
    byId("polymer").append(group);
  }
  byId("polymer").addEventListener("change", ({ target }) => pick(Number(target.value)));
  byId("before").addEventListener("click", () => pick(Number(byId("polymer").value) - 1));
  byId("after").addEventListener("click", () => pick(Number(byId("polymer").value) + 1));
  for (const button of document.querySelectorAll("[data-setting]")) button.addEventListener("click", () => (hear(Number(button.dataset.setting)), showRun()));
  byId("play").addEventListener("click", play);
  byId("again").addEventListener("click", () => (restart(), showRun()));
  for (const button of document.querySelectorAll("[data-show]"))
    button.addEventListener("click", () => {
      pick(POLYMERS.findIndex(({ name }) => name === button.dataset.show));
      byId("explorer").scrollIntoView({ behavior: "smooth" });
    });
  pick(Math.max(0, POLYMERS.findIndex(({ name }) => name === "relay(switch(A, ↩relay))")));
  for (const setting of [1, 1, 1, 1, 1, 1, 1, 1, 0, 0]) hear(setting);
  showRun();
}

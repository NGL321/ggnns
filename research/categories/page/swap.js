/* Two ways to say "not A". For on and off they're the same, but behind a keeper they aren't. */
const NOTS = [
  { name: "mixer(−A, on)", kinds: ["mixer"], wires: [["A", 0, -1], ["on", 0, 1]] },
  { name: "switch(on, A)", kinds: ["switch"], wires: [["on", 0, 1], ["A", 0, "control"]] },
];

/* The same polymer, but a keeper hears A first. */
const behindAKeeper = ({ name, kinds, wires }) => ({
  name: name.replace("A", "keeper(A)"),
  kinds: [...kinds, "keeper"],
  wires: [...wires.map(([source, ...rest]) => [source === "A" ? [1, 0] : source, ...rest]), ["A", 1, 1]],
});

function drawSwap() {
  const signals = [0, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0].map((a) => [a, 0]);
  const says = (polymer) => runPolymer(polymer, signals).map((now) => now[0][0]);
  const column = (polymer) => `<div class="pane"><div class="drawing">${drawPolymer(polymer, { labels: true })}</div><p><code>${polymer.name}</code></p><div class="chart">${drawTrace(says(polymer), { marks: signals.map(([a]) => a), name: "Readout" })}</div></div>`;
  byId("swapalone").innerHTML = NOTS.map(column).join("");
  byId("swapbehind").innerHTML = NOTS.map(behindAKeeper).map(column).join("");
}

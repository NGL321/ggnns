/* What came out, as lines. The numbers are in data.js. */
const percent = (value) => `${value}%`;
const inPercent = (points) => points.map(([one, share]) => [one, 100 * share]);

function drawCharts() {
  byId("clutterchart").innerHTML = drawLines(
    [
      { name: "found up to|here", tone: "--pick", points: inPercent(RESULTS.clutter.found) },
      { name: "on/off parts|still work", tone: "--switch", points: inPercent(RESULTS.clutter["on/off"]) },
      { name: "parts that pass|amounts on", tone: "--mixer", points: inPercent(RESULTS.clutter["passes amounts on"]) },
      { name: "parts that hold|amounts", tone: "--turner", points: inPercent(RESULTS.clutter["holds amounts"]) },
    ],
    {
      x: { name: "Neurons", from: 30, to: 3000, factors: true, room: 102, ticks: [[30, "30"], [100, "100"], [300, "300"], [1000, "1,000"], [3000, "3,000"]] },
      y: { from: 0.2, to: 30, factors: true, ticks: [0.3, 1, 3, 10, 30].map((value) => [value, percent(value)]) },
    },
  );
  byId("copieschart").innerHTML = drawLines(
    [
      { name: "found up to|here", tone: "--pick", points: inPercent(RESULTS.copies.found) },
      { name: "on/off parts|still work", tone: "--switch", points: inPercent(RESULTS.copies["on/off"]) },
      { name: "", tone: "--mute", dashed: true, points: [[4, 100 * RESULTS.copies.single], [64, 100 * RESULTS.copies.single]] },
    ],
    {
      x: { name: "Layers. The dotted line is for a single copy.", from: 4, to: 64, factors: true, ticks: [4, 8, 16, 32, 64].map((value) => [value, value]) },
      y: { from: 0, to: 45, ticks: [0, 15, 30, 45].map((value) => [value, percent(value)]) },
      tall: 220,
    },
  );
  byId("sharingchart").innerHTML = drawLines(
    RESULTS.sharing.map(({ neurons, points }, place) => ({ name: `${neurons.toLocaleString("en-US")}|neurons`, tone: ["--switch", "--mixer", "--turner"][place], points: inPercent(points) })),
    {
      x: { name: "Teams that each neuron is in", from: 0.5, to: 8, factors: true, ticks: [[0.5, "½"], ...[1, 2, 3, 4, 6, 8].map((value) => [value, value])] },
      y: { from: 0, to: 100, ticks: [0, 50, 100].map((value) => [value, percent(value)]) },
      tall: 220,
    },
  );
}

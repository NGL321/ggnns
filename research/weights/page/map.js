/* Two dials at once. Every square is a pair of strengths, colored by what the polymer ends up doing. */
const shown = { map: MAPS[0], first: 1, second: 1 };

/* Each row holds [what it ends up doing, how many squares], in the numbers of `endsUp`. */
const readMap = remembering((map) => map.rows.map((row) => {
  const cells = [];
  for (const [end, count] of row) for (let i = 0; i < count; i++) cells.push(end);
  return cells;
}));

const RAMP = [[2, "--r2"], [3, "--r3"], [4, "--r4"], [5, "--r5"], [6, "--r6"], [8, "--r8"], [12, "--r12"], [Infinity, "--r99"]];
const TONES = { 1: "--rest", 0: "--pos", "-1": "--away", "-2": "--r99", "-3": "--away" };
const toneOf = (end) => TONES[end] ?? RAMP.find(([most]) => end <= most)[1];

/* The map with one pixel for each square. Enlarged afterwards, it has no seams. */
function smallMap(cells) {
  const small = document.createElement("canvas");
  small.width = small.height = cells.length;
  const pen = small.getContext("2d");
  const colors = {};
  cells.forEach((row, j) =>
    row.forEach((end, i) => {
      const name = toneOf(end);
      pen.fillStyle = colors[name] ??= color(name);
      pen.fillRect(i, cells.length - 1 - j, 1, 1);
    }));
  return small;
}

function drawMap() {
  const { map, first, second } = shown;
  const canvas = byId("map");
  const [pen, wide] = prepareCanvas(canvas, canvas.clientWidth || 400);
  pen.imageSmoothingEnabled = false;
  pen.drawImage(smallMap(readMap(map.name, map)), 0, 0, wide, wide);
  const spot = (value) => ((value + map.reach) / (2 * map.reach)) * wide;
  pen.lineWidth = 3;
  for (const one of [-1, 1])
    for (const other of [-1, 1]) {
      pen.strokeStyle = color("--ink");
      pen.fillStyle = color("--pick");
      pen.beginPath();
      pen.arc(spot(one), wide - spot(other), 6, 0, 7);
      pen.stroke();
      pen.fill();
    }
  pen.strokeStyle = color("--ink");
  pen.lineWidth = 2;
  pen.beginPath();
  pen.arc(spot(first), wide - spot(second), 11, 0, 7);
  pen.stroke();
}

function describeMap() {
  const { map, first, second } = shown;
  const strengths = signs(map);
  [strengths[map.dials[0]], strengths[map.dials[1]]] = [first, second];
  const end = endsUp(map, strengths, map.setting);
  byId("mapsays").innerHTML = `Across <strong>${minus(first.toFixed(2))}</strong>, up <strong>${minus(second.toFixed(2))}</strong>: it <strong>${inWords(end)}</strong>.`;
  byId("maptrace").innerHTML = drawTrace(saysWhile(map, strengths, map.setting), { name: "Readout over 64 steps", dot: 2.2 });
}

function showMap(changed) {
  Object.assign(shown, changed);
  if (changed.map) {
    [shown.first, shown.second] = changed.map.start;
    byId("mapdrawing").innerHTML = drawPolymer(changed.map, { labels: true, dials: changed.map.dials });
    byId("mapnote").textContent = changed.map.note;
    byId("mapheld").textContent = changed.map.setting === "nothing" ? "Nothing is on, apart from the steady push." : `${changed.map.setting} stays on.`;
  }
  drawMap();
  describeMap();
}

function startMap() {
  const list = byId("mappolymer");
  list.innerHTML = MAPS.map((one, place) => `<option value="${place}">${one.name}</option>`).join("");
  list.addEventListener("change", () => showMap({ map: MAPS[list.value] }));
  for (const [id, step] of [["mapbefore", -1], ["mapafter", 1]])
    byId(id).addEventListener("click", () => {
      list.value = (Number(list.value) + step + MAPS.length) % MAPS.length;
      showMap({ map: MAPS[list.value] });
    });
  const canvas = byId("map");
  const point = (event) => {
    const box = canvas.getBoundingClientRect();
    const place = (share) => Math.max(-1, Math.min(1, share * 2 - 1)) * shown.map.reach;
    showMap({ first: place((event.clientX - box.left) / box.width), second: place(1 - (event.clientY - box.top) / box.height) });
  };
  canvas.addEventListener("pointerdown", point);
  canvas.addEventListener("pointermove", (event) => event.buttons && event.pointerType === "mouse" && point(event));
  canvas.addEventListener("keydown", (event) => {
    const step = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[event.key];
    if (!step) return;
    event.preventDefault();
    const inside = (value) => Math.max(-shown.map.reach, Math.min(shown.map.reach, value));
    showMap({ first: inside(shown.first + step[0] * 0.05), second: inside(shown.second + step[1] * 0.05) });
  });
  showMap({ map: MAPS[0] });
}

/* Choose how long each scale lasts, and get the network. */
const EIGHT = haarBasis(8);
const LASTS = [1, 0.8, 0.5, 0];
const PRESETS = { nested: [1, 0.8, 0.5, 0], together: [1, 0, 0, 0], apart: [0.9, 0.9, 0.9, 0.9], flips: [0, 0, 0, -1] };
let tapped = 0;

function showNested() {
  const amounts = EIGHT.map((_, row) => LASTS[levelOf(row)]);
  const matrix = weigh(EIGHT, amounts);
  byId("boxes").innerHTML = drawHeat(matrix, { top: 0.6, numbers: true, name: `Weights: ${matrix.map((row) => row.map((value) => value.toFixed(2)).join(" ")).join("; ")}` });
  let values = matrix.map((_, i) => (i === tapped ? 1 : 0));
  const film = [values];
  for (let step = 0; step < 15; step++) film.push((values = through(matrix, values)));
  byId("response").innerHTML = drawHeat(matrix.map((_, neuron) => film.map((now) => now[neuron])), { cell: 16, top: 0.5, name: "What each neuron says after the tap, step by step" });
  byId("eigenrows").innerHTML = drawHeat(EIGHT, { top: 0.75, name: "Its eigenvectors, one per row" });
  LASTS.forEach((value, level) => {
    byId(`last${level}`).value = value;
    byId(`lastsays${level}`).textContent = minus(value.toFixed(1));
  });
  pressOne(document.querySelectorAll("[data-tap]"), (button) => Number(button.dataset.tap) === tapped);
}

function startNested() {
  LASTS.forEach((_, level) => byId(`last${level}`).addEventListener("input", ({ target }) => ((LASTS[level] = Number(target.value)), showNested())));
  for (const button of document.querySelectorAll("[data-preset]")) button.addEventListener("click", () => (PRESETS[button.dataset.preset].forEach((value, level) => (LASTS[level] = value)), showNested()));
  for (const button of document.querySelectorAll("[data-tap]")) button.addEventListener("click", () => ((tapped = Number(button.dataset.tap)), showNested()));
  showNested();
}

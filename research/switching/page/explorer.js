/* One polymer, one held signal, and the matrix that it uses at each step. */
const HELD = ["nothing", "A", "B", "A and B"];
const chosen = { polymer: null, held: 1, nudge: 0 };

const DOES = {
  erases: ({ gone }) => `Whatever you nudge, it’s gone after at most ${plural(gone, "step")}.`,
  keeps: () => "Some nudges stay for good. Nothing grows.",
  grows: ({ growth }) => `Nudges grow by a factor of ${growth} per step.`,
};

function filmOf() {
  const { matrix, films } = chosen.polymer;
  const film = films[chosen.held];
  return { ...film, frames: film.shut.map((shut) => without(matrix, shut)) };
}

function firstNudge() {
  const { returns } = filmOf();
  return returns ? -1 : 0;
}

function showFilm() {
  const { matrix, neurons } = chosen.polymer;
  const film = filmOf();
  const size = matrix.length;
  let vector = chosen.nudge < 0 ? film.returns : matrix.map((_, i) => (i === chosen.nudge ? 1 : 0));
  const start = vector;
  const parts = [`<figure><figcaption>nudge</figcaption>${drawGrid(vector.map((value) => [value]), { name: `Nudge: ${vector}` })}</figure>`];
  film.frames.forEach((frame, step) => {
    vector = timesVector(frame, vector);
    parts.push(`<figure class="frame"><figcaption>step ${step + 1}</figcaption>${drawGrid(frame, { shut: rowsShut(matrix, film.shut[step]), name: `Matrix at step ${step + 1}` })}<small>largest ${film.best[step]}</small></figure>`);
    parts.push(`<figure><figcaption>&nbsp;</figcaption>${drawGrid(vector.map((value) => [value]), { name: `After step ${step + 1}: ${vector}` })}</figure>`);
  });
  byId("film").innerHTML = parts.join("");
  const same = vector.every((value, i) => value === start[i]);
  const turned = vector.every((value, i) => value === -start[i]);
  const end = vector.every((value) => !value) ? "This nudge is gone." : same ? "This nudge comes back exactly as it was." : turned ? "This nudge comes back upside down." : "This nudge has turned into another pattern. The film then starts over.";
  byId("nudgesays").textContent = end;
  const whole = film.frames.length > 1 ? `The film has ${film.frames.length} frames, then it repeats. ` : "No switch changes any more, so one matrix is enough. ";
  byId("filmsays").textContent = whole + DOES[film.does](film);
  byId("whole").innerHTML = drawGrid(film.frames.reduce((so_far, frame) => timesMatrix(frame, so_far)), { name: "All frames multiplied" });
  byId("plane").innerHTML = drawPlane([[film.values, "var(--mute)", 6], [film.roots, "var(--pos)", 4]], "Eigenvalues");
  byId("unfolded").innerHTML = drawUnfolded(film.frames);
  byId("nudges").innerHTML = (film.returns ? `<button type="button" data-nudge="-1">One that lasts</button>` : "") + neurons.map((name, i) => `<button type="button" data-nudge="${i}">${name}</button>`).join("");
  pressOne(byId("nudges").children, (button) => Number(button.dataset.nudge) === chosen.nudge);
  pressOne(document.querySelectorAll("[data-held]"), (button) => Number(button.dataset.held) === chosen.held);
  for (const button of document.querySelectorAll("[data-held]")) button.disabled = !chosen.polymer.films[button.dataset.held];
}

/* One copy of every neuron for each step. Wires lead from a step to the next one, and from the last to the first. */
function drawUnfolded(frames) {
  const [size, steps] = [frames[0].length, frames.length];
  const all = [...Array(size * steps)].map(() => Array(size * steps).fill(0));
  frames.forEach((frame, step) => frame.forEach((row, i) => row.forEach((value, j) => (all[((step + 1) % steps) * size + i][step * size + j] += value))));
  const cell = Math.max(4, Math.min(16, 300 / (size * steps)));
  const lines = [...Array(steps - 1)].map((_, step) => `<path d="M0 ${(step + 1) * size * cell}H${size * steps * cell}M${(step + 1) * size * cell} 0V${size * steps * cell}" stroke="var(--mute)" stroke-width=".7"/>`);
  return drawGrid(all, { cell, numbers: false, name: "The whole film as one matrix" }).replace("</svg>", `${lines.join("")}</svg>`);
}

function pickPolymer(number) {
  chosen.polymer = POLYMERS[(number + POLYMERS.length) % POLYMERS.length];
  byId("polymer").value = String(POLYMERS.indexOf(chosen.polymer));
  byId("drawing").innerHTML = drawPolymer(chosen.polymer, { labels: true });
  const moves = (film) => film && film.shut.length > 1;
  const { films } = chosen.polymer;
  if (!moves(films[chosen.held])) chosen.held = films.indexOf(films.find(moves) ?? films.find(Boolean));
  chosen.nudge = firstNudge();
  showFilm();
}

function goTo(name, held) {
  chosen.held = held;
  pickPolymer(POLYMERS.findIndex((one) => one.name === name));
  byId("explorer").scrollIntoView({ behavior: "smooth" });
}

function startExplorer() {
  for (const [title, size] of [["One or two monomers", [1, 2]], ["Three monomers", [3]]]) {
    const group = document.createElement("optgroup");
    group.label = title;
    group.append(...POLYMERS.filter(({ kinds }) => size.includes(kinds.length)).map((one) => new Option(one.name, POLYMERS.indexOf(one))));
    byId("polymer").append(group);
  }
  byId("polymer").addEventListener("change", ({ target }) => pickPolymer(Number(target.value)));
  byId("before").addEventListener("click", () => pickPolymer(Number(byId("polymer").value) - 1));
  byId("after").addEventListener("click", () => pickPolymer(Number(byId("polymer").value) + 1));
  for (const button of document.querySelectorAll("[data-held]")) button.addEventListener("click", () => {
    chosen.held = Number(button.dataset.held);
    chosen.nudge = firstNudge();
    showFilm();
  });
  byId("nudges").addEventListener("click", ({ target }) => {
    if (!target.dataset.nudge) return;
    chosen.nudge = Number(target.dataset.nudge);
    showFilm();
  });
  for (const button of document.querySelectorAll("[data-show]")) button.addEventListener("click", () => goTo(button.dataset.show, Number(button.dataset.with)));
  pickPolymer(POLYMERS.findIndex(({ name }) => name === START));
}

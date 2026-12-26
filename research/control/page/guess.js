/* Something hidden, a noisy reading of it, and a polymer that guesses. One dial says how much it takes in of each surprise. */
const guessing = { hidden: 0, gain: 0.25 };
const LATE = 60; // the first steps don't count
const GAINS = Array.from({ length: 60 }, (_, k) => 0.015 * 1.066 ** k);

/* The same random numbers every time, shaped like a bell. */
function bell(seed) {
  let at = seed;
  const uniform = () => ((at = (at * 48271) % 2147483647) / 2147483647);
  return () => Math.sqrt(-2 * Math.log(uniform())) * Math.cos(2 * Math.PI * uniform());
}

/* Hidden values and noisy readings, as [value, reading] for each step. */
const signalsOf = remembering((hidden) => {
  const [inside, outside] = [bell(11), bell(97)];
  let state = [0, 0];
  return Array.from({ length: 12000 }, () => {
    const value = shows(hidden, state);
    state = moveWorld(hidden, state, 0).map((one, k) => one + hidden.shaken[k] * inside());
    return [value, value + outside()];
  });
});

const errorOf = (guesses, values) => {
  const squares = guesses.slice(LATE).map((guess, k) => (guess - values[k + LATE][0]) ** 2);
  return squares.reduce((sum, one) => sum + one, 0) / squares.length;
};

/* What the polymer says about each step before it hears it. The dial changes some of its strengths. */
function guessesOf({ polymer, slopes }, gain, values) {
  const run = new Run(polymer, polymer.strengths.map((strength, wire) => strength + gain * slopes[wire]));
  let said = 0;
  return values.map(([, reading]) => {
    const guess = said;
    said = run.step([reading, 0]);
    return guess;
  });
}

/* The same for the Kalman filter, the best that anyone can do. It has a full model of what's hidden. */
function bestGuessesOf(hidden, values) {
  let state = [0, 0];
  return values.map(([, reading]) => {
    const guess = shows(hidden, state);
    state = moveWorld(hidden, state, 0).map((one, k) => one + hidden.gain[k] * (reading - guess));
    return guess;
  });
}

const errorsOf = remembering((hidden, values) => ({
  every: GAINS.map((gain) => errorOf(guessesOf(hidden, gain, values), values)),
  least: errorOf(bestGuessesOf(hidden, values), values),
}));

function showGuess(changed = {}) {
  Object.assign(guessing, changed);
  const hidden = HIDDEN[guessing.hidden];
  const values = signalsOf(hidden.name, hidden);
  const guesses = guessesOf(hidden, guessing.gain, values);
  const shown = [180, 300];
  const seen = values.slice(...shown).map(([value]) => value);
  byId("gainsays").textContent = guessing.gain.toFixed(2);
  byId("guessdrawing").innerHTML = drawPolymer(hidden.polymer, { labels: true, dials: hidden.dials });
  byId("hiddensays").textContent = hidden.says;
  byId("guesses").innerHTML = drawLines([
    { values: values.slice(...shown).map(([, reading]) => reading), color: "var(--mute)", dots: true },
    { values: seen, color: "var(--pick)", width: 4 },
    { values: guesses.slice(...shown), color: "var(--pos)", width: 1.8 },
  ], { tall: 170, middle: (Math.max(...seen) + Math.min(...seen)) / 2, name: "Hidden value, readings and guess" });
  drawErrors(errorsOf(hidden.name, hidden, values), errorOf(guesses, values));
}

/* How wrong it is for every setting of the dial, from the best possible up to ten times that. */
function drawErrors({ every, least }, here) {
  const [wide, tall, top, bottom] = [340, 150, 14, 116];
  const x = (gain) => 14 + (Math.log(gain / GAINS[0]) / Math.log(GAINS.at(-1) / GAINS[0])) * (wide - 28);
  const y = (error) => bottom - Math.min(1, Math.log10(error / least)) * (bottom - top);
  const line = every.map((error, k) => `${x(GAINS[k]).toFixed(1)} ${y(error).toFixed(1)}`).join("L");
  const level = (times, says, color, at) => `<path d="M10 ${y(times * least)}H${wide - 10}" stroke="var(--${color})" stroke-width="2"/><text x="${at === "start" ? 12 : wide - 12}" y="${y(times * least) - 5}" text-anchor="${at}">${says}</text>`;
  const ticks = [0.02, 0.05, 0.1, 0.2, 0.5].map((gain) => `<text x="${x(gain)}" y="${tall - 6}" text-anchor="middle">${gain}</text>`);
  byId("errors").innerHTML = `<svg viewBox="0 0 ${wide} ${tall}" role="img" aria-label="Error for every setting of the dial">
    ${level(3, "three times as wrong", "soft", "end")}${level(1, "the best possible", "pick", "start")}
    <path d="M${line}" fill="none" stroke="var(--ink)" stroke-width="2.4" stroke-linejoin="round"/>
    <circle cx="${x(guessing.gain)}" cy="${y(here)}" r="6" fill="var(--pos)"/>${ticks.join("")}</svg>`;
  const over = Math.round(100 * (here / least - 1));
  byId("errorsays").innerHTML = `At ${guessing.gain.toFixed(2)}, its squared error is ${over < 1 ? "<b>as small as it can be</b>" : `<b>${over > 900 ? "far" : `${over}%`} above</b> the best possible`}.`;
}

function startGuess() {
  byId("hidden").innerHTML = HIDDEN.map((one, place) => `<option value="${place}">Something that ${one.name}</option>`).join("");
  byId("hidden").addEventListener("change", (event) => showGuess({ hidden: Number(event.target.value) }));
  byId("gain").addEventListener("input", (event) => showGuess({ gain: 10 ** Number(event.target.value) }));
  showGuess();
}

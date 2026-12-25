const LONG = 22;

/* What one eigenvector, with the patterns that lead to it, adds to the readout `time` steps after a signal came on. */
function share(polymer, one, signal, time) {
  const step = stepOf(one.value);
  let sum = [0, 0];
  one.vectors.forEach((vector, seen) => one.woken.forEach((row, woken) => {
    const late = woken - seen;
    if (late < 0 || late > time) return;
    const part = times(pair(vector[polymer.signals]), pair(row[signal]));
    sum = plus(sum, times(part, times([choose(time, late), 0], power(step, time - late))));
  }));
  return sum[0];
}

function drawAnswer(polymer, chosen, signal) {
  const all = polymer.degrees.once;
  const one = all[chosen];
  const moments = [...Array(LONG).keys()];
  const total = moments.map((time) => all.reduce((sum, some) => sum + share(polymer, some, signal, time), 0));
  const twice = Math.abs(pair(one.value)[1]) > 1e-6 ? 2 : 1; /* a complex eigenvalue and its mirror image act together */
  const part = moments.map((time) => twice * share(polymer, one, signal, time));
  const none = part.every((value) => Math.abs(value) < 1e-3);
  return [drawTrace(total, part), none];
}

/* A line for the whole, over an area for a part of it. */
function drawTrace(total, part) {
  const [low, high] = [Math.min(0, ...total, ...part), Math.max(0, ...total, ...part)];
  const span = Math.max(high - low, 0.5);
  const x = (step) => 4 + (step / total.length) * 232;
  const y = (value) => 92 - ((value - low) / span) * 78;
  const stairs = (values) => values.map((value, step) => `${step ? "V" : `M${x(0)} `}${y(value).toFixed(1)}H${x(step + 1).toFixed(1)}`).join("");
  const top = Math.abs(high) >= Math.abs(low) ? high : low;
  const area = part.length ? `<path d="${stairs(part)}V${y(0)}H${x(0)}z" fill="var(--pick)" opacity=".75"/>` : "";
  return `<svg viewBox="0 0 240 98" role="img" aria-label="Largest value ${short(top)}, last value ${short(total.at(-1))}">${area}
    <path d="M4 ${y(0)}H236" stroke="var(--mute)" stroke-width=".8"/><path d="${stairs(total)}" fill="none" stroke="var(--ink)" stroke-width="2"/>
    <text x="236" y="10" text-anchor="end">${Math.abs(top) > 9999 ? "over 9999" : short(top)}</text></svg>`;
}

const NEAR = 1e-3;
const FRACTIONS = { 3: ["⅓", "a third of a turn"], 4: ["¼", "a quarter turn"], 5: ["⅕", "a fifth of a turn"], 6: ["⅙", "a sixth of a turn"], 8: ["⅛", "an eighth of a turn"] };

/* How far one step turns a pattern: [short, long, steps until it is back or nothing]. */
function turning(step) {
  const part = (2 * Math.PI) / Math.abs(angle(step));
  const whole = Math.round(part);
  if (Math.abs(part - whole) < NEAR && FRACTIONS[whole]) return [`${FRACTIONS[whole][0]} turn`, `gives it ${FRACTIONS[whole][1]}`, whole];
  const degrees = Math.round((Math.abs(angle(step)) * 180) / Math.PI);
  return [`turns ${degrees}°`, `turns it by ${degrees}°`, 0];
}

function heldSignals({ names, signals }, vector) {
  return names.slice(0, signals).filter((_, place) => size(vector[place]) > NEAR).map((name) => [name, vector[names.indexOf(name)]]);
}

/* Such as "While A is held at 1 and B at −1". */
function sayHeld(held) {
  const signals = held.filter(([name]) => name !== "on").map(([name, value]) => (say(value) === "1" ? name : `${name} at ${say(value)}`));
  const push = held.length > signals.length ? "the steady push is on" : "";
  if (!signals.length) return `While only ${push}`;
  return `While ${signals.join(" and ")} ${signals.length > 1 ? "are" : "is"} held${push && ` and ${push}`}`;
}

/* [a few words, a sentence or two] for one eigenvector, or for a pattern that fills a gap. */
function describePattern(polymer, count, one, level) {
  const vector = one.vectors[level];
  if (count !== "once") return describeCalm(polymer, count, one, level, vector);
  const step = stepOf(one.value);
  const [far, real] = [size(step), Math.abs(step[1]) < NEAR];
  if (level) {
    if (far < NEAR) return ["on its way", "This eigenvalue has fewer eigenvectors than it should. This pattern fills the gap: one step turns it into the one before it. It’s a signal on its way through."];
    if (size(one.value) < NEAR) return ["builds up", "This eigenvalue has fewer eigenvectors than it should. This pattern fills the gap: every step adds the one before it, so it never settles."];
    return ["swells", "This eigenvalue has fewer eigenvectors than it should. This pattern fills the gap: every step adds more of the one before it, so the swing gets wider."];
  }
  if (size(one.value) < NEAR) {
    const held = heldSignals(polymer, vector);
    if (!held.length) return ["stays", `Once this pattern is there, it stays for good.${whoWakes(polymer, one)}`];
    const bends = polymer.kinds.includes("switch");
    const zero = size(vector[polymer.signals]) < NEAR;
    const quiet = !zero ? "" : bends ? " The readout would be at 0." : " The readout is at 0, so its answer has died away.";
    return [`${held.map(([name, value]) => (pair(value)[0] < 0 ? "−" : "") + name).join(", ")} held`, `${sayHeld(held)}, everything ${bends ? "would settle" : "settles"} here.${quiet}`];
  }
  if (far < NEAR) return ["gone next step", "One step, and it’s gone. Nobody passes it on."];
  const lasts = Math.abs(far - 1) < NEAR;
  const change = lasts ? "It never fades." : far > 1 ? `It also gets ${short(far)} times as large.` : `It also shrinks to ${short(far)} of its size.`;
  const ending = lasts ? "" : far > 1 ? " and grows" : " and fades";
  if (real && step[0] > 0) return [far > 1 ? "grows" : "fades", `Every step ${far > 1 ? `makes it ${short(far)} times as large` : `shrinks it to ${short(far)} of its size`}.${whoWakes(polymer, one)}`];
  if (real) return [`flips${ending}`, `Every step turns it upside down. ${change}${whoWakes(polymer, one)}`];
  const [few, many, back] = turning(step);
  return [`${few}${ending}`, `Every step ${many}${lasts && back ? `, so it’s back after ${back}` : ""}. ${change}${whoWakes(polymer, one)}`];
}

/* Whether a signal reaches the pattern, and whether it can be seen from outside. */
function whoWakes({ names, signals }, one) {
  const awake = names.slice(0, signals).filter((_, place) => one.woken.some((row) => size(row[place]) > NEAR));
  const seen = one.vectors.some((vector) => size(vector[signals]) > NEAR);
  if (!awake.length) return " No signal wakes it up.";
  const who = awake.map((name) => (name === "on" ? "the steady push" : name)).join(" and ");
  const start = ` ${who[0].toUpperCase()}${who.slice(1)} ${awake.length > 1 ? "wake" : "wakes"} it up`;
  return seen ? `${start}, and the readout takes part.` : `${start}, but the readout takes no part, so it can’t be seen from outside.`;
}

/* Counted by in- or out-degree, everything either stays or fades. */
function describeCalm(polymer, count, one, level, vector) {
  if (level) return ["on its way", "This eigenvalue has fewer eigenvectors than it should. This pattern fills the gap: it fades into the one before it."];
  if (size(one.value) < NEAR) {
    if (count === "out") return ["collects", "If every neuron hands out what it has, this is where it all ends up."];
    const held = heldSignals(polymer, vector);
    if (!held.length) return ["agrees", "The neurons on this loop agree with each other, and nothing disturbs them."];
    const whose = held.map(([name]) => (name === "on" ? "the steady push" : name)).join(" and ");
    return [`share of ${held.map(([name]) => name).join(", ")}`, `If every neuron takes the average of what it hears, this is how much of ${whose} ends up in each.`];
  }
  if (Math.abs(pair(one.value)[1]) < NEAR) return ["fades", "It fades. The larger the eigenvalue, the faster."];
  return ["fades, turning", "It turns while it fades. The first part of the eigenvalue says how fast it fades, and the part with i says how fast it turns."];
}

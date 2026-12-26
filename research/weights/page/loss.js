/* How far the polymer is from itself at its own strength, and whether the slope leads back there. */
const WORDS = 8;
const WORD_STEPS = 48;
const TINY = 1e-9;

/* The same random words every time. A and B stay on or off for one to five steps. */
const testWords = (() => {
  let seed = 7;
  const random = () => ((seed = (seed * 48271) % 2147483647) / 2147483647);
  const held = () => {
    const signal = [];
    while (signal.length < WORD_STEPS) signal.push(...Array(1 + Math.floor(random() * 5)).fill(random() < 0.5 ? 1 : 0));
    return signal.slice(0, WORD_STEPS);
  };
  return Array.from({ length: WORDS }, () => {
    const [a, b] = [held(), held()];
    return a.map((value, step) => [value, b[step]]);
  });
})();

const lossesOf = remembering((polymer, softness) => {
  const said = (strength, dial) =>
    testWords.map((word) => {
      const run = new Run(polymer, turnedTo(polymer, strength), { dial, softness });
      return word.map((signals) => [run.step(signals), run.slopes[0]]);
    });
  const right = said(polymer.start, -1);
  return Array.from({ length: COLUMNS }, (_, column) => {
    let [loss, slope] = [0, 0];
    said(strengthAt(column), polymer.dial).forEach((word, i) =>
      word.forEach(([value, moves], step) => {
        const off = value - right[i][step][0];
        loss += off * off;
        slope += 2 * off * moves;
      }));
    return [loss / WORDS / WORD_STEPS, slope / WORDS / WORD_STEPS];
  });
});

/* The columns from which small steps downhill lead to the polymer's own strength. */
function leadingBack(losses, target) {
  const back = Array(COLUMNS).fill(false);
  const home = losses.findIndex((_, column) => strengthAt(column) > target);
  for (let column = home; column < COLUMNS && losses[column][1] > 0; column++) back[column] = true;
  for (let column = home - 1; column >= 0 && losses[column][1] < 0; column--) back[column] = true;
  return back;
}

function drawLoss() {
  const { polymer, softness, strength } = chosen;
  const losses = lossesOf(`${polymer.name} ${softness}`, polymer, softness);
  const back = leadingBack(losses, polymer.start);
  const [pen, wide, tall] = prepareCanvas(byId("loss"), 190);
  const floor = tall - 22;
  const x = (value) => ((value + FAR) / (2 * FAR)) * wide;
  const height = (loss) => Math.log10(Math.max(TINY, Math.min(1e4, loss)) / 1e-5) / 9;
  const y = (loss) => floor - 6 - Math.max(0, height(loss)) * (floor - 16);
  pen.fillStyle = color("--back");
  for (const [from, to] of stretches(back)) pen.fillRect((from / COLUMNS) * wide, 0, ((to - from) / COLUMNS) * wide, floor);
  pen.fillStyle = color("--pick");
  pen.fillRect(x(polymer.start) - 1.5, 0, 3, floor);
  losses.forEach(([loss, slope], column) => {
    const nothing = loss > TINY && slope === 0;
    pen.fillStyle = color(nothing ? "--switch" : "--ink");
    pen.fillRect((column / COLUMNS) * wide, y(loss) - (nothing ? 2.5 : 1.2), wide / COLUMNS + 0.4, nothing ? 5 : 2.4);
  });
  markChosen(pen, x(strength), floor);
  writeScale(pen, x, tall);
  const share = Math.round((100 * back.filter(Boolean).length) / COLUMNS);
  const blind = losses.some(([loss, slope]) => loss > TINY && slope === 0);
  byId("losssays").textContent = `Downhill leads home from ${share}% of this range.${blind ? " Where the line is purple, the slope is exactly zero, so there’s no hint which way to go." : ""}`;
}

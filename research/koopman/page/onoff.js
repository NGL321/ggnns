/* One step of a polymer whose switches are exactly on or off: a control above 0 closes its switch, and any other does nothing. */
const SETTINGS = [[0, 0], [1, 0], [0, 1], [1, 1]];
const SETTING_NAMES = ["nothing", "A", "B", "A and B"];

function stepOnOff({ kinds, wires }, now, setting) {
  const [A, B] = SETTINGS[setting];
  const value = (source) => (isSignal(source) ? { A, B, on: 1 }[source] : now[source[0]][source[1]]);
  return kinds.map((kind, place) => {
    const heard = wires.filter(([, listener, does]) => listener === place && does !== "control").reduce((sum, [source, , does]) => sum + does * value(source), 0);
    const closed = wires.some(([source, listener, does]) => listener === place && does === "control" && value(source) > 0);
    const [first, second] = now[place];
    if (kind === "keeper") return [first + heard, 0];
    if (kind === "turner") return [heard - second, first];
    return [kind === "switch" ? (closed ? 0 : Math.max(0, heard)) : heard, 0];
  });
}

const times = (matrix, values) => matrix.map((row) => row.reduce((sum, weight, place) => sum + weight * values[place], 0));

/* A measurement is a word: what the readout would be if these settings came next. */
function nameMeasurement(word) {
  if (!word.length) return "now";
  const groups = [];
  for (const setting of word) {
    const last = groups.at(-1);
    if (last?.setting === setting) last.count++;
    else groups.push({ setting, count: 1 });
  }
  return `after ${groups.map(({ setting, count }) => SETTING_NAMES[setting].replace(" and ", "+") + (count > 1 ? ` ×${count}` : "")).join(", ")}`;
}

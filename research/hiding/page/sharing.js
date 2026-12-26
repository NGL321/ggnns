/* Hide several on/off parts by letting them share neurons: a team plays each neuron of a part. */
const SHARED = 70;
const TEAM = 7;

/* The parts side by side, each with an A and a B of its own. `first` has the place of each readout. */
function sideBySide(parts) {
  const first = parts.map((_, number) => sum(parts.slice(0, number).map((part) => part.wires.length)));
  const neurons = sum(parts.map((part) => part.wires.length));
  const wires = matrix(neurons, neurons + 2 * parts.length + 1, () => 0);
  parts.forEach((part, number) => part.wires.forEach((row, place) => row.slice(0, -1).forEach((value, column) => {
    const inside = part.wires.length;
    wires[first[number] + place][column < inside ? first[number] + column : neurons + 2 * number + column - inside] = value;
  })));
  return { wires, first };
}

function shareNeurons(parts, random) {
  const { wires, first } = sideBySide(parts);
  const teams = wires.map(() => random.shuffled(SHARED).slice(0, TEAM));
  const member = matrix(SHARED, teams.length, (neuron, team) => Number(teams[team].includes(neuron)));
  const hears = member.map((row) => row.map((value) => value * 0.8 ** (2 * random.chance() - 1)));
  const loud = member.map((row) => row.map((value) => value * 0.5 ** (2 * random.chance() - 1)));
  const together = teams.map((_, team) => sum(loud.map((row) => row[team])));
  const speaks = loud.map((row) => row.map((value, team) => value / together[team] - 1 / SHARED));
  const inner = product(product(hears, wires.map((row) => row.slice(0, teams.length))), flipped(speaks));
  const outer = product(hears, wires.map((row) => row.slice(teams.length)));
  return { wires: inner.map((row, neuron) => [...row.map((value) => value + 0.01 * random.bell()), ...outer[neuron]]), teams, first, parts };
}

/* What the team of a readout says: 1 if more than half of it is on. */
const teamSays = (team, said) => said.map((now) => Number(sum(team.map((neuron) => now[neuron])) > team.length / 2));

/* Members of a team hear the same neurons, and are heard by the same ones. */
function findTeams(wires) {
  const inner = wires.map((row) => row.slice(0, wires.length));
  const strong = (Math.sqrt(2 * Math.log(inner.length ** 2)) * middle(inner.flat().map(Math.abs))) / 0.6745;
  const there = inner.map((row, neuron) => {
    const column = inner.map((other) => other[neuron]);
    return [row, column].flatMap((values) => [...values.map((value) => value > strong), ...values.map((value) => value < -strong)]);
  });
  return groupsIn(there);
}

function groupsIn(there) {
  const occasions = there[0].length;
  const often = there.map((row) => sum(row.map(Number)));
  const pairs = pairsOf(there.length).map(([one, other]) => {
    const together = there[one].filter((on, place) => on && there[other][place]).length;
    const chance = (often[one] * often[other]) / occasions;
    return { one, other, together, clear: (together - chance) / Math.sqrt(chance + 1) };
  });
  const found = pairs.filter((pair) => pair.clear > 3 && pair.together > 3).sort((one, other) => other.clear - one.clear)
    .map((pair) => around(there, pair)).filter(Boolean).sort((one, other) => other.times * other.group.length - one.times * one.group.length);
  const kept = [];
  for (const { group } of found) {
    const alike = kept.some((other) => group.filter((neuron) => other.includes(neuron)).length > Math.min(group.length, other.length) / 2);
    if (!alike) kept.push(group);
  }
  return kept;
}

/* Who else is there whenever these two are? A third one makes sure that it's no coincidence. */
function around(there, { one, other }) {
  const both = count(there[0].length).filter((place) => there[one][place] && there[other][place]);
  const others = there.map((row, neuron) => (neuron === one || neuron === other ? 0 : both.filter((place) => row[place]).length));
  const third = others.indexOf(Math.max(...others));
  let [places, group] = [both.filter((place) => there[third][place]), []];
  for (let round = 0; round < 2; round++) {
    if (places.length < 3) return null;
    group = count(there.length).filter((neuron) => places.filter((place) => there[neuron][place]).length >= 0.9 * places.length);
    if (group.length < 3) return null;
    places = count(there[0].length).filter((place) => group.filter((neuron) => there[neuron][place]).length >= group.length - 1);
  }
  return { group, times: places.length };
}

/* One neuron for each team that was found. */
function oneForEach(found, wires) {
  const neurons = wires.length;
  const mean = (group, column) => sum(group.map((neuron) => wires[neuron][column])) / group.length;
  const round = (value) => (Math.abs(value) > 0.5 ? Math.sign(value) : 0);
  return found.map((group) => [
    ...found.map((other) => round(sum(other.map((column) => mean(group, column))))),
    ...wires[0].slice(neurons).map((_, column) => round(mean(group, neurons + column))),
  ]);
}

/* Which parts came back? Gives the small network of each one that did. */
function partsAgain({ teams, first, parts }, found, small) {
  return parts.map((part, number) => {
    const read = teams[first[number]];
    const fits = found.map((group) => group.filter((neuron) => read.includes(neuron)).length / Math.max(group.length, read.length));
    if (!(Math.max(...fits) >= 0.5)) return null;
    const used = [fits.indexOf(Math.max(...fits))];
    for (const team of used) for (const other of count(found.length)) if (small[team][other] && !used.includes(other)) used.push(other);
    const outside = found.length + 2 * number;
    const wires = used.map((team) => [...used.map((other) => small[team][other]), small[team][outside], small[team][outside + 1], 0]);
    const others = used.some((team) => small[team].slice(found.length).some((value, column) => value && Math.floor(column / 2) !== number));
    return !others && used.length === part.wires.length && sameWiring(part.wires, wires, false) ? wires : null;
  });
}

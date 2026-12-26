/* Hide a straight part by turning its coordinates, two axes at a time. */
function rotate(axes, one, other, angle) {
  const [cosine, sine] = [Math.cos(angle), Math.sin(angle)];
  return axes.map((row) => row.map((value, column) => {
    if (column === one) return cosine * value + sine * row[other];
    return column === other ? cosine * value - sine * row[one] : value;
  }));
}

const pairsOf = (size, first = 0) => count(size).slice(first).flatMap((one) => count(size).slice(one + 1).map((other) => [one, other]));
const withOutside = (axes) => matrix(axes.length + SOURCES, axes.length + SOURCES, (row, column) => axes[row]?.[column] ?? Number(row === column));
const flipped = (axes) => axes[0].map((_, column) => axes.map((row) => row[column]));
const seenFrom = (axes, wires) => product(product(flipped(axes), wires), withOutside(axes));

function turnPart(part, amount, random) {
  const size = part.wires.length;
  const start = matrix(size, size, (row, column) => Number(row === column));
  const axes = pairsOf(size).reduce((now, [one, other]) => rotate(now, one, other, amount * (0.5 + random.chance()) * 0.8), start);
  return { wires: seenFrom(axes, part.wires), readout: axes[0] };
}

/* Turn it until the sizes of all weights add up to as little as possible. The readout is known, so that axis stays. */
function sparsest({ wires, readout }, random) {
  const size = wires.length;
  const total = (axes) => sum(seenFrom(axes, wires).flat().map(Math.abs));
  const tries = count(8).map(() => {
    let axes = beginWith(readout, random);
    for (let round = 0; round < 12; round++) {
      const before = total(axes);
      for (const [one, other] of pairsOf(size, 1)) axes = bestAngle(axes, one, other, total);
      if (total(axes) > before - 1e-9) break;
    }
    return axes;
  });
  return seenFrom(tries.reduce((best, axes) => (total(axes) < total(best) ? axes : best)), wires);
}

function bestAngle(axes, one, other, total) {
  let [best, width] = [0, Math.PI / 4];
  for (let zoom = 0; zoom < 5; zoom++) {
    const tries = count(25).map((place) => best + width * (place / 12 - 1));
    best = tries.reduce((least, angle) => (total(rotate(axes, one, other, angle)) < total(rotate(axes, one, other, least)) ? angle : least), best);
    width /= 6;
  }
  return rotate(axes, one, other, best);
}

/* Axes at right angles. The first one is given, and the others are random. */
function beginWith(first, random) {
  const axes = [first];
  while (axes.length < first.length) {
    const free = axes.reduce((now, axis) => now.map((value, place) => value - dot(now, axis) * axis[place]), first.map(() => random.bell()));
    const size = Math.sqrt(dot(free, free));
    axes.push(free.map((value) => value / size));
  }
  return flipped(axes);
}

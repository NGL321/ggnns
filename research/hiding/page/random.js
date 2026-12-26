/* Random numbers that come out the same every time. */
function randomFrom(seed) {
  let state = seed * 2654435761 + 1;
  const chance = () => {
    state = (state + 0x6d2b79f5) | 0;
    let mixed = Math.imul(state ^ (state >>> 15), 1 | state);
    mixed = (mixed + Math.imul(mixed ^ (mixed >>> 7), 61 | mixed)) ^ mixed;
    return ((mixed ^ (mixed >>> 14)) >>> 0) / 4294967296;
  };
  const bell = () => Math.sqrt(-2 * Math.log(1 - chance())) * Math.cos(2 * Math.PI * chance());
  const below = (count) => Math.floor(chance() * count);
  const shuffled = (count) => {
    const order = [...Array(count).keys()];
    for (let last = count - 1; last > 0; last--) {
      const other = below(last + 1);
      [order[last], order[other]] = [order[other], order[last]];
    }
    return order;
  };
  /* On or off, for 2 steps or more at a time. */
  const onAndOff = (steps) => {
    const signal = [];
    for (let on = below(2); signal.length < steps; on = 1 - on) for (let left = 2 + below(4); left > 0; left--) signal.push(on);
    return signal.slice(0, steps);
  };
  return { chance, bell, below, shuffled, onAndOff };
}

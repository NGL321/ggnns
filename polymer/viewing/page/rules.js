// The cable rules, asked from one neuron's side: whom does it hear, and who hears it?
// Answering for one neuron at a time stays quick however many wires the cable has.
//
// Both questions return a list of [place at the other end, number of the weight].

const everyone = (count) => Array.from({ length: count }, (_, place) => place);

const RULES = {
  full: {
    senders: (axis, listener) => everyone(axis.senders).map((sender) => [sender, listener * axis.senders + sender]),
    listeners: (axis, sender) => everyone(axis.listeners).map((listener) => [listener, listener * axis.senders + sender]),
  },

  every: {
    senders: (axis) => everyone(axis.senders).map((sender) => [sender, 0]),
    listeners: (axis) => everyone(axis.listeners).map((listener) => [listener, 0]),
  },

  each: {
    senders: (axis, listener) => [[listener, listener]],
    listeners: (axis, sender) => [[sender, sender]],
  },

  copy: {
    senders: (axis, listener) => [[listener, 0]],
    listeners: (axis, sender) => [[sender, 0]],
  },

  slide: {
    senders: ({ senders, rule }, listener) =>
      everyone(rule.width)
        .map((place) => [listener * rule.stride - rule.pad + place, place])
        .filter(([sender]) => sender >= 0 && sender < senders),
    listeners: ({ listeners, rule }, sender) =>
      everyone(rule.width)
        .map((place) => [(sender + rule.pad - place) / rule.stride, place])
        .filter(([listener]) => Number.isInteger(listener) && listener >= 0 && listener < listeners),
  },

  ring: {
    senders: ({ senders, rule }, listener) =>
      everyone(rule.width).map((place) => [(listener - Math.floor(rule.width / 2) + place + senders) % senders, place]),
    listeners: ({ listeners, rule }, sender) =>
      everyone(rule.width).map((place) => [(sender + Math.floor(rule.width / 2) - place + listeners) % listeners, place]),
  },

  pick: {
    senders: ({ senders, rule }, listener) => {
      const sender = rule.start + listener * rule.stride;
      return sender >= 0 && sender < senders ? [[sender, 0]] : [];
    },
    listeners: ({ listeners, rule }, sender) => {
      const listener = (sender - rule.start) / rule.stride;
      return Number.isInteger(listener) && listener >= 0 && listener < listeners ? [[listener, 0]] : [];
    },
  },

  listed: {
    senders: ({ rule }, wanted) =>
      rule.listener.flatMap((listener, wire) => (listener === wanted ? [[rule.sender[wire], rule.number[wire]]] : [])),
    listeners: ({ rule }, wanted) =>
      rule.sender.flatMap((sender, wire) => (sender === wanted ? [[rule.listener[wire], rule.number[wire]]] : [])),
  },
};

/** Ask every axis, and combine the answers. `ask` is "senders" or "listeners". */
function combineAxes(axes, ask, place) {
  const from = ask === "senders" ? "listeners" : "senders";
  const places = splitPlace(place, axes.map((axis) => axis[from]));
  let combined = [[0, 0]];
  axes.forEach((axis, index) => {
    const along = RULES[axis.rule.kind][ask](axis, places[index]);
    combined = combined.flatMap(([other, number]) =>
      along.map(([step, n]) => [other * axis[ask] + step, number * axis.numbers + n]),
    );
  });
  return combined;
}

/** A place in a row, as a place along each axis. The last axis moves fastest. */
function splitPlace(place, sizes) {
  const places = [];
  for (const size of [...sizes].reverse()) {
    places.unshift(place % size);
    place = Math.floor(place / size);
  }
  return places;
}

/* Which neuron fits which place, so that all fits together are as good as possible? `fit` has a row for each neuron.
   This is the Hungarian method. Gives the neuron for each place. */
function bestMatch(fit) {
  const size = fit.length;
  const [ofNeuron, ofPlace, taken, before] = [...Array(4)].map(() => Array(size + 1).fill(0));
  for (let neuron = 1; neuron <= size; neuron++) {
    const [least, done] = [Array(size + 1).fill(Infinity), Array(size + 1).fill(false)];
    let place = 0;
    taken[0] = neuron;
    do {
      done[place] = true;
      let [step, next] = [Infinity, 0];
      for (let other = 1; other <= size; other++) {
        if (done[other]) continue;
        const extra = -fit[taken[place] - 1][other - 1] - ofNeuron[taken[place]] - ofPlace[other];
        if (extra < least[other]) [least[other], before[other]] = [extra, place];
        if (least[other] < step) [step, next] = [least[other], other];
      }
      for (let other = 0; other <= size; other++) {
        if (done[other]) {
          ofNeuron[taken[other]] += step;
          ofPlace[other] -= step;
        } else least[other] -= step;
      }
      place = next;
    } while (taken[place]);
    while (place) {
      taken[place] = taken[before[place]];
      place = before[place];
    }
  }
  return taken.slice(1).map((neuron) => neuron - 1);
}

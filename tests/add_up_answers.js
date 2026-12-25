// For every polymer without a switch, compare two ways to get its answer to a held signal: adding up the parts of
// its eigenvectors, as the page does, and running it step by step. Prints how many answers and the largest error.

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const page = path.join(__dirname, "..", "research", "eigenvectors", "page");
const code = ["data.js", "numbers.js", "answer.js"].map((name) => fs.readFileSync(path.join(page, name), "utf8")).join("\n");
const { POLYMERS, share } = vm.runInThisContext(`${code}\n({ POLYMERS, share })`);

let [answers, worst] = [0, 0];
for (const polymer of POLYMERS.filter(({ kinds }) => !kinds.includes("switch"))) {
  for (let signal = 0; signal < polymer.signals; signal++) {
    let state = polymer.names.map((_, place) => Number(place === signal));
    for (let time = 0; time < 12; time++) {
      const parts = polymer.degrees.once.reduce((sum, one) => sum + share(polymer, one, signal, time), 0);
      worst = Math.max(worst, Math.abs(parts - state[polymer.signals]));
      state = state.map((value, place) => (place < polymer.signals ? value : polymer.wires[place].reduce((sum, weight, from) => sum + weight * state[from], 0)));
    }
    answers++;
  }
}
console.log(JSON.stringify([answers, worst]));

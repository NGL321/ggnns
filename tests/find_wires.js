// Read networks from standard input, and list every wire that the viewer finds, neuron by neuron.
// The viewer's own rules.js and network.js are run as they are.

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const page = path.join(__dirname, "..", "polymer", "viewing", "page");
const code = ["rules.js", "network.js"].map((name) => fs.readFileSync(path.join(page, name), "utf8")).join("\n");
const Network = vm.runInThisContext(`${code}\nNetwork`);

const answers = JSON.parse(fs.readFileSync(0, "utf8")).map((data) => {
  const network = new Network(data);
  const neurons = Array.from({ length: network.root.count }, (_, position) => position);
  const list = (wires) => wires.map(({ link, sender, listener, weight }) => [sender, listener, link.next, weight]);
  const entries = [];
  for (const link of network.links) {
    for (const listener of neurons) {
      network.eachSender(link, listener, (sender, number) =>
        entries.push([sender, listener, link.next, link.weights.values?.[number] ?? null]),
      );
    }
  }
  return {
    entries,
    names: neurons.map((position) => network.neuronName(position)),
    hears: neurons.flatMap((position) => list(network.hears(position))),
    heardBy: neurons.flatMap((position) => list(network.heardBy(position))),
    pairs: network.links.flatMap((link) => link.pairs.map(({ from, to, wires }) => [from.name, to.name, wires])),
  };
});
process.stdout.write(JSON.stringify(answers));

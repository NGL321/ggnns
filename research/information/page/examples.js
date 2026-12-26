/* The cards and small charts in the text are drawn from the same data as the explorer. */
function startExamples() {
  for (const box of document.querySelectorAll("[data-card]")) {
    const one = POLYMERS.find(({ name }) => name === box.dataset.card);
    box.querySelector(".draw").innerHTML = drawPolymer(one);
  }
  for (const box of document.querySelectorAll("[data-flips]")) {
    const one = POLYMERS.find(({ name }) => name === box.dataset.flips);
    box.innerHTML = drawPast(one.flips, { name: `Flips for ${one.name}`, unit: "%" });
  }
}

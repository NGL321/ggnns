preparePage();
startDial();
startMap();
startExact();
let width = innerWidth;
addEventListener("resize", () => {
  if (width === innerWidth) return; // phones resize while they scroll
  width = innerWidth;
  showDial();
  drawMap();
});
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => (showDial(), drawMap()));

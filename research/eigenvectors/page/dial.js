const LOOPS = {
  keeper: { neurons: 1, sign: 1, balanced: "a holder" },
  echo: { neurons: 2, sign: 1, balanced: "an echo" },
  ring: { neurons: 2, sign: -1, balanced: "a ringer" },
  three: { neurons: 3, sign: -1, balanced: "a ringer" },
};

function showDial() {
  const { neurons, sign, balanced } = LOOPS[element("loop").value];
  const around = Number(element("gain").value);
  const far = around ** (1 / neurons);
  const values = [...Array(neurons).keys()].map((k) => {
    const turn = (2 * Math.PI * k + (sign < 0 ? Math.PI : 0)) / neurons;
    return [1 - far * Math.cos(turn), -far * Math.sin(turn)];
  });
  element("dialplane").innerHTML = drawPlane(values, null, true, { right: 2.6, left: -0.6, high: 1.45 });
  const tap = [...Array(LONG).keys()].map((time) => (time % neurons ? 0 : (sign * around) ** (time / neurons)));
  element("dialtrace").innerHTML = drawTrace(tap, []);
  const ending = around < 1 ? "so a tap fades away" : around > 1 ? "so a tap grows without end" : `so a tap lasts: this is ${balanced}`;
  element("dialsays").textContent = `The product around the loop is ${short(sign * around)}. One step multiplies each pattern by ${short(far)} in size, ${ending}.`;
}
for (const id of ["loop", "gain"]) element(id).addEventListener("input", showDial);
showDial();

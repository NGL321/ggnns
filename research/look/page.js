/* Small things that every page needs. */
const byId = (id) => document.getElementById(id);
const plural = (count, one, more = `${one}s`) => `${count.toLocaleString("en-US")} ${count === 1 ? one : more}`;
const minus = (value) => String(value).replace("-", "−");

/* Marks the chosen one among buttons that share a data attribute. */
function pressOne(buttons, isChosen) {
  for (const button of buttons) button.setAttribute("aria-pressed", String(isChosen(button)));
}

/* The legend, typeset equations, and polymers that the page itself describes. */
function preparePage() {
  for (const list of document.querySelectorAll(".legend"))
    list.innerHTML = ["relay", "mixer", "switch", "keeper", "turner"].map((kind) => `<li><i style="background:var(--${kind})"></i>${kind}</li>`).join("");
  for (const box of document.querySelectorAll("[data-tex]"))
    if (window.katex) katex.render(box.dataset.tex, box, { displayMode: true, throwOnError: false, trust: true, strict: false });
  for (const box of document.querySelectorAll("[data-polymer]")) box.innerHTML = drawPolymer(JSON.parse(box.dataset.polymer), { labels: true });
}

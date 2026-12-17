"use strict";

const canvas = document.querySelector("#board");
const pen = Pyro.kit(canvas.getContext("2d"));
const controls = Object.fromEntries([...canvas.closest(".stage").querySelectorAll("select")].map(el => [el.id, el]));
const status = document.querySelector("#status");

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(data) {
  repaintDraw = () => draw(data);
  const density = data.densities[Number(controls.density.value)];
  const relay = density.delays[Number(controls.relay.value)];
  const layout = controls.layout.value;
  const lengths = data.layouts[layout];
  if (!window.DaVinciView?.redrawing) HyperReceiver.sample(()=>[density.fast.example,density.gated_bit.example,...lengths.map((n,i)=>lengths.indexOf(n)===i?relay.example[n]:relay.extra_24_example)].map(a=>HyperReceiver.peak(a)));
  const colours = ["ember", "sea", "plum"];
  pen.ground(canvas.width, canvas.height, 14);

  function trace(values, row, end, colour) {
    const points = values.slice(0, end + 1).map((value, tick) => [28 + tick / end * 584, row - 22 * value]);
    pen.line(points, { col: Pyro.tint(colour, 0.9), w: 1.65, wob: 0.25, ends: false });
  }
  const end = data.ticks.samples.at(-1);
  pen.label("Fast and gated hold · 0–667 ticks", 28, 29, { bold: true, size: 17 });
  pen.label("Fast", 28, 56);
  pen.label("Gated hold", 28, 118);
  for (const [label, tick] of [["A", data.ticks.start], ["B", data.ticks.change], ["Write B", data.ticks.rewrite]]) {
    const x = 28 + tick / end * 584;
    pen.seg(x, 58, x, 159, { a: 0.30, ends: false });
    pen.label(label, label === "A" ? x - 11 : x + 3, 174);
  }
  trace(density.fast.example, 80, end, "ember");
  trace(density.gated_bit.example, 139, end, "sea");

  pen.label("Delay returns · first 80 ticks", 28, 205, { bold: true, size: 17 });
  lengths.forEach((length, index) => {
    const row = 247 + index * 62;
    const duplicate = lengths.indexOf(length) !== index;
    pen.label(`${length} slices${duplicate ? " (second ring)" : ""}`, 28, row - 15);
    trace(duplicate ? relay.extra_24_example : relay.example[length], row, 80, colours[index]);
    const x = 28 + (data.ticks.start + 3 + length) / 80 * 584;
    pen.seg(x, row - 27, x, row + 24, { a: 0.35, ends: false });
  });
  const counts = data.query_ages.map(age => `${age} ticks: ${relay.queries[layout][age].correct}/${data.trials}`);
  status.textContent = counts.join(" · ");
}

async function load() {
  const response = await fetch("results/memory_tiers_20261211_board.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  for (const control of Object.values(controls)) control.addEventListener("change", () => draw(data));
  draw(data);
}

load().catch(error => {
  status.textContent = `The recorded trials could not be loaded. ${error.message}`;
});

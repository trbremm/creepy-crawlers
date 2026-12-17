"use strict";

const canvas = document.querySelector("#layout");
const pen = Pyro.kit(canvas.getContext("2d"));
const controls = Object.fromEntries([...document.querySelectorAll("select")].map(el => [el.id, el]));
const status = document.querySelector("#status");
const table = document.querySelector("#scores");
const mean = values => values.reduce((sum, value) => sum + value, 0) / values.length;
const colours = ["ember", "sea"];

function options(select, labels) {
  select.replaceChildren(...labels.map((label, index) => new Option(label, index)));
}

let repaintRedraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintRedraw?.());
function redraw(data) {
  repaintRedraw = () => redraw(data);
  const arc = data.arcs[Number(controls.arc.value)];
  const placeIndex = Number(controls.placement.value);
  const mode = Number(controls.mode.value);
  const wait = controls.wait.value;
  const trial = arc.trials[Number(controls.seed.value) - 1];
  const placement = arc.placements[placeIndex];
  if (!window.DaVinciView?.redrawing) HyperReceiver.sample(()=>HyperReceiver.normalize(trial.example_tip[wait][placeIndex][mode].flat()));
  const extent = Math.max(...arc.points.flatMap(point => point.map(Math.abs))) + 3.2;
  const scale = 185 / extent;
  const project = ([x, y]) => [320 + x * scale, 205 - y * scale];
  const path = arc.points.map(project);

  pen.ground(canvas.width, canvas.height, 17);
  pen.line(path, { close: true, w: 2, wob: 0.4 });
  path.forEach(([x, y], i) => pen.knot(x, y, 2.3 + Math.min(Math.abs(trial.example_ring[i]), 2), 0.65));
  placement.sockets.forEach((point, arm) => {
    const root = project(point);
    const anchor = path[placement.anchors[arm]];
    const ray = root.map((value, i) => (value - anchor[i]) / 0.85);
    const tip = root.map((value, i) => value + ray[i] * 2.25);
    placement.weights[mode][arm].forEach((weight, i) => {
      if (weight > 0) pen.thread(path[i], root, { col: Pyro.tint(colours[arm], 0.3 + 0.6 * weight),
        sag: 0, w: 1 + 4 * weight, seed: i });
    });
    pen.tube([root, tip], 4, { shade: false, fill: Pyro.tint(colours[arm], 0.28) });
    pen.ball(...root, 4, { wash: Pyro.tint(colours[arm], 0.38) });
    trial.example_tip[wait][placeIndex][mode][arm].forEach((value, i) => {
      const position = tip.map((coordinate, axis) => coordinate - ray[axis] * (1 - i) * 0.35);
      pen.ball(...position, 2.7 + Math.min(Math.abs(value), 2) * 2,
        { wash: Pyro.tint(colours[arm], value > 0 ? 0.65 : 0.15) });
    });
  });
  pen.label("Origin", path[0][0] + 8, path[0][1] - 8);

  const labels = ["Ideal read", "Radial", "25° cone"];
  const rows = labels.map((label, index) => {
    const row = document.createElement("tr");
    const header = document.createElement("th");
    header.scope = "row";
    header.textContent = label;
    row.append(header);
    const scores = [trial.wrong_source_rms[placeIndex][index], trial.tip_kept[wait][placeIndex][index]];
    for (const values of scores) row.insertCell().textContent = mean(values).toFixed(3);
    return row;
  });
  table.tBodies[0].replaceChildren(...rows);
  table.hidden = false;
  status.textContent = `${arc.points.length} slices · One-lap score ${trial.lap_kept.toFixed(3)}`;
}

async function load() {
  const response = await fetch("results/zeta_layout_20261211.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  options(controls.arc, data.arcs.map(arc => `Zeros ${arc.zero}–${arc.zero + 1}`));
  function setPlacements() {
    const arc = data.arcs[Number(controls.arc.value)];
    options(controls.placement, arc.placements.map((placement, index) =>
      index === 0 ? "Close approach" : `Shift by ${placement.offset} slices`));
  }
  setPlacements();
  controls.arc.addEventListener("change", setPlacements);
  for (const control of Object.values(controls)) {
    control.addEventListener("change", () => redraw(data));
  }
  redraw(data);
}

load().catch(error => {
  status.textContent = `The recorded trials could not be loaded. ${error.message}`;
});

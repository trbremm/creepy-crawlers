const canvas = document.querySelector("#capacitor-board");
const pen = Pyro.kit(canvas.getContext("2d"));
const scenario = document.querySelector("#capacitor-scene");
const density = document.querySelector("#capacitor-density");
const status = document.querySelector("#capacitor-status");
const labels = {
  one_tick: "One tick", two_ticks: "Two ticks", spaced_pairs: "Two spaced pairs",
  alternating: "Alternating A and B", four_ticks: "Four ticks", six_ticks: "Six ticks",
  ten_ticks: "Ten ticks", dropout: "Six ticks with a dropout", rapid_pairs: "Rapid two-tick pairs",
};
const modes = ["native", "raw_gate", "capacitor", "capacitor_reset"];

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(data, names) {
  repaintDraw = () => draw(data, names);
  const index = Number(scenario.value);
  const runs = data.runs.filter(run => run.density === Number(density.value));
  const trial = runs[0].example;
  const start = data.change - 5;
  const end = data.change + 42;
  const x = tick => 30 + 580 * (tick - start) / (end - start);
  pen.ground(canvas.width, canvas.height, 26);
  pen.seg(x(data.change), 23, x(data.change), 378, { a: 0.30, ends: false });

  function trace(values, row, colour, name) {
    if (name) {
      pen.label(name, 30, row - 25);
      pen.seg(30, row, 610, row, { a: 0.16, ends: false });
    }
    const points = values.slice(start, end + 1).map((value, i) => [x(start + i), row - 22 * value]);
    pen.line(points, { col: Pyro.tint(colour, 0.92), w: 1.8, wob: 0.2, ends: false });
  }
  trace(trial.cues[index], 51, "ash", "Incoming cue");
  trace(trial.charge[0][index], 111, "ochre", "Capacitor charge");
  trace(trial.charge[1][index], 111, "sea");
  for (const sign of [-1, 1]) {
    const y = 111 - sign * 22 * data.threshold;
    pen.seg(30, y, 610, y, { a: 0.26, ends: false });
  }
  const namesByMode = ["Native bit", "Raw gate", "Capacitor", "Capacitor with reset"];
  modes.forEach((mode, i) => trace(trial.outputs[i][index], 175 + i * 64,
    ["ash", "ember", "ochre", "sea"][i], namesByMode[i]));
  const counts = modes.map((mode, i) => {
    const total = runs.reduce((n, run) => n + run.scores.find(r => r.scene === names[index] && r.mode === mode).after_320.b, 0);
    return `${namesByMode[i]} ${total}/${data.trials * runs.length}`;
  });
  status.textContent = counts.join(" · ");
}

async function load() {
  const response = await fetch("results/capacitor_gate_20261211_reset.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  const names = Object.keys(data.scenes);
  scenario.replaceChildren(...names.map((name, i) => new Option(labels[name], i)));
  scenario.addEventListener("change", () => draw(data, names));
  density.addEventListener("change", () => draw(data, names));
  draw(data, names);
}

load().catch(error => {
  status.textContent = `The recorded trials could not be loaded. ${error.message}`;
});

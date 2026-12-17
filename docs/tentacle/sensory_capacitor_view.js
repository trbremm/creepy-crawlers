const canvas = document.querySelector("#board");
const pen = Pyro.kit(canvas.getContext("2d"));
const controls = Object.fromEntries([...document.querySelectorAll("select")].map(select => [select.id, select]));
const status = document.querySelector("#status");
const labels = {
  quiet: "Quiet", glance: "Glancing tap", intermittent: "Intermittent obstacle",
  sustained: "Sustained obstacle", joint_disturbance: "Joint disturbance, no contact", touch_dropout: "Intermittent touch dropout",
};

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(data, names) {
  repaintDraw = () => draw(data, names);
  const scene = data.scenes[names[Number(controls.scene.value)]];
  const sample = scene.examples[Number(controls.strength.value)];
  const include = row => row.source === controls.source.value && row.filter === controls.filter.value;
  const match = sample.reads.find(include);
  if (!window.DaVinciView?.redrawing) HyperReceiver.sample(()=>HyperReceiver.normalize([HyperReceiver.peak(sample.trace.map(r=>r.touch)),HyperReceiver.peak(sample.trace.map(r=>r.effort)),HyperReceiver.peak(match.frames.map(r=>r.charge))]));
  const scores = scene.scores.map(reads => reads.find(include));
  const tickScale = 584 / (sample.trace.length - 1);
  const x = tick => 28 + tickScale * tick;
  pen.ground(canvas.width, canvas.height, 9);
  sample.trace.forEach((value, tick) => {
    if (value.contact) {
      pen.ctx.fillStyle = Pyro.tint("ochre", 0.13);
      pen.ctx.fillRect(x(tick) - 0.5 * tickScale, 32, tickScale, 291);
    }
  });
  function lines(title, row, scale, ...series) {
    pen.label(title, 28, row - 40, { bold: true });
    pen.seg(28, row, 612, row, { a: 0.18, ends: false });
    for (const [values, colour] of series) {
      pen.line(values.map((value, tick) => [x(tick), row - scale * value]),
        { col: Pyro.tint(colour, 0.88), w: 1.8, wob: 0.15, ends: false });
    }
  }
  lines("Touch and joint load (N)", 80, 0.83, [sample.trace.map(row => row.touch), "ember"],
    [sample.trace.map(row => row.effort), "sea"]);
  lines("Charge", 189, 4, [match.frames.map(row => row.charge), "ochre"]);
  lines("Reflex command", 289, 22, [match.frames.map(row => row.action), "plum"]);
  pen.label("Contact marked in ochre · 20 ms per tick", 28, 341);

  const latency = scores.flatMap(row => row.latency === null ? [] : [row.latency]).sort((a, b) => a - b);
  const median = latency.length ? (latency[Math.floor((latency.length - 1) / 2)] + latency[Math.floor(latency.length / 2)]) / 2 : null;
  status.textContent = `${scores.filter(row => row.fired).length}/${scores.length} commanded${median === null ? "" : ` · Median ${median} ticks from contact`}`;
}

async function load() {
  const response = await fetch("sensory_capacitor_replay.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  const names = Object.keys(data.scenes);
  controls.scene.replaceChildren(...names.map((name, i) => new Option(labels[name], i)));
  controls.scene.value = String(names.indexOf("intermittent"));
  for (const control of Object.values(controls)) control.addEventListener("change", () => draw(data, names));
  draw(data, names);
}

load().catch(error => {
  status.textContent = `The recorded trials could not be loaded. ${error.message}`;
});

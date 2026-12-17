const canvas = document.querySelector("#board");
const pen = Pyro.kit(canvas.getContext("2d"));
const controls = Object.fromEntries([...document.querySelectorAll("select")].map(el => [el.id, el]));
const status = document.querySelector("#status");
const labels = {
  raw: "Raw", buffered: "Buffered", confirmed: "Confirmed load", release: "Release-aware",
  independent: "Independent", recent: "Recent touch", overlap: "Overlap only",
};
const colours = ["ember", "sea", "plum", "ochre"];

function frame(title, lastTick) {
  pen.ground(canvas.width, canvas.height, 17);
  pen.label(title, 28, 29, {bold:true, size:17});
  const x = tick => 28 + 585 * tick / lastTick;
  return x;
}

function drawGame(data) {
  const games = data.runs.filter(run => run.seed === Number(controls.seed.value) &&
    String(run.dropout) === controls.dropout.value);
  const x = frame("Live four-arm feeding", 1200);
  HyperReceiver.sample(()=>HyperReceiver.normalize(games.map(run=>HyperReceiver.peak(run.samples.map(s=>s.clash)))));
  const measures = [
    {key:"clash", title:"Time in arm contact", baseline:119},
    {key:"pulses", title:"Reflex pulses", baseline:220},
    {key:"deliveries", title:"Objects delivered", baseline:321},
  ];
  for (const {key, title, baseline} of measures) {
    pen.label(title, 28, baseline - 66);
    pen.seg(28, baseline, 613, baseline, {a:0.23, ends:false});
    const upper = Math.max(1, ...games.flatMap(run => run.samples.map(sample => sample[key])));
    games.forEach((run, i) => pen.line(run.samples.map(sample => [x(sample.tick), baseline - 55 * sample[key] / upper]),
      {col:Pyro.tint(colours[i], 0.9), w:1.75, ends:false}));
  }
  games.forEach((run, i) => pen.label(labels[run.mode], 28 + i * 143, 359, {col:Pyro.tint(colours[i], 0.95)}));
  status.textContent = games.map(run => `${labels[run.mode]} ${run.deliveries} delivered, ${run.acts} pulses`).join(" · ");
}

function drawFixture(data) {
  const trial = data.fixtures[controls.scene.value];
  HyperReceiver.sample(()=>HyperReceiver.normalize(trial.trace[0].touch.map((_,i)=>
    HyperReceiver.peak(trial.trace.map(row=>row.touch[i])))));
  const gap = trial.scene === "gap_release";
  const x = frame("Middle hinge contact and charge", trial.trace.length - 1);
  const touchPeak = Math.max(1, ...trial.trace.map(row => Math.abs(row.touch[1])));
  pen.label("Touch force", 28, 58);
  pen.seg(28, 123, 613, 123, {a:0.2, ends:false});
  pen.line(trial.trace.map((row, tick) => [x(tick), 123 - 50 * Math.abs(row.touch[1]) / touchPeak]),
    {w:2, a:0.8, ends:false});
  if (gap) {
    for (const tick of [13, 14]) pen.seg(x(tick), 72, x(tick), 280, {col:Pyro.tint("ash", 0.3), ends:false});
    pen.label("Masked touch", x(13) + 10, 78);
  }
  pen.label("Charge magnitude", 28, 166);
  pen.seg(28, 270, 613, 270, {a:0.2, ends:false});
  trial.reads.forEach((read, i) => {
    const tint = Pyro.tint(colours[i], 0.9);
    pen.line(read.frames.map((row, tick) => [x(tick), 270 - 2.6 * Math.abs(gap ? row.charge : row.charge[1])]),
      {col:tint, w:1.8, ends:false});
    const command = gap ? read.firstAway : read.commands[1];
    if (command >= 0) pen.ball(x(command), 286 + 10 * i, 3, {wash:tint});
    pen.label(labels[gap ? read.mode : read.handoff], 28 + i * 185, 359, {col:tint});
  });
  status.textContent = trial.reads.map(read => gap
    ? `${labels[read.mode]} cleared in ${read.clearTicks} ticks`
    : `${labels[read.handoff]} ${read.transfers} transfers`).join(" · ");
}

async function load() {
  const response = await fetch("contact_integration_replay.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  window.addEventListener('davinci-redraw', () => draw());
  function draw() {
    const game = controls.view.value === "game";
    document.querySelector("#game-controls").hidden = !game;
    document.querySelector("#fixture-controls").hidden = game;
    if (game) drawGame(data);
    else drawFixture(data);
  }
  for (const el of Object.values(controls)) el.addEventListener("change", draw);
  draw();
}

load().catch(error => {
  status.textContent = `The recorded trials could not be loaded. ${error.message}`;
});

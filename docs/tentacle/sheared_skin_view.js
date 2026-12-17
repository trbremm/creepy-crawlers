const board = document.querySelector("#board");
const pen = Pyro.kit(board.getContext("2d"));
const controls = Object.fromEntries([...document.querySelectorAll("select, input")].map(el => [el.id, el]));
const status = document.querySelector("#status");
const play = document.querySelector("#play");
const colour = ["ember", "ochre", "sea"];

let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(data, updateStatus = true) {
  repaintDraw = () => draw(data, updateStatus);
  const {patches, length} = data;
  const trial = data.examples.filter(row => row.scene === controls.scene.value)[Number(controls.strain.value)];
  const read = trial.reads.find(row => row.mode === controls.mode.value);
  const tick = Number(controls.tick.value);
  const frame = trial.trace[tick];
  const active = read.frames[tick];
  if (!window.DaVinciView?.redrawing) HyperReceiver.sample(()=>active.map((_,i)=>read.frames.filter(row=>row[i].patch!==undefined).length/read.frames.length));
  const sensorStrain = read.mode === "rigid" ? [0, 0] : trial.strain;
  const project = ([x, y, z]) => [290 + 2900 * x + 980 * y, 34 - 870 * z + 260 * y];
  function moved(point, joint, strain) {
    const [x, y, z] = point;
    const shifted = y + strain[1] * z;
    const c = Math.cos(frame.hinges[joint]), s = Math.sin(frame.hinges[joint]);
    const [a, b, d] = frame.positions[joint];
    return [a + x + strain[0] * z, b + c * shifted - s * z, d + s * shifted + c * z];
  }

  pen.ground(board.width, board.height, 17);
  const anchors = active.map(({patch}, joint) =>
    project(moved(patches[patch]?.point ?? [0, 0, -length / 2], joint, sensorStrain)));
  frame.positions.forEach((position, joint) => {
    const end = project(moved([0, 0, -length], joint, trial.strain));
    pen.tube([project(position), end], 13, {wash:Pyro.tint(colour[joint], 0.18), shade:false});
    for (const patch of patches) pen.knot(...project(moved(patch.point, joint, sensorStrain)), 0.85, 0.30);
  });
  for (const sphere of frame.sphere) {
    if (sphere[0] < 1) pen.ball(...project(sphere), 17, {wash:Pyro.tint("ash", 0.22)});
  }
  active.forEach(({patch, donor, action}, joint) => {
    if (patch !== undefined) {
      const {point, normal:[x, y, z]} = patches[patch];
      // Build the short normal stroke in the hinge frame before projecting it.
      const start = moved(point, joint, sensorStrain);
      const nz = read.mode === "positions" ? z : z - sensorStrain[0] * x - sensorStrain[1] * y;
      const q = frame.hinges[joint];
      const endpoint = project([start[0] + .009 * x,
        start[1] + .009 * (Math.cos(q) * y - Math.sin(q) * nz),
        start[2] + .009 * (Math.sin(q) * y + Math.cos(q) * nz)]);
      pen.ball(...anchors[joint], 3.5, {wash:Pyro.tint(colour[joint], 0.58)});
      pen.arrow(...anchors[joint], ...endpoint, {w:1.2, head:4});
    }
    if (donor !== null) pen.thread(anchors[donor], anchors[joint], {w:2.4, col:Pyro.tint("plum", 0.95), sag:2});
    if (action) pen.label("Reflex", anchors[joint][0] + 8, anchors[joint][1] + 14, {size:11});
  });
  pen.label(`Tick ${tick} · 20 ms per tick`, 28, 397);
  if (updateStatus) status.textContent =
    `${read.contacts - read.misses}/${read.contacts} contact ticks detected · ${read.transfers} handoffs · ${read.falseTransfers} linked separate taps`;
}

async function load() {
  const response = await fetch("sheared_skin_replay.json");
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  for (const control of Object.values(controls)) control.addEventListener("input", () => draw(data));
  let timer;
  play.addEventListener("click", () => {
    if (timer) {
      clearInterval(timer);
      timer = undefined;
      play.textContent = "Play";
    } else {
      timer = setInterval(() => {
        controls.tick.value = (Number(controls.tick.value) + 1) % (Number(controls.tick.max) + 1);
        draw(data, false);
      }, 100);
      play.textContent = "Pause";
    }
    play.setAttribute("aria-pressed", String(Boolean(timer)));
  });
  draw(data);
}

load().catch(error => {
  status.textContent = `The recorded trials could not be loaded. ${error.message}`;
});

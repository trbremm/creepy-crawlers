// Generated numeric transition and shared DaVinci player.
(() => {
'use strict';
function advance(s, u) {
  const v0 = (s[0] * ((1) - u[3]));
  const v1 = ((s[0] + u[0]) - v0);
  const v2 = Math.max((0), Math.min(u[2], v1));
  const v3 = (v1 - v2);
  const v4 = (u[1] ? (v2 * ((1) / (2))) : (0));
  const v5 = (v2 - v4);
  if (!(Math.abs((s[0] + u[0]) - (((v5 + v0) + v3) + v4)) <= 1e-9)) throw Error("Source assertion failed on line 24");
  if (!(((0) <= v5 && v5 <= u[2]))) throw Error("Source assertion failed on line 25");
  return [v5, v4, v0, v3];
}
// Only the generated advance() above is specific to the source file.
window.mountToy = ({canvas, pen, data, result}) => {
  const panel = document.getElementById('controls');
  const bar = document.createElement('div');
  bar.className = 'cc-row';
  bar.innerHTML = '<button class="cc-btn primary" id="pulse">Pulse</button>' +
    '<button class="cc-btn" id="pause">Pause</button>' +
    '<button class="cc-btn" id="step">Step</button>' +
    '<button class="cc-btn" id="restart">Restart</button>';
  panel.before(bar);
  const editor = document.createElement('details');
  editor.className = 'cc-more-text';
  editor.innerHTML = '<summary>Try another connection</summary><div class="cc-row">' +
    '<select aria-label="Tested connections"></select>' +
    '<button class="cc-btn" type="button">Change drawing</button>' +
    '<a download="toy.genome.json">Save toy genome</a></div>' +
    '<p>Changing the connection restarts this run. The drawing can change at any tick.</p>';
  panel.after(editor);
  const genes = {...data.genome};
  const routes = editor.querySelector('select');
  data.routes.forEach(({input, output}, i) => {
    const option = new Option(data.inputs[input] + ' → ' + data.outputs[output], i);
    option.selected = input === genes.input && output === genes.output;
    routes.add(option);
  });
  const button = id => bar.querySelector('#' + id);
  const kits = {pen: DaVinci.style(pen, 'pen'), facets: DaVinci.style(pen, 'facets')};
  const fmt = x => String(+x.toPrecision(4));
  let paused = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let length = 18, tick, remaining, state, trace, error;
  function reset() {
    state = data.initial.slice();
    trace = [];
    tick = remaining = 0;
    error = '';
    draw();
  }
  function draw() {
    const P = kits[genes.style], name = data.outputs[genes.output], drive = data.inputs[genes.input];
    const label = (s,x,y,size=24,align='left') => P.label(String(s),x,y,{size,align});
    const last = trace.at(-1);
    const value = last ? fmt(last.y) : '…';
    const scale = Math.max(1e-12,...trace.map(row => Math.abs(row.y)));
    P.ground(900,540);
    label(name + '   ' + value, 42,56,35);
    label('Tick ' + tick,855,54,24,'right');
    P.line([[40,80],[860,80]],{w:1.5});
    for (let j=0;j<=8;j++) P.line([[120+90*j,106],[120+90*j,386]],{w:.55,a:.3});
    for (let j=-1;j<=1;j++) P.line([[120,246+140*j],[840,246+140*j]],{w:j ? .7 : 1.8,a:.55});
    label(fmt(scale),106,115,19,'right');
    label(0,106,253,19,'right');
    label(fmt(-scale),106,387,19,'right');
    const points = trace.map(({y},i) => [120 + i*6,246-133*(y/scale)]);
    if (points.length > 1) P.line(points,{w:3});
    for (let i=0;i<points.length;i+=8) P.knot(...points[i],3);
    if (last) P.ball(...points.at(-1),12);
    label(drive,42,455,23);
    P.line([[120,472],[840,472]],{w:1});
    trace.forEach(({on},i) => {
      if (on) P.line([[120+i*6,472],[120+i*6,432]],{w:4});
    });
    label('Tap to pulse',44,516,23);
    label(remaining ? remaining + ' ticks left' : 'Ready',852,516,23,'right');
    button('pause').textContent = paused ? 'Resume' : 'Pause';
    result.value = error || ('Tick ' + tick + ' · ' + drive + ' ' + (last ? fmt(last.drive) : "…") + ' · ' + name + ' ' + value);
  }
  function step() {
    if (error) return;
    const u = data.defaults.slice();
    const route = data.routes[routes.value];
    u[genes.input] = remaining > 0 ? (route.pulseValue ?? 1) : (route.idleValue ?? 0);
    try {
      const out = advance(state,u);
      if (!out.every(x => Number.isFinite(x) && Math.abs(x) < 1e12)) throw Error('Outside the numeric range');
      state = data.feedback.map(i => out[i]);
      trace.push({on: remaining>0, drive:u[genes.input], y:out[genes.output]});
      if (trace.length > 121) trace.shift();
      tick++;
      if (remaining) remaining--;
    } catch (e) {
      paused = true;
      error = e.message + '. Restart to try again.';
    }
    draw();
  }
  function save() {
    const text = JSON.stringify(genes,null,2) + '\n';
    editor.querySelector('a').href = 'data:application/json;charset=utf-8,' + encodeURIComponent(text);
  }
  routes.onchange = () => {
    const {input,output} = data.routes[routes.value];
    Object.assign(genes,{input,output});
    document.querySelector('.cc-lede').textContent =
      'Tap to pulse the ' + data.inputs[input] + ' input. Watch the curve for ' + data.outputs[output] + ' after the pulse ends.';
    save();
    reset();
  };
  editor.querySelector('button').onclick = () => {
    genes.style = genes.style === 'pen' ? 'facets' : 'pen';
    save();
    draw();
  };
  button('pause').onclick = () => { paused = !paused; draw(); };
  button('step').onclick = () => { paused = true; step(); };
  button('restart').onclick = reset;
  button('pulse').onclick = canvas.onclick = () => { remaining = length; step(); };
  canvas.style.cursor = 'pointer';
  globalThis.addEventListener('davinci-redraw', draw);
  save();
  reset();
  setInterval(() => { if (!paused && !document.hidden) step(); }, 65);
  return settings => { length = settings.length; };
};

})();

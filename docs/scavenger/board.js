// All inputs to compile are four binary digits. The hidden table is read only
// by query and audit. Prediction and scheduling see the two public genomes.
'use strict';
const el = id => document.getElementById(id);
const rows = ['00','01','10','11'];
const preset = [['0111','0110'],['0011','0101'],['0001','0001']];
function compile(bits) {
  if (!/^[01]{4}$/.test(bits)) throw Error('Expected four bits');
  const select = (flag,yes,no) => flag === '1' ? yes : no;
  return ([x,y]) => select(x, select(y,bits[3],bits[2]), select(y,bits[1],bits[0]));
}
const shelf = [{bits:'0110', origin:'Supplied XOR'}];
let gates, hidden, history, picker = 0, inherited = true, audited, trials;
function start(pair, target) {
  gates = pair;
  hidden = pair[target];
  trials = [];
  reset();
}
function reset() {
  audited = false;
  history = new Map();
  el('anatomy').open = false;
  render();
}
function survivors() {
  return gates.filter(bits => [...history].every(([i,out]) => compile(bits)(rows[i]) === out));
}
function choose(bits, available) {
  if (!bits) return available[0];
  const rule = compile(bits);
  return available.find(i => rule(gates[0][i]+gates[1][i]) === '1') ?? available[0];
}
function query(i, auto=false) {
  if (history.has(i) || survivors().length < 2) return;
  if (auto && !history.size) {
    const label = inherited ? '#' + picker : 'No picker';
    trials.push(label + ' chose ' + rows[i] + (gates[0][i]===gates[1][i]?' · tie':' · split'));
  }
  history.set(i,hidden[i]);
  render();
}
function audit() {
  const [bits] = survivors();
  const evaluate = compile(bits);
  return rows.every((row,i) => evaluate(row) === hidden[i]);
}
el('compile').onclick = () => {
  audited = audit();
  el('anatomy').open = true;
  render();
};
el('keep').onclick = () => {
  const [bits] = survivors();
  const source = el('pair').selectedIndex;
  const probes = [...history.keys()].map(i=>rows[i]).join(', ');
  shelf.push({bits, origin:el('pair').options[source].text + ' (' + gates.join(' / ') + ') · asked ' + probes});
  render();
};
el('pair').onchange = () => {
  const i = el('pair').selectedIndex;
  el('custom').hidden = i !== 3;
  if (i===3) start([el('a').defaultValue,el('b').defaultValue],0);
  else start(preset[i],[1,0,1][i]);
};
el('custom').onsubmit = event => {
  event.preventDefault();
  start([el('a').value,el('b').value], Math.floor(Math.random()*2));
};
el('reset').onclick = reset;
el('ask').onclick = () => query(choose(inherited ? shelf[picker].bits : null,
    [0,1,2,3].filter(i=>!history.has(i))),true);
el('remove').onclick = () => {inherited=false;reset()};
el('restore').onclick = () => {inherited=true;reset()};
const buttons = rows.map((row,i)=>{
  const button = document.createElement('button');
  button.className = 'cc-btn';
  button.textContent = row;
  button.onclick = () => query(i);
  el('probe').append(button);
  return button;
});
function render() {
  const candidates = survivors(), won = candidates.length === 1;
  const last = [...history.keys()].at(-1);
  const observed = history.size ? rows[last] + ' returned ' + history.get(last) + '. ' : '';
  const bits = candidates[0];
  el('report').textContent = observed + (audited ? 'All 4 replies match. You can reuse this circuit.' :
    won ? 'Only ' + (bits===gates[0]?'A':'B') + ' fits. Check it on all four inputs.' :
    history.size === 4 ? 'All four replies match both rivals. Their behavior cannot reveal their origin.' :
    history.size ? 'Both still fit. Try another question.' : 'The beads predict each reply. A dark center means 1.');
  buttons.forEach((b,i)=>{
    b.disabled = won || history.has(i);
    b.setAttribute('aria-label', rows[i] + ', A predicts ' + gates[0][i] + ', B predicts ' + gates[1][i]);
  });
  el('ask').disabled = won || history.size===4;
  el('compile').disabled = !won || audited;
  el('keep').disabled = !audited || shelf.slice(1).some(g => g.bits===bits);
  el('tree').textContent = won ? [
    bits + ' · choose the first branch on 1',
    'left  = select(y, '+bits[1]+', '+bits[0]+')',
    'right = select(y, '+bits[3]+', '+bits[2]+')',
    'out   = select(x, right, left)',
    audited ? '4/4 checked separately' : 'Awaiting check'].join('\n') :
    'A  ' + gates[0] + '\nB  ' + gates[1] + '\nWaiting for a separating reply.';
  el('library').replaceChildren();
  shelf.forEach(({bits,origin},i)=>{
    const li = document.createElement('li'), button = document.createElement('button');
    button.className = 'cc-btn';
    button.setAttribute('aria-pressed',inherited && i===picker);
    button.textContent = 'Use #' + i + ' · ' + bits;
    button.onclick = () => {picker=i; inherited=true; reset()};
    li.append(button,origin);
    el('library').append(li);
  });
  el('compare').textContent = trials.slice(-4).join(' / ');
  el('remove').disabled = !inherited;
  el('restore').disabled = inherited;
  draw(last,won);
}
const stage = el('stage'), ctx = stage.getContext('2d'), pen = Pyro.kit(ctx);
ctx.scale(2,2);
const columns = [164,288,412,536];
stage.onclick = e => {
  const box = stage.getBoundingClientRect();
  const i = columns.findIndex(x=>Math.abs(x-(e.clientX-box.left)*640/box.width)<52);
  if (i>=0 && (e.clientY-box.top)*492/box.height<342) query(i);
};
function label(text,x,y,size=23) {
  pen.label(text,x,y,{align:'center',base:'middle',bold:true,size,a:.94});
}
function insect(x,y) {
  ctx.save();
  ctx.translate(x,y);
  pen.scribble(5,14,30,{flat:.48,n:65,a:.26});
  for (const sign of [-1,1]) {
    for(let i=0;i<3;i++) pen.tube([[sign*10,3],[sign*(28+i*4),i*19-23],
      [sign*(45+i*2),i*27-26]],[3,1.8,.4],{seed:9+i});
    pen.thread([sign*5,-17],[sign*23,-44],{sag:-10,w:1.6,a:.9});
    pen.knot(sign*23,-44,2.4);
  }
  pen.ball(0,7,20,{ry:25,wash:Pyro.tint('ember',.34)});
  pen.scribble(3,10,14,{flat:1.22,n:60,a:.53});
  pen.ball(0,-16,12,{wash:Pyro.tint('ochre',.45)});
  for(const s of [-1,1]) pen.knot(6*s,-19,3.4);
  ctx.restore();
}
let repaintDraw;
globalThis.addEventListener?.('davinci-redraw', () => repaintDraw?.());
function draw(last,won) {
  repaintDraw = () => draw(last, won);
  pen.ground(640,492,17);
  const rule = inherited && compile(shelf[picker].bits);
  const x = columns[last] ?? 348;
  for (const y of [114,188,270]) pen.thread([102,y],[604,y],{a:.56,w:1.4});
  label('Input',56,47);
  label('A',56,114,30);
  label('B',56,188,30);
  label('Heard',56,270);
  columns.forEach((cx,i)=>{
    const active = history.has(i);
    const lit = rule && rule(gates[0][i]+gates[1][i])==='1';
    if (i===last) pen.wash(g=>g.roundRect(cx-42,14,84,301,38),won?'moss':'ember',.22);
    label(rows[i],cx,47,30);
    pen.thread([cx,72],[cx,300],{a:.65,w:1.4});
    [114,188].forEach((cy,j)=>{
      pen.ball(cx,cy,21,{seed:i+3*j});
      if(gates[j][i]==='1') {
        pen.knot(cx,cy,10,.89);
        pen.scribble(cx,cy,10,{a:.52});
      }
    });
    if (active) {
      pen.ball(cx,270,24,{wash:Pyro.tint('ochre',.28)});
      label(history.get(i),cx,270,29);
    } else label('?',cx,270,26);
    pen.thread([cx,316],[x,374],{sag:14,a:lit?.86:.22,w:lit?2.4:1});
    pen.ball(cx,316,7,{wash:lit?Pyro.tint('moss',.85):null});
    if(lit) pen.circle(cx,316,11);
  });
  insect(x,388);
  label(inherited ? 'Picker #' + picker + '   ·   ' + shelf[picker].bits + '   ·   rings mark its choices' :
    'No picker   ·   first open column',320,456,22);
}
start(preset[0],1);

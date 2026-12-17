'use strict';
// Integer version of volumes/moire_union.py. All lengths are in 1/129 units.
const scale = 129, cutoff = 4208;
function signal(a, offset, slip, centers) {
  const b = (a + (16 + offset) * scale + slip) % (16 * scale);
  const bins = Array(16).fill(0);
  const width = 4160 * scale;
  for (let k = 0; k < 65; k++) {
    const left = 1040 * k * scale - 65 * a;
    const first = Math.floor((left + 64 * b) / (1024 * scale));
    for (let m = first; m <= first + 1; m++) {
      const right = 1024 * m * scale - 64 * b;
      let start = Math.max(0, left, right);
      const end = Math.min(16 * width, left + 65 * scale, right + 64 * scale);
      while (start < end) {
        const i = Math.floor(start / width);
        const edge = Math.min(end, (i + 1) * width);
        bins[i] += edge - start;
        start = edge;
      }
    }
  }
  const open = bins.map((_, i) => centers.some(c => [0, 15].includes((i + c) % 16)));
  const light = bins.reduce((sum, n, i) => sum + (open[i] ? n : 0), 0);
  const wanted = centers.some(c => [0, 1, 15].includes((offset + 16 - c) % 16));
  return { bins, open, light, wanted, answer: light > cutoff };
}

const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');
ctx.scale(2, 2);
const pen = Pyro.kit(ctx);
const slider = document.querySelector('#slip');
const windows = [...document.querySelectorAll('[data-center]')];
const yes = value => value ? 'yes' : 'no';
const reading = n => n % scale ? n + '/129' : String(n / scale);

function row(y, title, s) {
  pen.label(title + '   ·   want ' + yes(s.wanted), 36, y, {size: 27});
  pen.label(reading(s.light) + '   →   ' + yes(s.answer), 684, y, {size: 29, bold: true, align: 'right'});
  // Unroll with the seam opposite window zero.
  for (let j = 0; j < 16; j++) {
    const i = (j + 8) % 16, x = 40 + j * 40;
    const h = 98 * s.bins[i] / (260 * scale);
    if (h) {
      pen.wash(g => g.rect(x + 2, y + 112 - h, 36, h), 'ember', .55);
      pen.seg(x + 2, y + 112 - h, x + 38, y + 112 - h);
    }
    pen.plate(x, y + 112, 40, 30);
    if (!s.open[i]) pen.hatch(x + 1, y + 113, 38, 28);
    else pen.label('↓', x + 20, y + 135, {align:'center', size:26});
  }
  pen.seg(40, y + 170, 680, y + 170, {a:.4});
  const end = 40 + 640 * s.light / (260 * scale);
  const mark = 40 + 640 * cutoff / (260 * scale);
  pen.seg(40, y + 170, end, y + 170, {w:6});
  pen.ball(end, y + 170, 6);
  pen.seg(mark, y + 156, mark, y + 184, {w:2});
}

let shutters=[{},{}];
function transmit(s,key,ticks){
  let drive;
  const load=s.bins.map((n,i)=>s.open[i]?Math.min(1,n/cutoff):0);
  for(let i=0;i<ticks;i++) drive=HyperBench.bank(key,load);
  const light=s.bins.reduce((sum,n,i)=>sum+(s.open[i]?n*(1-drive[i]):0),0);
  return (light/scale).toFixed(2)+' → '+yes(light>cutoff);
}
let repaintWindows;
globalThis.addEventListener?.('davinci-redraw', () => repaintWindows?.());
function draw(ticks=1) {
  const slip = Number(slider.value);
  const centers = windows.filter(b => b.ariaPressed === 'true').map(b => Number(b.dataset.center));
  const top = signal(80, 1, slip, centers), bottom = signal(129, -2, slip, centers);
  document.querySelector('#flex').textContent='Flexible · upper '+transmit(top,shutters[0],ticks)+
    ' · lower '+transmit(bottom,shutters[1],ticks);
  repaintWindows = () => {
    pen.ground(720, 460);
    row(38, 'Upper  +1', top);
    row(263, 'Lower  −2', bottom);
  };
  repaintWindows();
  document.querySelector('#amount').textContent = slip + '/129';
  const describe = s => reading(s.light) + ' → ' + yes(s.answer) + ' (want ' + yes(s.wanted) + ')';
  document.querySelector('#result').textContent =
    (top.light === bottom.light ? 'Tie! ' : '') + 'Upper ' + describe(top) + ' · Lower ' + describe(bottom);
}
slider.oninput = ()=>draw();
document.querySelector('#load').onclick=()=>draw(12);
for (const button of windows) button.onclick = () => {
  button.ariaPressed = String(button.ariaPressed !== 'true');
  draw();
};
document.querySelector('#reset').onclick = () => {
  shutters=[{},{}];
  slider.value = 48;
  for (const button of windows) button.ariaPressed = String(button.dataset.center === '0');
  draw();
};
draw();

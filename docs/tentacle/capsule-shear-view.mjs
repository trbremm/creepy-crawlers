import { capsule, capsuleMesh, meshVolume, platenEquilibrium, shearPoint } from './capsule-shear.mjs';

const canvas = document.getElementById('capsule');
const pen = window.Pyro.kit(canvas.getContext('2d'));
const controls = ['platen-x', 'platen-y'].map(id => document.getElementById(id));
const output = document.getElementById('measurements');
const mesh = capsuleMesh(capsule);
const rest = meshVolume(mesh.rings.flat(), mesh.faces);

const specimen = {};
let restShear = [0,0];
globalThis.addEventListener?.('davinci-redraw', () => draw(0));
function draw(ticks=0) {
  const indentation = controls.map(input => Number(input.value) / 1000);
  // Two independent shear modes. A full bend shifts the free tip 2 mm.
  for(let i=0;i<ticks;i++){
    const load=indentation.map(d=>d/.015);
    restShear=HyperBench.bank(specimen,load).map(d=>-.4*d);
  }
  const state = platenEquilibrium(capsule, indentation, restShear);
  const rings = mesh.rings.map(ring => ring.map(vertex => shearPoint(vertex, state.strain)));
  const volume = meshVolume(rings.flat(), mesh.faces);
  const scale = 1650;
  pen.ground(canvas.width, canvas.height);
  for (const axis of [0, 1]) {
    const center = 160 + 320 * axis;
    const project = point => [center + scale * point[axis], 278 - scale * point[2]];
    const ends = axis === 0 ? [0, 24] : [12, 36];
    const outline = shape => shape.map(ring => project(ring[ends[0]]))
      .concat(shape.map(ring => project(ring[ends[1]])).reverse());
    pen.line(outline(mesh.rings), { close: true, a: 0.3, ends: false });
    pen.curve(outline(rings), { close: true, w: 2, fill: window.Pyro.tint('ochre', 0.15) });
    for (const k of [3, 7, 12, 13, 18, 22]) {
      pen.line(ends.map(j => project(rings[k][j])), { a: k === 12 ? 0.85 : 0.43, ends: false });
    }
    const tip = project([0, 0, capsule.length]);
    const paddle = center + scale * (capsule.radius - indentation[axis]);
    pen.seg(paddle, tip[1] - 25, paddle, tip[1] + 25, { w: 4, a: 0.8 });
    pen.seg(paddle, tip[1], paddle + 24, tip[1], { w: 2, a: 0.75 });
    pen.label(axis === 0 ? 'X view' : 'Y view', center - 22, 38);
  }
  const drift = Math.abs(volume / rest - 1);
  output.textContent = 'Distal shift ' + state.strain.map(x => (Math.abs(x) * 1000 * capsule.length).toFixed(2)).join(' / ') +
    ' mm · volume ' + (100 * volume / rest).toFixed(6) + '% of rest';
  output.dataset.volumeDrift = String(drift);
}

for (const input of controls) input.addEventListener('input', ()=>draw(1));
document.getElementById('press').onclick=()=>draw(24);
document.getElementById('settle').onclick=()=>draw(40);
document.querySelector('[data-material]').addEventListener('materialclear',()=>{
  restShear=[0,0];
  draw();
});
document.getElementById('release').addEventListener('click', () => {
  for (const input of controls) input.value = '0';
  draw(1);
});
draw();

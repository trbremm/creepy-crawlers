// Exercise the exact toy physics, eyes and board without the animation timer.
const fs = require('node:fs'), vm = require('node:vm'), path = require('node:path');
const read = file => fs.readFileSync(path.resolve(__dirname, '../docs/decide', file), 'utf8');
global.window = global;
global.location = {search: ''};
const page = read('index.html');
for (const [, file] of page.matchAll(/<script src="([^"]+\.js)"/g)) {
  if (!/pyro|results|pin\.js|site\.js/.test(file)) vm.runInThisContext(read(file), {filename:file});
}
vm.runInThisContext(page.slice(page.indexOf('const P = window.DECIDE_PARTS'), page.indexOf('const cv =')));
const assert = require('node:assert/strict');
// Fixed retinal scenes. No tree, body, hunger or motor choice in this measurement.
for (const pair of [false,true]) {
  let raw=0, arrow=0, both=0;
  for (const seed of ['1','2','3']) for (let i=0; i<24; i++) {
    const bearings = (pair ? [-65,65] : [0]).map(x => (15*i+x)*Math.PI/180);
    const fe = ring(bearings.map(angle => [angle,2]));
    const near = (a,b) => Math.cos(a-b) >= Math.cos(Math.PI/12)-1e-12;
    const peaks = fe.flatMap((x,k) => x>fe[(k+23)%24] && x>fe[(k+1)%24] ? [k*Math.PI/12] : []);
    if (bearings.every(b => peaks.some(a => near(a,b)))) both++;
    if (bearings.some(b => near(fe.indexOf(Math.max(...fe))*Math.PI/12,b))) raw++;
    const board = new Brain(P,seed,'dial','bit','chain');
    let response;
    for (let t=0;t<40;t++) response=board.ef.step(fe);
    const [x,y]=response.map((v,k)=>v*C.GEYE-board.off[k]);
    if (Math.hypot(x,y)>1e-8 && bearings.some(b=>near(Math.atan2(y,x),b))) arrow++;
  }
  console.error({pair,raw,allPeaks:both,arrow,total:72});
}
// Subtract each column's blank response, then ask where the strongest peaks are.
function columns(eye) {
  const {e,mi,h,N} = eye;
  const out = Array(N).fill(e.c);
  for (let k=0;k<e.n;k++) {
    out[e.col[k]] += h[0][k]*e.ro[k]/2;
    out[mi[e.col[k]]] += h[1][k]*e.ro[k]/2;
  }
  return out;
}
for (const distances of [[2],[2,2],[2,3],[2,4]]) {
  let retained=0;
  for (const seed of ['1','2','3']) for (let i=0;i<24;i++) {
    const bearings = distances.map((_,k)=>(15*i+(distances.length===1 ? 0 : k ? 65 : -65))*Math.PI/180);
    const image = ring(bearings.map((a,k)=>[a,distances[k]]));
    const {ef,ed}=new Brain(P,seed,'dial','bit','chain');
    for(let t=0;t<40;t++){ef.step(image); ed.step(ring([]));}
    const blank=columns(ed);
    const values=columns(ef).map((v,k)=>v-blank[k]);
    const peaks=values.map((v,k)=>k).filter(k=>values[k]>0 && values[k]>values[(k+23)%24] && values[k]>values[(k+1)%24])
      .sort((a,b)=>values[b]-values[a]).slice(0,distances.length);
    if(bearings.every(b=>peaks.some(k=>Math.cos(b-k*Math.PI/12)>=Math.cos(Math.PI/12)-1e-12))) retained++;
  }
  console.error({distances,retained,total:72});
}
if (process.argv.includes('--eye')) process.exit(0);
// Both 30-degree boundaries belong to the window, including across angle wrap.
for (let i=0; i<24; i++) {
  const view = new FoodAttention('tree').step(Array(24).fill(.6),i*Math.PI/12,false);
  assert.equal(view.filter(x => x>.05).length,5);
}
const light = Array(24).fill(.05);
light[0] = .5;
const eye = new FoodAttention('tree');
for (let t=0; t<16; t++) eye.step(light,0,false);
for (const i of [6,-6,0]) {
  const seen = eye.step(light,i*Math.PI/12,true);
  assert.equal(seen.indexOf(.5),(24-i)%24);
}
for (let t=0; t<12; t++) eye.step(light,0,true);
assert(!eye.locked);
assert.equal(new FoodAttention('full').step(light,0,false),light);
const start = Number(process.argv[2] || 1), count = Number(process.argv[3] || 8);
for (const fork of [true,false]) for (const blink of [true,false]) {
  for (const vision of ['full','instant','phase','tree']) {
    const first = [];
    let meals=0, deaths=0, heldDark=0;
    for (const seed of ['1','2','3']) for (day=start; day<start+count; day++) {
      Object.assign(opt,{seed,vision,fork,blink});
      newWorld();
      for (let t=0; t<60 && W.alive; t++) {
        tick();
        if (W.dark && W.attention.locked) heldDark++;
      }
      first.push(W.firstMeal === null ? null : Math.round(W.firstMeal/C.DT));
      meals+=W.eaten;
      deaths+=Number(!W.alive);
    }
    console.log(JSON.stringify({start,count,fork,blink,vision,hits:first.filter(Boolean).length,
      meals,deaths,heldDark,first}));
  }
}

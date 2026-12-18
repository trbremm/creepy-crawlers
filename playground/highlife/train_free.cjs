const {xy}=require('./super.cjs');
const {word,coords,join,shift,initial,live,near,read,step,run}=require('./uncut.cjs');
const {launch}=require('./arrival.cjs');
const assert=require('node:assert/strict');
const frames=[];
function locate(cells,w) {
  const pattern=[...word(w)];
  const origins=[];
  for(const p of cells) {
    const d=p-pattern[0];
    if(pattern.every(q=>cells.has(q+d)) &&
       read(shift(cells,...coords(d).map(n=>-n)),0)===w) origins.push(coords(d));
  }
  return origins.sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
}
const g=launch(0,0,-2,-10);
function train(v,tick,jitter=[0,0,0,0],flip=-1) {
  const starts=jitter.map((d,i)=>shift(d===-1?shift(run(g,3),1,-1):run(g,d),8*i,-40*i));
  let cells=join(initial(v),...starts);
  const gates=[];
  const film=tick===live&&process.argv[3]==='frames';
  if(film) frames.push([[...cells].map(coords)]);
  for(let t=1;t<=480;t++) {
    const i=(t-99)/96;
    if(Number.isInteger(i)&&i>=0) {
      const p=xy(-3-i*16,-10-i*16);
      gates.push([t,cells.has(p),near(cells,p).length]);
      cells=tick(cells);
      gates.at(-1).push(cells.has(p));
      if(i===flip) cells.add(p);
    } else cells=tick(cells);
    if(film) frames.at(-1).push([...cells].map(coords));
  }
  return {jitter,flip,gates,at480:read(cells,-80),population:cells.size,locations:locate(cells,v?7:5)};
}
const rows=[];
for(const v of [false,true]) {
  const reference=train(v,step);
  if(process.argv[2]==='live') assert.deepEqual(train(v,live),reference);
  rows.push(reference);
}
if(process.argv[2]!=='live') for(let i=0;i<4;i++) {
  for(const d of [-1,1]) {
    const a=[0,0,0,0];a[i]=d;
    rows.push(train(true,step,a));
  }
  rows.push(train(true,step,undefined,i));
}
console.log(JSON.stringify(frames.length?frames:rows));

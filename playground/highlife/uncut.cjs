// Infinite blank plane. No wrapping, harvest or readout feedback.
const assert=require('node:assert/strict');
const {xy,offsets,draw,difference,brain,evolve,scan}=require('./super.cjs');
const neighbours=offsets.filter(d=>d);
const near=(s,p)=>neighbours.map(d=>p+d).filter(q=>s.has(q));
const coords=p=>[p-Math.round(p/65536)*65536,Math.round(p/65536)];
const join=(...sets)=>new Set(sets.flatMap(s=>[...s]));
const shift=(s,x,y)=>new Set([...s].map(p=>p+xy(x,y)));
const word=(w,i=0)=>draw([0,1,2,3].filter(k=>w&(8>>k)).map(k=>i+4*k));
const initial=variant=>join(word(5),variant?[xy(16,11)]:[]);
const gate=xy(-3,-11);
function read(s,i) {
  const box=new Set([...s].filter(p=>coords(p).every(v=>v>=i&&v<=i+16)));
  for(let w=0;w<16;w++) if(!difference(box,word(w,i))) return w;
  return -1;
}
function step(s) {
  const n=new Map(),out=new Set();
  for(const p of s) for(const d of neighbours) n.set(p+d,(n.get(p+d)||0)+1);
  for(const [p,c] of n) if(c===3||(s.has(p)?c===2:c===6)) out.add(p);
  return out;
}
function run(s,n) {
  while(n--) s=step(s);
  return s;
}
function live(s) {
  const actual=evolve(s,1,brain.predict);
  assert.deepEqual(actual,step(s));
  return actual;
}
function trace(variant,inject,flip,tick=step,limit=384) {
  let s=initial(variant);
  const frames=[],probe={};
  for(let t=1;t<=limit;t++) {
    s=tick(s);
    if(t===100) {
      if(inject) s=join(s,[-12,-11,-10].map(y=>xy(-2,y)));
      probe.near=near(s,gate).map(coords);
    }
    if(t===101) {
      probe.birth=s.has(gate);
      if(flip&&!s.delete(gate)) s.add(gate);
    }
    if(t%96===0) frames.push([t,s.size,read(s,-t/6),read(s,t/6)]);
  }
  return {variant,inject,flip,probe,frames};
}
module.exports={coords,join,shift,word,initial,gate,read,step,run,live,near};
if(require.main===module) {
  const rows=[];
  for(const v of [false,true]) for(const [add,flip] of [[false,false],[true,false],[true,true]])
    rows.push(trace(v,add,flip,process.argv[2]==='live'?live:step,process.argv[2]==='live'?192:384));
  console.log(JSON.stringify({checks:scan(),rows}));
}

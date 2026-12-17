// Node 22. Only predict() supplies cell updates. Group logic is an observer.
const assert=require('node:assert/strict');
const {brain,xy,draw,evolve,scan,difference}=require('./super.cjs');
const word=require.main===module?(process.argv[2]??'1101'):'1101';
assert.match(word,/^(?=.*1)[01]{4}$/);
const bits=s=>[...s].map(Number);
const marks=bits(word).flatMap((b,i)=>b?[4*i]:[]);

// Tabulate spatial neighbours only. The brain reads nine raw bits per site.
function torus(n) {
  const size=16*n;
  const mod=x=>(x+size)%size;
  const loc=(x,y)=>mod(x)+size*mod(y);
  const patches=Array.from({length:size*size},(_,p)=>{
    const x=p%size, y=Math.floor(p/size), row=[];
    for(let j=-1;j<=1;j++) for(let i=-1;i<=1;i++) row.push(loc(x+i,y+j));
    return row;
  });
  function tick(cells,cut=false) {
    const near=new Set(), out=new Set();
    for(const p of cells) for(const q of patches[p]) near.add(q);
    for(const p of near) if(brain.predict(patches[p].map(q=>+cells.has(q)),cut)) out.add(p);
    return out;
  }
  function frame(cells) {
    for(let t=0;t<48;t++) cells=tick(cells);
    return cells;
  }
  function stamps(indices) {
    const out=new Set();
    for(const p of draw(indices)) {
      const y=Math.round(p/xy(0,1)), x=p-xy(0,y);
      out.add(loc(x,y));
    }
    return out;
  }
  function encode(state,phase=0) {
    return stamps(bits(state).flatMap((b,i)=>b?marks.map(d=>16*i+phase+d):[]));
  }
  // Exact set membership including the absence of stray cells on the torus.
  const alphabet=Array.from({length:2**n},(_,i)=>i.toString(2).padStart(n,'0'));
  const tables=[0,8].map(phase=>alphabet.map(s=>[s,encode(s,phase)]));
  function decode(cells,half=false) {
    const matches=tables[+half].filter(([,glyph])=>!difference(cells,glyph));
    assert.equal(matches.length,1,'outside the group alphabet');
    return matches[0][0];
  }
  return {frame,tick,encode,decode,alphabet,stamps};
}
const xorNeighbours=s=>bits(s).map((_,i,a)=>a[(i+a.length-1)%a.length]^a[(i+1)%a.length]).join('');
function cycle(r,cells) {
  const before=r.decode(cells);
  const mid=r.frame(cells), half=r.decode(mid,true);
  const out=r.frame(mid), after=r.decode(out);
  assert.equal(half,bits(before).map((b,i,a)=>b^a[(i+1)%a.length]).join(''));
  assert.equal(after,xorNeighbours(before));
  return {out,half,after};
}
function table(r) {
  return r.alphabet.map(start=>{
    const a=cycle(r,r.encode(start));
    const b=cycle(r,a.out);
    assert.deepEqual(a.out,b.out);
    return [start,a.half,a.after,b.half,b.after];
  });
}
function toggleTest(r) {
  let cells=r.encode('000');
  const log=[];
  for(const port of ['100','010','100','010']) {
    // The operator flips the same physical cells, without reading the data.
    for(const p of r.encode(port)) if(!cells.delete(p)) cells.add(p);
    const {out,after}=cycle(r,cells);
    cells=out;
    log.push([port,after]);
  }
  assert.equal(cells.size,0);
  return log;
}
function plane() {
  let cells=draw(marks);
  const rows=[];
  for(let k=0;k<=4;k++) {
    if(k) cells=evolve(cells,96,brain.predict);
    // Inspect the same +16 diagonal slot as B. Stamp boundaries are disjoint.
    const probes=[0,4,8,12].map(i=>draw([16+i]));
    const got=probes.map(s=>[...s].filter(p=>cells.has(p)).length);
    assert(got.every(n=>n===0||n===12));
    rows.push([96*k,got.map(n=>+!!n).join(''),cells.size]);
  }
  return rows;
}
// Two distinct packets, with no supplied response at the third site.
function mixed(r) {
  const input=['1101','1011','0000'];
  const packet=words=>r.stamps(bits(words.join('')).flatMap((b,i)=>b?[4*i]:[]));
  const output=input.map((_,i)=>bits(input[(i+1)%3]).map((b,j)=>b^bits(input[(i+2)%3])[j]).join(''));
  const update=cells=>r.frame(r.frame(cells));
  const received=update(packet(input));
  assert.deepEqual(received,packet(output));
  assert.deepEqual(update(received),received);
  return {input,output};
}
function movie(n) {
  const ring=torus(n);
  let cells=ring.encode('1'+'0'.repeat(n-1));
  const frames=[];
  for(let t=0;t<=192;t++) {
    if(t) cells=ring.tick(cells);
    frames.push({cells:[...cells],state:t%96===0?ring.decode(cells):null});
  }
  return frames;
}
if(require.main!==module) {
  module.exports={torus};
} else if(process.argv[3]==='frames') {
  console.log(JSON.stringify([movie(3),movie(4)]));
  process.exitCode=0;
} else {
  const checks=scan();
  assert.equal(brain.predict(Array(9).fill(0),true),0);
  const r=torus(3), four=torus(4);
  const rows=table(r);
  const packets=mixed(r);
  const writes=toggleTest(r);
  const single=four.encode('1000'), first=cycle(four,single), second=cycle(four,first.out);
  assert.equal(second.out.size,0);
  const pulse=r.encode('100');
  const cutDelta=difference(r.tick(pulse,true),r.tick(pulse));
  const open=plane();
  console.log(JSON.stringify({word,checks,cutDelta,packets,ticks:[0,48,96,144,192],rows,writes,
    four:['1000',first.after,second.after],open},null,2));
}

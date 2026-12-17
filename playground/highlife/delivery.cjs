// Node 22. Physical clearings only, no choice based on the message.
const assert=require('node:assert/strict');
const {torus}=require('./memory.cjs');
const {difference,scan}=require('./super.cjs');
const ring=torus(5);
const side=80, size=side**2;
const wrap=(x,y)=>(x+side)%side+side*((y+side)%side);
const neighbours=Array.from({length:size},(_,p)=>{
  const row=[];
  for(let dy=-1;dy<=1;dy++) for(let dx=-1;dx<=1;dx++) if(dx||dy)
    row.push(wrap(p%side+dx,Math.floor(p/side)+dy));
  return row;
});
const counts=new Uint8Array(size);
function scalar(board) {
  const active=[], out=new Set();
  for(const p of board) for(const q of neighbours[p]) if(!counts[q]++) active.push(q);
  for(const q of active) {
    const n=counts[q];
    if(n===3||(board.has(q)?n===2:n===6)) out.add(q);
    counts[q]=0;
  }
  return out;
}
function stamp(site,word) {
  return ring.stamps([0,1,2,3].filter(i=>word&(8>>i)).map(i=>16*site+4*i));
}
function join(...sets) {
  return new Set(sets.flatMap(s=>[...s]));
}
function shelter(board,site,margin) {
  const lower=16*site-margin;
  const inside=v=>(v-lower+side)%side<17+2*margin;
  return new Set([...board].filter(p=>inside(p%side)&&inside(Math.floor(p/side))));
}
function run(tick,x,y,margins) {
  const advance=(s,n)=>{
    for(let i=0;i<n;i++) s=tick(s);
    return s;
  };
  const initial=join(stamp(4,x),stamp(2,y));
  for(const site of [0,1]) assert.equal(shelter(initial,site,0).size,0);
  const early=advance(initial,95), due=tick(early), late=tick(due);
  assert.deepEqual(due,join(stamp(0,x),stamp(1,y),stamp(3,x^y)));
  // A no-clear world has no address input. Compare its entire final grid.
  const uncut=advance(due,288);
  assert.deepEqual(uncut,due);
  const rows=[];
  for(const first of [0,1]) for(const margin of margins) for(const delay of [-1,0,1]) {
    const expected=first?y:x;
    const at=[early,due,late][delay+1];
    let cells=shelter(at,first,margin);
    const kept=[cells.size];
    let stopped=null;
    for(let i=1;i<=3;i++) {
      cells=advance(cells,i===1?96-delay:96);
      if(i===1 && delay===0) {
        stopped=shelter(cells,first,margin).size;
        if(!margin) assert.equal(stopped,0);
      }
      cells=shelter(cells,first^(i%2),margin);
      kept.push(cells.size);
    }
    const exact=!difference(cells,stamp(1-first,expected));
    if(delay===0 && !margin) assert(exact);
    rows.push({first,margin,delay,kept,stopped,exact});
  }
  return {x,y,collision:x^y,uncut:uncut.size,rows};
}
if(require.main!==module) {
  module.exports={ring,scalar,stamp,join,shelter};
} else if(process.argv[2]==='live') {
  const checks=scan();
  const live=run(ring.tick,13,11,[0]);
  assert.deepEqual(live,run(scalar,13,11,[0]));
  console.log(JSON.stringify({checks,live},null,2));
} else {
  const weight=w=>w.toString(2).split('1').length-1;
  let pairs=0;
  const totals={}, failures=[], spill=[];
  for(let x=1;x<16;x++) for(let y=1;y<16;y++) if(x!==y && weight(x)===weight(y)) {
    const result=run(scalar,x,y,[0,1,2]);
    pairs++;
    for(const r of result.rows) {
      const key=[17+2*r.margin,r.delay].join('/');
      const t=totals[key]??={cases:0,alive:0,exact:0,stationaryExtinct:r.delay===0?0:null};
      t.cases++;
      t.alive+=Number(r.kept[3]>0);
      t.exact+=Number(r.exact);
      if(r.delay===0) t.stationaryExtinct+=Number(r.stopped===0);
      if(r.stopped>0 && !spill.length) spill.push({x,y,...r});
      if(!r.exact && failures.length<3) failures.push({x,y,...r});
    }
  }
  console.log(JSON.stringify({pairs,totals,failures,spill},null,2));
}

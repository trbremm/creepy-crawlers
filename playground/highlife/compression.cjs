// Run memory-proof.cjs first to verify the aligned transition on all masks.
const assert=require('node:assert/strict');
const {torus}=require('./memory.cjs');
const {difference}=require('./super.cjs');
const bin=n=>n.toString(2).padStart(4,'0');
const triple=m=>[m>>8,(m>>4)&15,m&15];
const project=([a,b,c])=>[b^c,a^c,a^b];
const key=w=>w.map(bin).join(' ');
const counts=Array.from({length:9},()=>new Set());
const classes=new Map();
let erased=0, rebuilt=0, exact=0;
for(let m=0;m<4096;m++) {
  let s=m;
  for(const set of counts) {
    set.add(s);
    s^=((s<<1)&4095)|(s>>>11);
  }
  const input=triple(m), out=project(input);
  const k=key(out);
  if(!classes.has(k)) classes.set(k,[]);
  classes.get(k).push(input);
  assert.deepEqual(project(out),out);
  for(let i=0;i<3;i++) {
    const j=(i+1)%3;
    assert.equal(input[i]^input[j],out[i]^out[j]);
  }
  if(key(input)!==k) continue;
  for(let i=0;i<3;i++) {
    if(input[i]===0) continue;
    const damaged=input.slice();
    damaged[i]=0;
    const result=project(damaged);
    erased++;
    rebuilt+=Number(result[i]===input[i]);
    exact+=Number(key(result)===k);
    assert.equal(result[(i+1)%3],input[(i+2)%3]);
    assert.equal(result[(i+2)%3],input[(i+1)%3]);
  }
}
for(const group of classes.values()) {
  const first=group[0];
  const orbit=new Set(Array.from({length:16},(_,mask)=>key(first.map(x=>x^mask))));
  assert.deepEqual(new Set(group.map(key)),orbit);
}

// Independent live trials. Compare every cell with the predicted final stamps.
const ring=torus(3);
const board=w=>ring.stamps([...w.map(bin).join('')].flatMap((b,i)=>b==='1'?[4*i]:[]));
const source=[13,11,0], shifted=source.map(w=>w^1), single=[12,11,0];
const cases=[source,shifted,single];
const cells=cases.map(board);
const meeting=[];
for(let t=0;t<=96;t++) {
  if(t) for(let j=0;j<cells.length;j++) cells[j]=ring.tick(cells[j]);
  if(t%12===0) meeting.push([t,difference(cells[0],cells[1]),difference(cells[0],cells[2])]);
}
cases.forEach((w,i)=>assert.deepEqual(cells[i],board(project(w))));
assert.deepEqual(cells[0],cells[1]);
assert.notDeepEqual(cells[0],cells[2]);

// Remove exactly the live stamps at C from the received board, then let go.
const held=project(source), damaged=new Set(cells[0]);
for(const p of board([0,0,held[2]])) assert(damaged.delete(p));
const after=ring.frame(ring.frame(damaged));
const expected=[held[1],held[0],held[2]];
assert.deepEqual(after,board(expected));
assert.deepEqual(ring.frame(ring.frame(after)),after);
console.log(JSON.stringify({
  distinctAt12TickIntervals:counts.map(s=>s.size),classes:classes.size,
  perClass:classes.values().next().value.length,erased,rebuilt,exact,
  live:cases.map(w=>[key(w),key(project(w))]),meeting,
  deletion:[key(held),key([held[0],held[1],0]),key(expected)]
},null,2));

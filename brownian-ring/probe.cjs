const fs = require('node:fs'), path = require('node:path');
const assert = require('node:assert/strict');
const [src, out] = process.argv.slice(2);
const {torus} = require(path.join(src, 'memory.cjs'));
const {brain, difference} = require(path.join(src, 'super.cjs'));
const ring = torus(3);
const board = mask => ring.stamps([...mask.toString(2).padStart(12,'0')]
  .flatMap((b,i) => b==='1' ? [4*i] : []));
const signature = cells => [...cells].sort((a,b)=>a-b).join(',');
const alphabet = new Map();
for(let m=0;m<4096;m++) alphabet.set(signature(board(m)),m.toString(16).padStart(3,'0'));
assert.equal(alphabet.size,4096);
function rule(b,n) { return +(n===3 || (b ? n===2 : n===6)); }
for(let m=0;m<512;m++) {
  const b=Array.from({length:9},(_,i)=>(m>>i)&1);
  assert.equal(brain.predict(b),rule(b[4],b.reduce((a,v)=>a+v,0)-b[4]));
}
// Independent full-grid check. Only ring.tick advances the trial.
function reference(cells) {
  const counts=new Uint8Array(2304), next=new Set();
  for(const p of cells) for(let j=-1;j<=1;j++) for(let i=-1;i<=1;i++) {
    if(i||j) counts[((p%48+i+48)%48)+48*((Math.floor(p/48)+j+48)%48)]++;
  }
  for(let p=0;p<2304;p++) if(rule(cells.has(p),counts[p])) next.add(p);
  return next;
}
const original=board(0xbd6), C=board(6);
const sites=[...C].sort((a,b)=>a-b);
assert.equal(sites.length,24);
const save=(name,data)=>fs.writeFileSync(path.join(out,name),JSON.stringify(data)+'\n',{flag:'wx'});
let first=true;
for(const test of ['intact','erase',...sites]) {
  let cells=new Set(original);
  if(test==='erase') for(const p of C) assert(cells.delete(p));
  if(typeof test==='number') assert(cells.delete(test));
  const history=[], reads=[];
  for(let t=0;t<=192;t++) {
    if(t) {
      const expected=reference(cells);
      cells=ring.tick(cells);
      assert.equal(difference(cells,expected),0);
    }
    if(first) history.push([...cells].sort((a,b)=>a-b));
    if(t===96 || t===192) {
      const word=alphabet.get(signature(cells))??null;
      if(typeof test==='string') assert.equal(word,test==='erase'?'db6':'bd6');
      reads.push({t,word,live:cells.size,delta:difference(cells,original)});
      if(t===96 && typeof test==='number' && first && word!=='bd6')
        save('first96.json',{test,history});
    }
  }
  if(first && typeof test==='number' && reads.some(r=>r.word!=='bd6')) {
    save('first.json',{test,history});
    first=false;
  }
  const row=JSON.stringify({test,reads});
  fs.appendFileSync(path.join(out,'results.jsonl'),row+'\n');
  console.log(row);
}

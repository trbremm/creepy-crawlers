// Finite reference interventions, not a learned update.
const {encode,size,neighbours,step}=require('./memory-proof.cjs');
const assert=require('node:assert/strict');
const starts=[];
for(let a=0;a<16;a++) for(let b=0;b<16;b++)
  if(a||b) starts.push(encode(a|(b<<4)|((a^b)<<8),0));

function trial(event,only=-1) {
  let touched=0, living=0, exact=0, changed=0, otherCode=0;
  const counts=new Uint8Array(size);
  const known=new Set(starts.map(s=>Buffer.from(s).toString('base64')));
  for(const start of starts) {
    let a=start.slice(), b=new Uint8Array(size), hit=false;
    for(let t=0;t<96;t++) {
      step(a,b);
      if(event && (only<0 || t===only)) {
        counts.fill(0);
        for(let i=0;i<size;i++) if(a[i]) for(const q of neighbours[i]) counts[q]++;
        for(let i=0;i<size;i++) {
          if(b[i] && a[i]===event.alive && counts[i]===event.n) {
            b[i]=0;
            hit=true;
            changed++;
          }
        }
      }
      [a,b]=[b,a];
    }
    touched+=Number(hit);
    living+=Number(a.some(Boolean));
    if(a.every((v,i)=>v===start[i])) exact++;
    else if(known.has(Buffer.from(a).toString('base64'))) otherCode++;
  }
  return {touched,changed,living,exact,otherCode};
}
const B6={alive:0,n:6};
const arms={normal:trial(),denyB6:trial(B6),denyS2:trial({alive:1,n:2}),
  denyS3:trial({alive:1,n:3}),sham:trial({alive:1,n:7})};
assert.equal(arms.normal.exact,255);
assert.deepEqual(arms.normal,arms.sham);
const windows=Array.from({length:12},(_,t)=>trial(B6,t));
console.log(JSON.stringify({starts:starts.length,arms,windows},null,2));

'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict');
const {hatch}=require('./hatch.cjs');
const {create,step}=require('./tape.cjs');
const {brains,direct}=require('./brains.json');
const {counter,alternate}=JSON.parse(fs.readFileSync(0,'utf8'));
const same=(a,b)=>a.every((v,i)=>v===b[i]);
const hits=(rows,Y)=>rows.filter((row,i)=>same(row,Y[i])).length;
const test=(ctl,Y)=>hits(Y.map((_,i)=>ctl(Math.floor(i/3),i%3)),Y);
function roll(ctl,bits,limit) {
  const m=create(bits), ref=[2,...Array.from(bits,Number),2];
  let p=bits.length,q=0;
  while(q!==2 && m.ticks<limit) {
    const [w,d,r]=counter[q*3+ref[p]];
    ref[p]=w; p+=d-1; q=r;
    step(m,ctl);
    assert.equal(m.state,q); assert.equal(m.head,p-1);
    assert.equal(m.tape.size,bits.length);
    for(let i=0;i<bits.length;i++) assert.equal(m.tape.get(i),ref[i+1]);
  }
  if(bits.length<=12) {
    assert.equal(q,2);
    assert.equal(m.head,-1);
    assert.ok([...m.tape.values()].every(x=>x===0));
  }
  return m.ticks;
}
let exact=0;
console.log('Direct one-hot linear baseline /9',hits(direct,counter));
for(const b of brains) {
  const net=require('../genome_colonies.cjs').develop(b.g);
  const {sense}=require('./grow.cjs');
  for(const cross of [false,true]) {
    const traces=counter.map((_,i)=>sense(net,Math.floor(i/3),i%3,{cross}).join());
    const distinct=indices=>new Set(indices.map(i=>traces[i])).size;
    const states=[0,1,2].map(i=>distinct([i,i+3,i+6]));
    const symbols=[0,3,6].map(i=>distinct([i,i+1,i+2]));
    console.log(b.seed,cross?'cut groups':'connected',new Set(traces).size,'traces. Vary state',states,'vary symbol',symbols);
  }
  const ctl=hatch(b), other=hatch({...b,weights:b.alternate});
  const score=test(ctl,counter), transfer=test(other,alternate);
  console.log(b.seed,{score,first:hits(b.first,counter),cut:test(hatch(b,{all:true}),counter),
    cross:test(hatch(b,{cross:true}),counter),transfer});
  if(score===9) {
    exact++;
    for(let i=0;i<64;i++) roll(ctl,i.toString(2).padStart(6,'0'),300);
    const ticks=[4,8,12,64].map(n=>roll(ctl,'0'.repeat(n),20000));
    assert.deepEqual(ticks,[57,1013,16369,20000]);
    console.log('64 six-bit starts passed. Ticks at 4/8/12/64 bits',ticks);
  }
  const m=create('0');m.tape.clear();
  for(let i=0;i<6 && m.state!==2;i++) step(m,other);
  console.log('Alternate at',m.ticks,'state',m.state,'tape',[...m.tape]);
  if(transfer===9) {
    assert.equal(m.state,2);assert.equal(m.ticks,6);assert.equal(m.tape.size,4);
    assert.ok([...m.tape.values()].every(v=>v===1));
  }
}
assert.ok(exact>=2,'Fewer than two exact counter controllers');


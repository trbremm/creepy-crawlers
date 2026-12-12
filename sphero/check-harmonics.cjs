const assert=require('node:assert/strict');
const Winding=require('./reference-winding.cjs');
const {Bank,lattice,example}=require('../docs/bolt/harmonics.js');
const bank=new Bank(), chains=Array.from({length:24},(_,j)=>new Winding(j+1));
let worst=0;
for(let n=0;n<10000;n++) {
  const v=Math.sin(.00015*n*n)+.3*Math.cos(.716*n);
  bank.tick(v);
  chains.forEach((chain,j)=>{
    chain.tick(v);
    const k=j+1, {i,q}=chain.read();
    worst=Math.max(worst,Math.hypot(bank.i[k]/25-i,bank.q[k]/25-q));
  });
}
assert(worst<1e-10);
console.log('Maximum complex error vs chains',worst);
function tone(hz) {
  const b=new Bank();
  for(let n=0;n<50;n++) b.tick(Math.cos(2*Math.PI*n*hz/50));
  return b.magnitudes();
}
for(let k=1;k<=24;k++) assert(Math.abs(tone(k)[k]-1)<1e-12);
assert(Math.abs(tone(26)[24]-1)<1e-12);
let pairs=0;
for(let a=1;a<24;a++) for(let b=a+1;b<=24;b++) {
  const input=new Float64Array(25),spectrum=new Float64Array(25);
  input[a]=1; input[b]=.8;
  for(const f of [a,b]) for(let m=1;m*f<=24;m++) spectrum[m*f]+=input[f]/m;
  const forward=lattice(input), back=lattice(spectrum,true);
  for(let k=1;k<=24;k++) {
    assert(Math.abs(forward[k]-spectrum[k])<1e-12);
    assert(Math.abs(back[k]-input[k])<1e-12);
  }
  pairs++;
}
console.log('Matched template pairs',pairs);
for(const mode of ['aligned','missing','opposed']) {
  const y=example(mode),x=lattice(y,true);
  console.log(mode,'12 Hz amplitude',y[12],'residuals',Array.from(x.entries()).filter(([k,v])=>Math.abs(v)>.001));
  if(mode==='aligned') assert(Math.abs(x[4]-1)<1e-12 && Math.abs(x[6]-.8)<1e-12 && Math.abs(x[12])<1e-12);
  if(mode==='missing') assert(x[8]>.49 && Math.abs(x[4])<1e-12);
  if(mode==='opposed') assert(x[12]<-.6);
}

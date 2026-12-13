/* node volumes/seam_message.cjs */
const {threshold,oscillator,B,A,tips,translate,mean}=require('./seam_listen.cjs');
const {mask,advance,size}=require('./seam_particle.cjs');
const {X,taps}=require('./seam_dialogue.cjs');
const {decide}=require('../docs/volume/fringe-life.js');
const noExtra=new Uint8Array(size);
const assert=require('node:assert/strict');
const message='010211220', dwell=360, start=480;
const frames=['688','886','868'];
const count=(c,region)=>region.reduce((n,i)=>n+c[i],0);
const empty=Array.from({length:size},(_,i)=>i).filter(i=>!A.includes(i)&&!B.includes(i));
const plan=new Set();
let last=0;
for(let j=0;j<message.length;j++){
  const desired=+message[j], delta=(desired-last+3)%3;
  if(delta)plan.add(start+dwell*j+((delta===1?0:1)-last+3)%3);
  last=desired;
}
function test(mode){
  const u=oscillator[0],v=translate(u);
  const together=['live','reverse','native'].includes(mode);
  let s=together?{cells:u.cells.map((c,i)=>c|v.cells[i]),phase:u.phase.map((h,i)=>h+v.phase[i])}:v;
  let a='',b='',margin=Infinity;
  for(let t=0;t<start+dwell*message.length;t++){
    if(together&&plan.has(t))for(const i of mode==='reverse'?tips:taps(X))s.cells[i]^=1;
    assert(!empty.some(i=>s.cells[i]));
    const m=mask(s.phase);
    // Without cross transmission, B evolves alone. Before the message, give
    // it the steady reference wave. Then disconnect or substitute a DC value.
    const remote=together?null:t<start?oscillator[t%3].phase:mode==='mean'?mean:null;
    if(remote)for(const i of B)m[i]=Math.cos(s.phase[i]+remote[i])>=0;
    for(const i of tips){
      const h=s.phase[i]+(remote?remote[i]:0);
      if(mode!=='native')m[i]=h<=threshold;
      margin=Math.min(margin,Math.abs(h-(mode==='native'?Math.PI/2:threshold)));
    }
    a+=count(s.cells,A);
    b+=count(s.cells,B);
    const next=advance(s,m);
    if(together){
      // Remove the other clock's cells without changing the field.
      // Verify that no direct cell input was needed for any receiver update.
      const region=mode==='reverse'?A:B;
      const alone=new Uint8Array(size);
      for(const i of region)alone[i]=s.cells[i];
      const result=decide(alone,m,noExtra);
      for(const i of region)assert.equal(result[i],next.cells[i]);
    }
    s=next;
  }
  function decode(trace){
    return Array.from(message,(_,i)=>{
      const end=start+(i+1)*dwell;
      const symbol=frames.indexOf(trace.slice(end-3,end));
      return symbol<0?'?':String(symbol);
    }).join('');
  }
  const output=decode(mode==='reverse'?a:b);
  console.log(mode,'delivered',output,'correct',Array.from(output).filter((x,i)=>x===message[i]).length,
    'of 9, min margin',margin);
  if(together)console.log('  transmitter',decode(mode==='reverse'?b:a));
}
console.log('target',message,'kick times',[...plan]);
for(const mode of ['live','native','reverse','cut','mean'])test(mode);

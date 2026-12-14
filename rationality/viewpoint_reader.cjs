'use strict';
const {flight,read,weights,rad,wrap}=require('./viewpoint.cjs');

// The renderer is Gaussian in angle. Scale and width cancel at the fitted vertex.
function interpolate(ring){
  const k=ring.indexOf(Math.max(...ring));
  const [l,m,r]=[-1,0,1].map(j=>Math.log(ring[(k+j+12)%12]-.05));
  const angle=(k+(l-r)/(2*(l-2*m+r)))*Math.PI/6;
  return [Math.cos(angle),Math.sin(angle)];
}
const quantized=ring=>interpolate(ring.map(x=>Math.round(x*255)/255));

function probe(f,origin,near,decode){
  let pass=0, ordered=0, yaw=0, pooled=0, total=0, maxError=0;
  for(let k=-6;k<6;k++) for(const w of decode ? [null] : weights){
    const pair=pose=>[near,.22].map(d=>read(pose,k*2.5*rad,d,w,decode,origin));
    const [a,b]=pair(f);
    const delta=wrap(b.truth-a.truth), measured=wrap(b.value-a.value);
    const error=a.error+b.error;
    maxError=Math.max(maxError,error/rad);
    if(Math.min(Math.abs(delta),Math.sign(delta)*measured)>error+1e-10) pass++;
    if(measured*Math.sign(delta)>1e-10) ordered++;
    const [u,v]=pair({...f,p:origin});
    if(Math.abs(wrap(v.value-u.value))>1e-10) yaw++;
    // One static max-pooled frame is invariant to swapping the depth labels.
    const both=a.ring.map((x,i)=>Math.max(x,b.ring[i]));
    if(decode){
      const [x,y]=decode(both);
      const value=Math.atan2(y,x);
      if(Math.min(Math.abs(wrap(value-a.truth)),Math.abs(wrap(value-b.truth)))>1e-6) pooled++;
    }
    total++;
  }
  return {pass,ordered,yaw,maxError,total,pooled:decode?pooled:null};
}
module.exports={interpolate,quantized,probe};
if(require.main===module){
const results=[];
for(const side of [-1,1]){
  const poses=flight(side,25);
  for(const near of [.10,.18]) for(const gap of [48,65,135]){
    const f=poses[25+gap], origin=poses[25].p;
    const run=fn=>probe(f,origin,near,fn);
    results.push({side,near,gap,y:f.p[1]-origin[1],frozen:run(null),exact:run(interpolate),byte:run(quantized)});
  }
}
console.log(JSON.stringify(results,null,2));
}

'use strict';
const b1=require('../bearing/b1.json');
const detect=require('./tied.cjs')(1);
const axes=Array.from({length:12},(_,i)=>[Math.cos(i*Math.PI/6),Math.sin(i*Math.PI/6)]);
function arrow(r){
  return [0,1].map(j=>r.reduce((s,v,i)=>s+v*axes[i][j],0)/12);
}
// Both rings use the same local rule. The delayed ring keeps one tick.
function ring(r){
  return r.map((v,i)=>({v,slope:(r[(i+11)%12]-r[(i+1)%12])/2}));
}
function phase(r,h){
  const at=j=>r.reduce((s,p,i)=>s+p.v*axes[(i*h)%12][j],0);
  return Math.atan2(at(1),at(0));
}
function pair(h=0,estimate=null){
  let old,shift=0;
  return input=>{
    const now=ring(input);
    if(!old){old=now;return null;}
    const d=now.map((p,i)=>p.v-old[i].v);
    const slope=old.map(p=>p.slope);
    const delayed=old;
    old=now;
    const used=shift;
    const change=arrow(d.map(v=>Math.abs(v)*b1.local[0]+v*v*b1.local[1]));
    if(Math.hypot(...change)*12<=b1.gate){
      if(estimate) shift=estimate(delayed,now);
      else if(h){
        const delta=phase(now,h)-phase(delayed,h);
        shift=Math.atan2(Math.sin(delta),Math.cos(delta))*6/(Math.PI*h);
      }else{
        const power=slope.reduce((s,x)=>s+x*x,0);
        shift=power?d.reduce((s,x,i)=>s+x*slope[i],0)/power:0;
      }
    }
    return {used,now,delayed,read:k=>arrow(d.map((v,i)=>v-k*used*slope[i]))};
  };
}
function sensor(k,estimate=null){
  return ({makeCadence})=>{
    const step=pair(0,estimate),cadence=makeCadence();
    let last=null,bearing=[0,0];
    return (input,dt)=>{
      const state=step(input), pulse=last!==null&&detect(last,input);
      last=input.slice();
      if(pulse){
        const a=state.read(k),norm=Math.hypot(...a);
        bearing=norm?a.map(v=>v/norm):[0,0];
      }
      const level=cadence({pulse,dt});
      return bearing.map(v=>level*v);
    };
  };
}
module.exports={pair,sensor};

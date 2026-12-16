'use strict';
const assert = require('node:assert/strict');
const {Fly,ommatidia} = require(process.argv[2]+'/body.cjs');
const {isPulse} = require(process.argv[2]+'/arena.cjs');
const b1 = require('../bearing/b1.json');
const detect = require('./tied.cjs')(1);
const eye = new Fly([0,0,.2],0);
const axes = Array.from({length:12},(_,i)=>[Math.cos(i*Math.PI/6),Math.sin(i*Math.PI/6)]);
function wave(ring){
  let x=0,y=0;
  ring.forEach((v,i)=>{x+=(v-.05)*axes[i][0];y+=(v-.05)*axes[i][1]});
  return [x,y];
}
function turn([x,y],[u,v]){
  return Math.atan2(x*v-y*u,x*u+y*v);
}
function difference([x,y],[u,v],a){
  const c=Math.cos(a),s=Math.sin(a);
  return [x-c*u+s*v,y-s*u-c*v];
}
function observer(){
  const locate=require('../bearing/sensor.cjs').reader(b1);
  let past,last,held=0;
  return ring=>{
    const now=wave(ring);
    let result=null;
    if(past){
      const bearing=locate(past,ring);
      if(detect(past,ring)) result={
        straight:difference(now,last,0), held:difference(now,last,held), bearing
      };
      const change=ring.map((v,i)=>{
        const d=Math.abs(v-past[i]);
        return .05+d*(b1.local[0]+b1.local[1]*d);
      });
      if(Math.hypot(...wave(change))<=b1.gate) held=turn(last,now);
    }
    past=ring; last=now;
    return result;
  };
}
function spot(r,a){
  return ommatidia(eye,[r*Math.cos(a),r*Math.sin(a),.2],'h');
}
function trial(i,target,bg){
  const scene=require('../bearing/fresh.json')[i], read=observer(), flashes=[];
  let lit=false;
  for(let k=0;k<2800;k++){
    const t=k/1000, pulse=isPulse(t,scene,false);
    const food=spot(scene.gap,scene.side*scene.angle+target*t);
    const clutter=spot(.19,-scene.side*.7+bg*t);
    const ring=Array.from(food,(v,j)=>clutter[j]+scene.contrast*(pulse?1:.25)*(v-.05));
    const arrows=read(ring);
    assert.equal(!!arrows,pulse&&!lit);
    if(arrows) flashes.push({k,arrows});
    lit=pulse;
  }
  return flashes;
}
const ids=require('./isolate.json').map(row=>row.i);
const rows=[];
for(const target of [-1,-.1,0,.1,1]) for(const bg of [-4,0,4]){
  const runs=ids.map(i=>trial(i,target,bg));
  for(const lag of [1,4]){
    const row={target,bg,lag,n:0};
    for(const flashes of runs) for(let j=lag;j<flashes.length;j++){
      row.n++;
      const a=flashes[j-lag],b=flashes[j];
      for(const key of Object.keys(a.arrows)){
        const deg=turn(a.arrows[key],b.arrows[key])*180/Math.PI;
        const score=row[key]??={correct:0,rawSign:0,still:0,worstError:0};
        const sign=Math.abs(deg)<=1?0:Math.sign(deg);
        score.correct+=Number(sign===Math.sign(target));
        score.rawSign+=Number(Math.sign(deg)===Math.sign(target));
        score.still+=Number(sign===0);
        score.worstError=Math.max(score.worstError,Math.abs(deg-target*(b.k-a.k)*.18/Math.PI));
      }
    }
    rows.push(row);
    console.log(target,bg,lag,row.n,...['straight','held','bearing'].map(k=>row[k].correct));
  }
}
require('node:fs').writeFileSync('direction.json',JSON.stringify({ids,rows},null,2)+'\n');


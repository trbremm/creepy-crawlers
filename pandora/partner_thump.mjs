import {ear} from '../volumes/partner_thump.mjs';
import Tap from '../docs/bolt/tapear.js';
import weights from '../docs/bolt/tapear-weights.js';
import {createInterface} from 'node:readline';

// Paired, fixed-input challenge. The axis and impact times stay outside the ear.
function bench(g, seed, kind){
  const rng=Tap.rng(seed), angle=rng.uniform(0,2*Math.PI);
  const a=[Math.cos(angle),Math.sin(angle),0], amp=rng.uniform(.14,.36);
  const old=ear(g), improved=ear(g), rows=[], hits=[[],[]], packets=[];
  for(let i=0;i<62;i++){
    const t=i*.1+rng.uniform(0,.006), roll=i>=12?[.018,0]:[0,0];
    const knock=i===48&&kind!=='motor';
    const push=i>=12&&i%6===0?amp:0;
    const v=a.map((d,j)=>(j===2?1:0)+rng.normal(0,.002)+push*d+
      (knock?.16*(kind==='along'?d:Number(j===2)):0));
    rows.push({t,x:v[0],y:v[1],z:v[2]});
    packets.push({t,velocity:[0,0],light:0,ports:{velocity:[0,0],applied_roll:roll,accelerometer:v}});
    [old.sense(t,v,roll,{rawEar:true}),improved.sense(t,v,roll)].forEach((r,k)=>{
      if(r.hit)hits[k].push(i);
    });
  }
  const ref=Tap.listen(weights.hard,rows).pulses.filter(t=>t>=rows[0].t+1);
  if(JSON.stringify(ref)!==JSON.stringify(hits[0].map(i=>rows[i].t)))throw Error('parent drift');
  return {hits,packets};
}

for await(const line of createInterface({input:process.stdin})){
  const {g,seeds}=JSON.parse(line), stats={};
  for(const kind of ['motor','across','along']){
    const runs=seeds.map(seed=>bench(g,seed,kind));
    stats[kind]=[0,1].map(k=>({
      total:runs.reduce((a,r)=>a+r.hits[k].length,0),
      at48:runs.filter(r=>r.hits[k].includes(48)).length,
      after20:runs.reduce((a,r)=>a+r.hits[k].filter(i=>i>20).length,0)
    }));
  }
  console.log(JSON.stringify({stats,packets:bench(g,seeds[0],'across').packets}));
}

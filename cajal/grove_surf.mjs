// Offline synthetic skin bench. No world convention enters the pupil.
import assert from 'node:assert/strict';
import {readFileSync,writeFileSync} from 'node:fs';
import {charge,read} from '../docs/kraken/touch_trace.mjs';
import {signals,forecast} from '../docs/kraken/surf.mjs';
import mendel from '../mendel/kraken_routes.cjs';
import anatomy from '../mendel/kraken_surf.cjs';
const folder=process.argv[2];
const genome=JSON.parse(readFileSync(folder+'/genome.json'));
const {plasticity:{touchTrace:g,surf}}=mendel.read(genome);
assert.throws(()=>mendel.read({...genome,convention:1}));
const range=n=>Array.from({length:n},(_,i)=>i);
const cue=(j,a,b,s)=>s===1?[[j,a],[j+1,b]]:[[j,b],[j+1,a]];
const goal=(j,s)=>s===1?j+2:j-1;

let residual=false;
function input(events,flat=false){
  return range(8).map(i=>{
    let p=g.sites.map(()=>0);
    for(let k=0;k<10;k++)p=charge(g,p,Number(events.some(([j,t])=>i===j&&k===t)),k);
    const v=signals(g,p,0,read(g,p,0),{flatSurf:flat});
    if(residual)v[1]-=v[0];
    return v;
  });
}

function train(sheet,world,flat,rounds=256,order=1){
  const lobe={};
  const tick=e=>forecast(sheet,lobe,input(e,flat));
  for(let n=0;n<rounds;n++){
    const gap=n%2?4:6;
    for(const s of n%4<2?[-1,1]:[1,-1]){
      tick(cue(3,2,2+gap,s*order));
      tick([[goal(3,s*world*order),5]]);
      tick([]);
      tick([]);
    }
  }
  return lobe.surf;
}

function test(sheet,p,world,mode){
  const stats={};
  for(let j=1;j<=5;j++)for(let a=1;a<9;a++)for(let b=a+1;b<=9;b++){
    if(a===2&&[6,8].includes(b))continue;
    const key=j===3?'home':b-a===1?'away2ms':'away';
    const r=stats[key]??={n:0,correct:0,ties:0,peak:0,margin:0};
    for(const s of [-1,1]){
      const x=input(cue(j,a,b,s),mode==='flat');
      if(mode==='swap')[x[j][1],x[j+1][1]]=[x[j+1][1],x[j][1]];
      const out=forecast(sheet,{surf:p.slice()},x);
      const y=goal(j,s*world),d=out[y]-out[goal(j,-s*world)];
      r.n++;r.correct+=d>1e-10;r.ties+=Math.abs(d)<=1e-10;
      r.peak+=out.every((v,k)=>k===y||out[y]>v+1e-10);
      r.margin+=d;
    }
  }
  return stats;
}
const results=[];
for(const mode of ['intact','flat','swap','sever','noWrite']){
  const sheet=mode==='sever'?anatomy.grow({spread:0}):mode==='noWrite'?anatomy.grow({rate:0}):surf;
  for(const world of [1,-1]){
    const p=train(sheet,world,mode==='flat');
    const stats=test(sheet,p,world,mode);
    results.push({mode,world,stats});
    console.log(mode,world,...Object.values(stats).map(r=>[r.correct,r.n,r.peak,r.ties]));
  }
}
writeFileSync(folder+'/sweep.json',JSON.stringify(results)+'\n');

const rests=[];
for(const order of [-1,1])for(const world of [1,-1]){
  const base=train(surf,world,false,256,order);
  for(const spread of [.18,0]){
    const sheet=anatomy.grow({spread});
    const lobe={surf:base.slice()};
    for(let n=0;n<=256;n++){
      if([0,1,4,16,64,256].includes(n)){
        const stats=test(sheet,lobe.surf,world,'intact');
        const pair=[-1,1].map(s=>forecast(sheet,{surf:lobe.surf.slice()},input(cue(3,4,5,s))));
        rests.push({order,world,spread,n,stats,pair});
        if(spread&&order===1)console.log(world,n,...Object.values(stats).map(r=>r.correct),pair.map(o=>+(o[5]-o[2]).toFixed(4)));
      }
      forecast(sheet,lobe,input([]));
    }
  }
}
writeFileSync(folder+'/rests.json',JSON.stringify(rests)+'\n');

const grid=[];
for(residual of [false,true])for(const rate of [.16,.04])for(const rounds of [256,1024]){
  const sheet=anatomy.grow({rate});
  for(const world of [1,-1]){
    const lobe={surf:train(sheet,world,false,rounds)};
    for(const n of [0,64]){
      for(let j=0;j<n;j++)forecast(sheet,lobe,input([]));
      const stats=test(sheet,lobe.surf,world,'intact');
      grid.push({residual,rate,rounds,world,n,stats});
      console.log(+residual,rate,rounds,world,n,...Object.values(stats).map(r=>r.correct));
    }
  }
}
writeFileSync(folder+'/grid.json',JSON.stringify(grid)+'\n');

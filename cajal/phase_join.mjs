// Isolate two prediction rows from the live projection. Both outcomes depend
// on signed transitions. No target, training clock or future event enters values.
import {project,join} from '../docs/kraken/questions.mjs';
import assert from 'node:assert/strict';
import {writeFileSync,mkdirSync} from 'node:fs';
const path='kraken/results/interference-v1';
mkdirSync(path,{recursive:true});
const modes=['plain','damp','phase','half','doublePlain','locked','swapped','pooled','sumOnly','diffOnly','cut'];
let worst=0;
for(let d=1;d<=48;d++)for(const x of [-2,-.25,1]){
  const [a,b]=join(x,d,48);
  worst=Math.max(worst,Math.abs(a*a+b*b-x*x));
}
assert.ok(worst<1e-14);
function trial(seed,mode){
  const g={cortex:2,tree:0,head:0,depth:48,rate:mode==='half'?.225:mode==='doublePlain'?.9:.45,adapt:mode==='damp',phase:!['plain','doublePlain','damp'].includes(mode)};
  const l={},cut={lockPhase:mode==='locked',swapPhase:mode==='swapped',poolPhase:mode==='pooled'};
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)>>>31);
  const x=[0,0,0,0],history=[],sq=[0,0],base=[0,0];
  let y=[0,0],retained=0,original=0;
  for(let t=0;t<4096;t++){
    const prev=x.slice();
    x[0]=rand(); x[1]=1-x[1]; x[3]=rand();
    if(t%64===12)x[2]=1-x[2];
    const delta=x.map((v,k)=>v-prev[k]);
    history.push(delta);
    const target=[.35*(history[t-6]?.[0]??0),.35*(history[t-12]?.[2]??0)];
    const error=y.map((v,k)=>target[k]-v);
    if(t>=3072){
      cut.freeze=true;
      cut.noAssociation=mode==='cut';
      if(mode==='sumOnly')cut.mutePort=1;
      if(mode==='diffOnly')cut.mutePort=0;
      if(t>=3136)for(let k=0;k<2;k++){
        sq[k]+=error[k]**2;base[k]+=target[k]**2;
      }
    }
    y=project(l,g,x.slice(),error,cut);
    if(t>0){
      const f=l.questions.frames[0];
      for(let k=0;k<f.length;k+=2)if(f[k]%4===0)retained+=f[k+1]**2;
      original+=(delta[0]*Math.tanh(8))**2;
    }
  }
  return {fastEnergy:retained/original,relativeRMSE:sq.map((v,k)=>Math.sqrt(v/base[k]))};
}
const results={};
for(const m of modes){
  results[m]=[7,19,53].map(seed=>trial(seed,m));
  console.log(m,...[0,1].map(k=>results[m].reduce((s,r)=>s+r.relativeRMSE[k]/3,0)),results[m][0].fastEnergy);
}
assert.deepEqual(results.plain,results.locked);
writeFileSync(path+'/replay.json',JSON.stringify({worst,results},null,2)+'\n');

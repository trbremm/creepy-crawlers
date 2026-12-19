// Isolated transport. Two phase-join outputs at each site form a complex packet.
// No lag register or response labels are available to the receiver during test.
import {join} from '../docs/kraken/questions.mjs';
import {writeFileSync,mkdirSync} from 'node:fs';
import assert from 'node:assert/strict';
const tau=2*Math.PI,K=72,N=8;
const mul=([a,b],[c,d])=>[a*c-b*d,a*d+b*c];
const turn=x=>[Math.cos(x),Math.sin(x)];
function rotor(mode,k){
  const a=turn(tau*k/8),b=turn(-tau*k/9);
  if(mode==='direct')return turn(tau*k/72);
  if(mode==='parallel')return k<36?a:b;
  return mul(a,b);
}
function run(mode,control,seed){
  const bank=Array.from({length:K},(_,k)=>rotor(mode,k));
  const rows=Array.from({length:N},()=>new Float64Array(K*2));
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32);
  let miss=0,base=0,leak=0,worst=0;
  for(let trial=0;trial<80;trial++){
    const test=trial>=64;
    const direction=test&&control==='reverse'?-1:1;
    const twist=control==='flat'||test&&control==='untwist'?0:.13;
    const step=bank.map(z=>mul(z,turn(twist)));
    const input=rows.map(()=>join(random()<.5?-1:1,random()<.5?1:48,48));
    let state=input.map(z=>bank.map(()=>z));
    for(let d=0;d<K;d++){
      for(let j=0;j<N;j++){
        const w=rows[j],x=state[j];
        let out=0,power=0;
        for(let k=0;k<K;k++){
          const [a,b]=x[k];
          out+=(w[2*k]*a+w[2*k+1]*b)/K;
          power+=(a*a+b*b)/K;
        }
        worst=Math.max(worst,Math.abs(1-power));
        const [u,v]=input[(j-d%N+N)%N];
        const target=d===12?.5*u:d===21?-.5*v:d===60?-.5*u:0;
        const err=target-out;
        if(test){
          miss+=err*err;base+=target*target;
          if(![12,21,60].includes(d))leak+=out*out;
        }else for(let k=0;k<K;k++){
          w[2*k]+=.35*err*x[k][0];w[2*k+1]+=.35*err*x[k][1];
        }
      }
      state=state.map((_,j)=>state[(j+N-direction)%N].map((z,k)=>mul(z,step[k])));
    }
  }
  assert.ok(worst<1e-11);
  return {relativeRMSE:Math.sqrt(miss/base),offTimeEnergy:leak/base,worst};
}
const report={};
for(const [mode,control] of [['beat','fixed'],['direct','fixed'],['parallel','fixed'],
  ['beat','reverse'],['beat','flat'],['beat','untwist']]){
  const r=report[mode+'-'+control]=[7,19,53].map(seed=>run(mode,control,seed));
  console.log(mode,control,r.map(t=>t.relativeRMSE));
}
mkdirSync('kraken/results/interference-v1',{recursive:true});
writeFileSync('kraken/results/interference-v1/ring.json',JSON.stringify(report,null,2)+'\n');

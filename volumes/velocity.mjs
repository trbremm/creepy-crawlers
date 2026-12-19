// Signed velocities in locator coordinates. Afferents travel two axial
// bonds, then a learned contact projects each horizon to another sheet.
import {tissue} from './voice.mjs';

export const vector=(scale,heading)=>[scale*Math.cos(heading),scale*Math.sin(heading)];
export const dot=(a,b)=>a.reduce((sum,u,i)=>sum+u*b[i],0);
const norm=a=>Math.hypot(...a);
const difference=(a,b)=>a.map((v,k)=>v-b[k]);
const zero=()=>[0,0];

export function velocity(g,saved,cut={}){
  const n=2*g.history+8;
  const mesh={...g.mesh,substeps:3};
  const sensory=tissue(mesh),motor=tissue(mesh),feedback=tissue(mesh);
  const transmit=(field,values)=>{
    const ids=values.map((_,i)=>i);
    const gain=mesh.damping*mesh.axial**2;
    return field.pulse(ids,values,ids.map(i=>i+50)).map(v=>v/gain);
  };
  const blank=()=>g.horizons.map(()=>[Array(n).fill(0),Array(n).fill(0)]);
  const s=structuredClone(saved??{weights:blank(),updates:0,credit:g.horizons.map(()=>[0,0])});
  function gap(){
    s.queue=[];s.history=Array.from({length:g.history},zero);
    s.axis=zero();s.integral=zero();s.previous=zero();s.intent=zero();
  }
  if(!saved)gap();
  function observe(sample,dt,impulse){
    const measured=sample.velocity;
    const applied=vector(sample.command.speed,sample.command.heading);
    const yaw=sample.attitude.yaw*Math.PI/180;
    const c=Math.cos(yaw),d=Math.sin(yaw);
    const integrated=[impulse.axial*c-impulse.lateral*d,impulse.axial*d+impulse.lateral*c];
    const valid=measured?.length===2&&[...measured,...applied,...integrated].every(Number.isFinite);
    if(!valid)throw Error('Missing metric velocity input');
    s.history.unshift(cut.copy?zero():applied);s.history.pop();
    // Settle only a forecast that was already present before this sample.
    // The target is a velocity change relative to the stored launch velocity.
    const expected=[],miss=[];
    g.horizons.forEach((ticks,j)=>{
      const old=s.queue[ticks-1];
      if(!old){expected.push(null);miss.push(null);return;}
      const p=old.forecasts[j],e=difference(measured,old.raw[j]);
      expected.push(p);miss.push(norm(difference(measured,p)));
      if(!cut.freeze){
        // Delayed credit for trusting the learned correction at each lag.
        const correction=difference(old.raw[j],old.launch);
        const credit=s.credit[j];
        const target=difference(measured,old.launch);
        credit[0]+=g.trust*(dot(correction,target)-credit[0]);
        credit[1]+=g.trust*(dot(correction,correction)-credit[1]);
        const rate=g.learning/(g.ridge+dot(old.x,old.x));
        for(let k=0;k<2;k++)old.x.forEach((v,i)=>s.weights[j][k][i]+=rate*v*e[k]);
        s.updates++;
      }
    });
    const error=difference(measured,expected[0]??measured);
    const mismatch=miss.reduce((a,v,i)=>a+(v??0)/g.horizons[i],0);
    const signals=transmit(feedback,[...measured,...integrated,...error,mismatch,
      ...s.intent,...applied,...(expected[0]??zero())]);
    s.axis=vector(norm(s.history[0]),yaw);s.integral=integrated;s.previous=measured.slice();
    return {measured,integrated,applied,intent:s.intent.slice(),expected,miss,signals,
            surprise:mismatch,updates:s.updates};
  }
  function predict(intent){
    s.intent=intent.slice();
    // Multiple ages of motor efference and inertial/locator estimates. No
    // pending command, future turn or perturbation schedule from the arena.
    const x=transmit(sensory,[...s.history.flat(),...(cut.copy?zero():intent),
      ...s.previous,...s.integral,...s.axis]);
    const changes=transmit(motor,s.weights.flatMap(pair=>pair.map(w=>dot(w,x))));
    const raw=g.horizons.map((_,j)=>s.previous.map((v,k)=>v+changes[2*j+k]));
    const forecasts=raw.map((pair,j)=>{
      const [match,power]=s.credit[j];
      const trust=cut.always?1:Math.max(0,Math.min(1,match/(power+1e-5)));
      return pair.map((v,k)=>s.previous[k]+trust*(v-s.previous[k]));
    });
    s.queue.unshift({x,forecasts,raw,launch:s.previous});s.queue.length=Math.min(s.queue.length,Math.max(...g.horizons));
    return forecasts;
  }
  return {observe,predict,gap,save:()=>structuredClone(s)};
}

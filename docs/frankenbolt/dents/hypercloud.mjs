// Copied from volumes/hypercloud.mjs by frankenbolt-dents/export_toy.py. Do not edit.
import {develop as tissue} from './effort.mjs';

// The paired fixture has a planar body. Each side owns a complete ring history.
// Share the developmental law, reflect the lateral axis at both interfaces.
export function join(grow,board,saved){
  if(!board.cloud.paired)return grow(board,saved);
  if(saved&&(!saved.left||!saved.right))throw Error('incomplete paired checkpoint');
  const left=grow(board,saved?.left),right=grow(board,saved?.right);
  const reflect=([x,y])=>[x,-y];
  return {save:()=>({left:left.save(),right:right.save()}),sense(sample,cut={}){
    const ports={};
    for(const [key,value] of Object.entries(sample.ports??{})){
      if(['velocity','acceleration','applied_roll'].includes(key))ports[key]=reflect(value);
      else if(key==='speed')ports[key]=value;
      else throw Error('unmapped planar port '+key);
    }
    const a=left.sense(sample,cut);
    const b=right.sense({...sample,ports,velocity:reflect(sample.velocity)},cut);
    const x=(a.speed*Math.cos(a.heading)+b.speed*Math.cos(b.heading))/2;
    const y=(a.speed*Math.sin(a.heading)-b.speed*Math.sin(b.heading))/2;
    const speed=Math.hypot(x,y),heading=Math.atan2(y,x);
    return {speed,heading,actions:{roll:[speed,heading]},lobes:[a.cloud,b.cloud],lateral:y};
  }};
}

// Each past cross-section keeps its shape at emission. Later adaptation cannot
// rewrite a wave already in flight. All distances are three-dimensional.
export function develop(board,saved){
  const g=board.cloud, n=g.centers.length;
  const zeros=()=>Array(n).fill(0);
  const {cloud,...old}=saved??{};
  let core=tissue(board,saved?old:undefined), time=old.time??null;
  const stretch=cloud?.stretch.slice()??zeros();
  const history=time===null?[]:structuredClone(cloud?.history??[]);
  const valid=(a,lo,hi)=>Array.isArray(a)&&a.length===n&&a.every(x=>Number.isFinite(x)&&x>=lo&&x<=hi);
  if(!valid(stretch,0,1)||history.some((h,i)=>!valid(h.wave,-1,1)||!valid(h.shape,0,1)||
      !Number.isFinite(h.t)||h.t>time||(i&&h.t<=history[i-1].t)||!(h.dt>0&&h.dt<=.4)))
    throw Error('invalid cloud checkpoint');
  const horizon=g.delay_s+g.extension_s+1.5*g.width_s;
  return {save:()=>({...core.save(),cloud:structuredClone({stretch,history})}),sense(sample,cut={}){
    const t=sample.t,dt=time===null ? .1:t-time;
    if(!Number.isFinite(t)||!(dt>0&&dt<=.4))throw Error('invalid cloud clock');
    time=t;
    while(history.length && t-history[0].t>horizon)history.shift();
    const total=zeros(),mass=zeros();
    let links=0;
    for(const h of history){
      for(let j=0;j<n;j++){
        const s=h.shape[j], temporal=cut.fixedTime?0:s;
        const lag=g.delay_s+g.extension_s*temporal;
        const width=g.width_s*(1+.5*temporal);
        const section=1-((t-h.t-lag)/width)**2;
        if(section<=0)continue;
        for(const [i,d2] of g.pairs[j]){
          if(cut.isolate && i!==j)continue;
          const reach=2*g.radius+(cut.fixedSpace?0:g.dilation*(s+stretch[i]));
          const overlap=section-d2/(reach*reach);
          if(overlap<=0)continue;
          const w=h.dt/width*overlap**2;
          total[i]+=w*h.wave[j];
          mass[i]+=w;
          if(i!==j)links++;
        }
      }
    }
    const before=core.save();
    const gain=(1-Math.exp(-dt/board.body.recovery))*g.restoring;
    const force=total.map((v,i)=>cut.bypass?0:-gain*v/(.25+mass[i]));
    if(force.some(x=>x!==0)){
      before.bend=before.bend.map((v,i)=>v+force[i]);
      core=tissue(board,before);
    }
    const intent=core.sense(sample,cut);
    const state=core.save(),rate=1-Math.exp(-dt/g.adaptation_s);
    const wave=state.bend.map((v,i)=>{
      const strain=Math.abs(state.seams.load[i]);
      if(!cut.freeze&&!cut.lockShape)stretch[i]+=rate*(Math.tanh(strain/board.polarity.threshold)-stretch[i]);
      return Math.tanh(3*(v-1));
    });
    history.push({t,dt,wave,shape:stretch.slice()});
    const mean=stretch.reduce((x,y)=>x+y,0)/n;
    return {...intent,cloud:{links,force:Math.hypot(...force),mean,
      radius:g.radius+(cut.fixedSpace?0:g.dilation*mean),
      lag:g.delay_s+(cut.fixedTime?0:g.extension_s*mean)}};
  }};
}


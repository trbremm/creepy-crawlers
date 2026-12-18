import {readFileSync} from 'node:fs';
import {learn,develop} from '../volumes/chronos.mjs';
const {g,practice,model,streams=[],resume,checkpoint=false}=JSON.parse(readFileSync(0,'utf8'));
function scale(frames){
  return frames.map(x=>{
    if(x.length!==8||!x.every(Number.isFinite))throw Error('invalid distal input');
    return x.map(v=>v*g.scale);
  });
}
const pupil=model??learn(g,scale(practice));
const modes=['ordinary','multiple','forecast','both','adaptive','sync','shifted','rotated',
             'scramble','reflex','misaligned','admit','replay','constant'];
function trial(frames){
  const panel={};
  let gains,mean;
  for(const mode of modes){
    const bank=pupil.banks[mode]??pupil.banks.both;
    // Independent continuations must never advance a sibling's checkpoint.
    const receiver=develop(g,bank,mode,structuredClone(resume?.[mode]));
    const events=[],weak=[];
    let activity=0;
    if(mode==='adaptive')gains=[];
    for(let i=0;i<frames.length;i++){
      const donor=mode==='replay'?gains[frames.length-1-i]:mode==='constant'?mean:null;
      const r=receiver.step(frames[i],donor);
      if(mode==='adaptive')gains.push(r.gain);
      activity+=r.activity;
      for(const k of r.events)events.push([i,k]);
      if(mode==='reflex')for(const row of r.weak)weak.push([i,...row]);
    }
    if(mode==='adaptive')mean=gains[0].map((_,k)=>gains.reduce((s,x)=>s+x[k],0)/frames.length);
    const state=receiver.save();
    if(!Number.isFinite(activity))throw Error('unstable');
    panel[mode]={events,activity,bytes:Buffer.byteLength(JSON.stringify(state)),memory:state.state.memory,
      contacts:8*(bank.w.length+(bank.forecast?.length??0))};
    if(checkpoint)panel[mode].state=state;
    if(mode==='reflex')panel[mode].weak=weak;
  }
  return panel;
}
console.log(JSON.stringify({pupil,panels:streams.map(frames=>trial(scale(frames)))}));

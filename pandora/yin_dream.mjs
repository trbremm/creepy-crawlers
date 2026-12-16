import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import {createHash} from 'node:crypto';

const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
const rad=Math.PI/180;
const angle=o=>Math.round(-o.heading/rad);
const gap=(a,b)=>Math.abs((angle(a)-angle(b)+540)%360-180);

export function trial(grow,q){
  const make=s=>{
    const b=grow(q.board,s);
    return {save:()=>b.save(),sense:p=>b.sense(p,{rawEar:!!q.rawEar})};
  };
  function probe(saved,clock){
    const runs=[false,true].map(shade=>{
      const b=make(structuredClone(saved));
      return Array.from({length:11},(_,i)=>b.sense({t:(clock+i)/10,
        light:shade?21.86:28.12,velocity:[0,0],ports:{velocity:[0,0],applied_roll:[0,0],
        accelerometer:[0,0,1]}}));
    });
    const trace=runs[0].map((r,i)=>gap(r,runs[1][i]));
    const at=i=>mean(trace.slice(i,i+2));
    return {trace,early:at(1),before:at(4),later:at(8),contrast:at(4)-(at(1)+at(8))/2,
      hits:runs.flat().filter(r=>r.thump.hit).length};
  }
  if(q.resume)return probe(q.resume,q.clock);
  let seed=q.seed;
  const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const delays=[2,4,8,10,12,14,16,18];
  for(let i=7;i>0;i--){
    const j=Math.floor(rand()*(i+1));
    [delays[i],delays[j]]=[delays[j],delays[i]];
  }
  const spans=delays.map(()=>28+Math.floor(rand()*7));
  const tau=.15+.12*rand();
  const noise=Array.from({length:320},()=>Array.from({length:3},()=>.004*(rand()-.5)));
  function life(paired){
    const brain=make(q.initial?structuredClone(q.initial):undefined);
    let v=[0,0],roll=[0,0],k=0;
    const history=[],starts=[],heard=[],extra=[];
    function tick(shade,tap){
      const a=noise[k].slice();
      a[2]+=1+(tap?.22:0);
      a[0]+=.15*v[0]; a[1]+=.15*v[1];
      const p={t:k/10,light:shade?21.86:28.12,velocity:v,ports:{velocity:v,applied_roll:roll,accelerometer:a}};
      history.push(structuredClone(p));
      const o=brain.sense(p);
      if(o.thump.hit)(tap?heard:extra).push(k);
      const heading=-angle(o)*rad, speed=k<12?0:Math.min(255,Math.round(o.speed*936))/936;
      roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
      for(let j=0;j<20;j++)v=freeRollVelocity(v,{speed,heading},{...DEFAULT,motorTau:tau});
      k++;
    }
    for(let i=0;i<16;i++)tick(false,false);
    const naive=probe(brain.save(),k);
    const offsets=paired?delays.map(()=>6):delays;
    spans.forEach((span,n)=>{
      starts.push(k);
      for(let i=0;i<span;i++)tick(i<12,i===offsets[n]);
    });
    const wake=brain.save(), awake=probe(wake,k);
    function dream(scramble){
      const b=make(structuredClone(wake));
      const packets=structuredClone(history.slice(starts[4]));
      if(scramble){
        for(let i=4;i<8;i++){
          const base=starts[i]-starts[4];
          packets[base+offsets[i]].ports.accelerometer[2]-=.22;
          packets[base+delays[i]].ports.accelerometer[2]+=.22;
        }
      }
      let hits=0;
      packets.forEach((p,j)=>{
        p.t=(k+j)/10;
        if(b.sense(p).thump.hit)hits++;
      });
      const state=b.save(),clock=k+packets.length;
      return {hits,clock,state,probe:probe(state,clock)};
    }
    const replay=dream(false);
    const result={offsets,heard:heard.length,extra:extra.length,naive,awake,
      replay:replay.probe,replayHits:replay.hits,checkpoint:hash(replay.state)};
    if(paired){
      const control=dream(true);
      result.scrambled=control.probe;
      result.scrambledHits=control.hits;
    }
    return {result,replay};
  }
  const a=life(true),b=life(false);
  return {seed:q.seed,spans,tau,paired:a.result,jitter:b.result,
    ...(q.check?{resume:a.replay.state,clock:a.replay.clock}:{})};
}

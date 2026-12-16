import {lattice} from '../volumes/spark_scale.mjs';
import {DEFAULT,freeRollVelocity} from '../docs/sphero/twin.mjs';
import {createHash} from 'node:crypto';
const hash=x=>createHash('sha256').update(JSON.stringify(x)).digest('hex');
const rad=Math.PI/180;
const motor=o=>[Math.min(255,Math.round(o.speed*936)),Math.round(o.heading/rad)];
const diff=(a,b)=>Math.abs((a[1]-b[1]+540)%360-180);
const offsets=[-4,-3,-2,-1,1,2,3,4];
function rng(seed){
  let x=seed;
  return ()=>((x=(Math.imul(x,1664525)+1013904223)>>>0)/4294967296);
}
function receptor(k,cue,tap,v=[0,0],roll=[0,0],noise=0){
  return {t:k/10,light:cue?21.86:28.12,velocity:v,ports:{velocity:v,applied_roll:roll,
    speed:[Math.hypot(...v)],accelerometer:[.15*v[0],.15*v[1],1+noise+(tap?.22:0)]}};
}

// The tester alone knows when a tap is due. Index 6 reads positive z change.
function panel(g,delay,seed,jitter,swap=false){
  const tissue=lattice(g),rand=rng(seed);
  let k=0;
  function tick(cue,tap,freeze=false){
    const p=receptor(k++,cue&&!swap,tap,[0,0],[0,0],.004*(rand()-.5));
    if(swap)p.ports.ir=[cue?255:0,0,0,0];
    return tissue.sense(p,{freeze})[6];
  }
  // Random spacing breaks a metronome. Clear past training sensations
  // before the omission to separate the new cue from older cycles.
  const lesson=[];
  for(let n=0;n<8;n++){
    const when=delay+(jitter?offsets[(n+seed)%8]:0);
    const length=delay+12+Math.floor(rand()*21);
    for(let i=-1;i<length;i++){
      const y=tick(i===0,i===when);
      if(i===delay-1)lesson.push(y);
    }
  }
  for(let i=0;i<g.depth;i++)tick(false,false,true);
  const silence=tick(false,false,true),trace=[];
  for(let i=0;i<delay+5;i++)trace.push(tick(i===0,false,true));
  return {lesson,at:trace[delay-1],peak:Math.max(...trace),
    peakLag:Math.max(...trace)>0?1+trace.indexOf(Math.max(...trace)):null,silence};
}

export function screen(g){
  const rows=[];
  for(const delay of [6,23,47,767]){
    for(const seed of [2601,2602,2603]){
      rows.push({delay,seed,paired:panel(g,delay,seed,false),jitter:panel(g,delay,seed,true)});
    }
  }
  return {rows,otherPort:panel(g,23,2604,false,true)};
}

export function bench(g){
  // Deliberately load every receptor every frame, well beyond the twin.
  const b=lattice(g),rand=rng(2666),times=[];
  for(let k=0;k<g.depth+100;k++){
    const p={ports:{}};
    for(const [name,scales] of g.ports){
      const a=scales.map(x=>x*(k%2?1:-1)*(.5+rand()));
      if(name==='light')p.light=10+a[0];
      else p.ports[name]=a;
    }
    const start=performance.now();
    b.sense(p);
    if(k>=g.depth)times.push(performance.now()-start);
  }
  times.sort((a,b)=>a-b);
  return {depth:g.depth,bytes:b.bytes,p50:times[49],p95:times[94]};
}

export function life(grow,q){
  const {board,seed,jitter}=q;
  const brain=grow(board),rand=rng(seed);
  const tau=.15+.12*rand();
  let v=[0,0],roll=[0,0],clock=0;
  const lesson=[],commands=[],times=[],packets=[];
  function tick(cue,tap){
    const p=receptor(clock,cue,tap,v,roll,.004*(rand()-.5));
    packets.push(p);
    const start=performance.now();
    const out=brain.sense(p);
    times.push(performance.now()-start);
    const [m,a]=motor(out),speed=clock<12?0:m/936,heading=a*rad;
    commands.push([m,a]);
    roll=[speed*Math.cos(heading),speed*Math.sin(heading)];
    for(let j=0;j<20;j++)v=freeRollVelocity(v,{speed,heading},{...DEFAULT,motorTau:tau});
    clock++;
    return out;
  }
  for(let j=0;j<16;j++)tick(false,false);
  for(let n=0;n<8;n++){
    const span=28+Math.floor(rand()*7);
    const when=6+(jitter?offsets[(n+seed)%8]:0);
    for(let i=0;i<span;i++){
      const o=tick(i<12,i===when);
      if(i===5)lesson.push(o.forecast[6]);
    }
  }
  const state=brain.save();
  const result=probe(grow,board,state,clock);
  const row={seed,jitter,clock,commands:hash(commands),state:hash(state),lesson,...result};
  if(q.check){
    row.restart={state,clock};
    row.parentPackets=packets.slice(0,40);
  }
  if(q.time){
    times.sort((a,b)=>a-b);
    row.cost={p50:times[Math.floor(times.length*.5)],p95:times[Math.floor(times.length*.95)],
      checkpointBytes:JSON.stringify(state).length,occupied:state.delay.joint.length};
  }
  return row;
}

export function probe(grow,board,state,clock){
  const branch=(shade,cut)=>{
    const b=grow(board,structuredClone(state));
    return Array.from({length:11},(_,i)=>{
      const o=b.sense(receptor(clock+i,shade,false),{...cut,freeze:true});
      return {cmd:motor(o),z:o.forecast[6]};
    });
  };
  const shade=branch(true,{}),flat=branch(false,{}),cut=branch(true,{unplugDelay:true});
  const amnesia=branch(true,{delayMemory:true}),zcut=branch(true,{muteSite:6});
  return {expected:shade[5].z,noCue:flat[5].z,noMemory:amnesia[5].z,
    trace:shade.map(r=>r.z),effect:shade.map((r,i)=>diff(r.cmd,cut[i].cmd)),
    steering:shade.map((r,i)=>diff(r.cmd,flat[i].cmd)),
    zEffect:shade.map((r,i)=>diff(r.cmd,zcut[i].cmd)),unplugForecast:cut[5].z};
}
